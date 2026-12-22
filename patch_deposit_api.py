# -*- coding: utf-8 -*-
import io
def rd(p): return io.open(p,encoding='utf-8').read()
def wr(p,s): io.open(p,'w',encoding='utf-8').write(s)
p='assets/js/api.js'; s=rd(p)

# 1) seed settings
old = "      seen: {}\n    };"
new = "      settings: { depositMode: 'fixed', depositValue: 50, depositMethodId: 'vodafone', holdMinutes: 30 },\n      seen: {}\n    };"
assert old in s; s = s.replace(old, new, 1)

# 2) helpers
old = "  function money(n) { return n + ' ج.م'; }"
new = """  function money(n) { return n + ' ج.م'; }

  /* العربون: مبلغ ثابت أو نسبة من الإجمالي */
  const DEFAULT_SETTINGS = { depositMode: 'fixed', depositValue: 50, depositMethodId: 'vodafone', holdMinutes: 30 };
  function depositAmount(settings, total) {
    const st = Object.assign({}, DEFAULT_SETTINGS, settings || {});
    const v = Number(st.depositValue) || 0;
    if (st.depositMode === 'percent') return Math.max(1, Math.round(total * Math.min(v, 100) / 100));
    return Math.max(1, Math.min(Math.round(v), total));
  }
  /* الحجز اللي عدّى وقته من غير ما اللاعب يبعت العربون بيتمسح ويحرّر الغرفة */
  function expireStale(d) {
    const now = Date.now(); let changed = false;
    (d.bookings || []).forEach(function (b) {
      if (b.status === 'pending' && b.depositState !== 'sent' && b.holdExpiresAt &&
          new Date(b.holdExpiresAt).getTime() < now) {
        b.status = 'expired'; b.expiredAt = new Date().toISOString(); changed = true;
      }
    });
    if (changed) write(d);
    return changed;
  }"""
assert old in s; s = s.replace(old, new, 1)

# 3) read(): settings + expire
old = "      if (!Array.isArray(d.payments)) { d.payments = seed().payments; write(d); }  // لو المحل مسح كل الطرق، مش بترجع لوحدها"
new = """      if (!Array.isArray(d.payments)) { d.payments = seed().payments; write(d); }  // لو المحل مسح كل الطرق، مش بترجع لوحدها
      d.settings = Object.assign({}, DEFAULT_SETTINGS, d.settings || {});
      expireStale(d);"""
assert old in s; s = s.replace(old, new, 1)

# 4) clash only blocks pending/confirmed
old = "        b.roomId === info.roomId && b.date === date && b.status !== 'rejected' &&"
new = "        b.roomId === info.roomId && b.date === date && (b.status === 'pending' || b.status === 'confirmed') &&"
assert old in s; s = s.replace(old, new, 1)

# 5) createBooking deposit fields
old = """      const total = room.price * duration;
      const booking = {"""
new = """      const total = room.price * duration;
      const settings = d.settings || DEFAULT_SETTINGS;
      const deposit = depositAmount(settings, total);
      const holdMinutes = Math.min(Math.max(Number(settings.holdMinutes) || 30, 5), 240);
      const holdExpiresAt = new Date(Date.now() + holdMinutes * 60000).toISOString();
      const booking = {"""
assert old in s; s = s.replace(old, new, 1)

old = """        date, time, duration, total,
        note: (info.note || '').trim(), status: 'pending', createdAt: new Date().toISOString()"""
new = """        date, time, duration, total,
        deposit, depositState: 'unpaid', holdExpiresAt,
        note: (info.note || '').trim(), status: 'pending', createdAt: new Date().toISOString()"""
assert old in s; s = s.replace(old, new, 1)

# 6) deposit API methods
anchor = "    /* ---------- إدارة الغرف (من لوحة المحل) ---------- */"
add = """    /* ---------- العربون ---------- */
    async getDepositConfig() {
      const d = read();
      const st = d.settings || DEFAULT_SETTINGS;
      const method = d.payments.find(function (p) { return p.id === st.depositMethodId; }) || d.payments[0] || null;
      return {
        mode: st.depositMode, value: st.depositValue, holdMinutes: st.holdMinutes, methodId: st.depositMethodId,
        method: method ? Object.assign({}, method) : null
      };
    },

    async saveDepositSettings(data) {
      await sleep(240);
      const d = read();
      const mode = data.mode === 'percent' ? 'percent' : 'fixed';
      const value = Number(data.value);
      if (!(value > 0)) throw new Error('اكتب قيمة العربون');
      if (mode === 'percent' && value > 100) throw new Error('النسبة لازم تكون 100% أو أقل');
      if (mode === 'fixed' && value > 5000) throw new Error('مبلغ العربون كبير، راجعه');
      const hold = Number(data.holdMinutes);
      if (!(hold >= 5 && hold <= 240)) throw new Error('مدة الحجز المؤقت من 5 لـ 240 دقيقة');
      if (data.methodId && !d.payments.some(function (p) { return p.id === data.methodId; })) throw new Error('اختار طريقة دفع موجودة');
      d.settings.depositMode = mode;
      d.settings.depositValue = Math.round(value);
      d.settings.holdMinutes = Math.round(hold);
      if (data.methodId) d.settings.depositMethodId = data.methodId;
      write(d);
      return Object.assign({}, d.settings);
    },

    /* اللاعب بيقول إنه بعت صورة التحويل على واتساب، والحجز بيفضل مستني موافقة المحل */
    async markDepositSent(id) {
      await sleep(220);
      const d = read(); const s = getSession();
      const b = d.bookings.find(function (x) { return x.id === id; });
      if (!b) throw new Error('الحجز مش موجود');
      if (!s || b.phone !== s.phone) throw new Error('مش مسموح');
      if (b.status === 'confirmed') return Object.assign({}, b);
      if (b.status !== 'pending') throw new Error('الحجز مش في انتظار العربون');
      b.depositState = 'sent';
      b.depositSentAt = new Date().toISOString();
      write(d);
      return Object.assign({}, b);
    },

    /* ---------- إدارة الغرف (من لوحة المحل) ---------- */"""
assert anchor in s; s = s.replace(anchor, add, 1)
wr(p,s)
print('api deposit ok')
