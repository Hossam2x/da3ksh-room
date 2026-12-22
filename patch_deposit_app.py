# -*- coding: utf-8 -*-
import io
def rd(p): return io.open(p,encoding='utf-8').read()
def wr(p,s): io.open(p,'w',encoding='utf-8').write(s)

p='assets/js/ui.js'; s=rd(p)
old = """        rejected: ['rejected', 'مرفوض'],"""
new = """        rejected: ['rejected', 'مرفوض'],
        expired: ['rejected', 'انتهى وقته'],"""
assert old in s; s = s.replace(old, new, 1); wr(p,s)

p='app.html'; s=rd(p)

old = """      <p class="paynote">الدفع كاش في المحل · مفيش دفع أونلاين ولا عربون.</p>"""
new = """      <p class="paynote" id="paynote">الحجز بيتأكد بعد دفع العربون · الباقي كاش في المحل.</p>"""
assert old in s; s = s.replace(old, new, 1)

old = """      <div class="total-box">
        <div><div class="lb">الإجمالي</div><div class="dim" id="calcLine">·</div></div>
        <div class="vl" id="totalVal">·</div>
      </div>"""
new = """      <div class="total-box">
        <div><div class="lb">الإجمالي</div><div class="dim" id="calcLine">·</div></div>
        <div class="vl" id="totalVal">·</div>
      </div>
      <div class="dep-preview" id="depPreview">العربون: ·</div>"""
assert old in s; s = s.replace(old, new, 1)

old = """      <h3>الحجز وصل للمحل</h3>
      <p>هيتبعتلك رسالة تأكيد بعد ما المحل يراجعه.</p>
      <div class="bk-code" id="doneCode">·</div>
      <p id="doneMeta" style="margin-bottom:18px">·</p>
      <button class="btn btn-primary btn-block" data-close>تمام</button>"""
new = """      <h3>الحجز محجوزلك مؤقتًا</h3>
      <p>مش متأكد لسه. ابعت العربون على واتساب المحل، والمحل يأكد الحجز.</p>
      <div class="bk-code" id="doneCode">·</div>
      <p id="doneMeta" style="margin-bottom:14px">·</p>
      <div class="dep-box" id="doneDeposit">
        <div class="dep-amt">العربون المطلوب: <b id="depAmount">·</b></div>
        <p class="dim" id="depWhere">·</p>
        <button class="btn btn-sm btn-block" id="copyDep" style="margin-bottom:8px">انسخ رقم التحويل</button>
        <a class="btn btn-wa btn-block" id="depWa" href="#">ابعت صورة التحويل على واتساب</a>
        <button class="btn btn-primary btn-block" id="depSent" style="margin-top:8px">أنا بعت الصورة</button>
        <p class="dim" id="depHint" style="margin-top:10px">لو العربون ما وصلش، الحجز بيتمسح لوحده بعد <b id="depLeft">·</b>.</p>
      </div>
      <button class="btn btn-block" data-close style="margin-top:14px">تمام</button>"""
assert old in s; s = s.replace(old, new, 1)

old = """  let rooms = [], currentRoom = null, selDate = PH.api.todayISO(), selTime = null, selDur = 2;"""
new = """  let rooms = [], currentRoom = null, selDate = PH.api.todayISO(), selTime = null, selDur = 2;
  let depositCfg = null, doneBooking = null, depTimer = null;"""
assert old in s; s = s.replace(old, new, 1)

old = """  function updateTotal() {
    if (!currentRoom) return;
    const total = currentRoom.price * selDur;
    document.getElementById('totalVal').innerHTML = total + ' <small>ج.م</small>';
    document.getElementById('calcLine').textContent = selTime === null
      ? (selDur + ' ساعة × ' + currentRoom.price + ' ج.م')
      : (PH.fmt.dayLabel(selDate) + ' · ' + PH.fmt.fmtHour(selTime) + ' · ' + selDur + ' ساعة');
  }"""
new = """  function depositOf(total) {
    if (!depositCfg) return 0;
    const v = Number(depositCfg.value) || 0;
    if (depositCfg.mode === 'percent') return Math.max(1, Math.round(total * Math.min(v, 100) / 100));
    return Math.max(1, Math.min(Math.round(v), total));
  }
  function depMethodText() {
    if (!depositCfg || !depositCfg.method) return 'تواصل مع المحل لمعرفة طريقة العربون';
    const m = depositCfg.method;
    return m.label + ' · ' + m.value + (m.holder ? ' · ' + m.holder : '');
  }
  function minutesLeft(iso) {
    if (!iso) return 0;
    return Math.max(0, Math.round((new Date(iso).getTime() - Date.now()) / 60000));
  }
  function depositMsg(b, roomName) {
    return 'حجز في DA3KSH Room' + '\\n' +
      'الكود: ' + b.code + '\\n' +
      'الغرفة: ' + roomName + '\\n' +
      'اليوم: ' + PH.fmt.dayLabel(b.date) + ' · ' + PH.fmt.fmtHour(b.time) + '\\n' +
      'المدة: ' + b.duration + ' ساعة\\n' +
      'الإجمالي: ' + b.total + ' ج.م\\n' +
      'العربون: ' + b.deposit + ' ج.م على ' + depMethodText() + '\\n' +
      'مرفق صورة التحويل.';
  }

  function updateTotal() {
    if (!currentRoom) return;
    const total = currentRoom.price * selDur;
    document.getElementById('totalVal').innerHTML = total + ' <small>ج.م</small>';
    document.getElementById('calcLine').textContent = selTime === null
      ? (selDur + ' ساعة × ' + currentRoom.price + ' ج.م')
      : (PH.fmt.dayLabel(selDate) + ' · ' + PH.fmt.fmtHour(selTime) + ' · ' + selDur + ' ساعة');
    const dep = depositOf(total);
    const pv = document.getElementById('depPreview');
    if (pv) pv.innerHTML = depositCfg
      ? 'العربون المطلوب: <b>' + dep + ' ج.م</b> · الباقي ' + (total - dep) + ' ج.م كاش في المحل'
      : 'العربون: ·';
  }"""
assert old in s; s = s.replace(old, new, 1)

old = """      document.getElementById('doneMeta').textContent = currentRoom.name + ' · ' + PH.fmt.dayLabel(b.date) + ' · ' + PH.fmt.fmtHour(b.time) + ' · ' + b.duration + ' ساعة · ' + money(b.total) + ' كاش في المحل';
      renderRooms(); renderBookings(); refreshBadge();
      PHUI.toast('الحجز اتسجل · كود ' + b.code);"""
new = """      document.getElementById('doneMeta').textContent = currentRoom.name + ' · ' + PH.fmt.dayLabel(b.date) + ' · ' + PH.fmt.fmtHour(b.time) + ' · ' + b.duration + ' ساعة · ' + money(b.total);
      showDeposit(b, currentRoom.name);
      renderRooms(); renderBookings(); refreshBadge();
      PHUI.toast('الحجز اتسجل مؤقتًا · كود ' + b.code);"""
assert old in s; s = s.replace(old, new, 1)

old = """  /* ---------- my bookings ---------- */"""
new = """  function showDeposit(b, roomName) {
    doneBooking = b;
    const box = document.getElementById('doneDeposit');
    if (!box) return;
    box.hidden = false;
    document.getElementById('depAmount').textContent = b.deposit + ' ج.م';
    document.getElementById('depWhere').textContent = 'تحوّل على: ' + depMethodText();
    const wa = document.getElementById('depWa');
    wa.href = PHUI.waLink(depositMsg(b, roomName || (b.roomName || 'غرفة')));
    const sentBtn = document.getElementById('depSent');
    sentBtn.disabled = false; sentBtn.textContent = 'أنا بعت الصورة';
    sentBtn.hidden = b.depositState === 'sent';
    document.getElementById('depHint').hidden = b.depositState === 'sent';
    const left = document.getElementById('depLeft');
    if (left) left.textContent = minutesLeft(b.holdExpiresAt) + ' دقيقة';
    if (depTimer) clearInterval(depTimer);
    depTimer = setInterval(function () {
      const l = document.getElementById('depLeft');
      if (!l || !doneBooking) { clearInterval(depTimer); return; }
      l.textContent = minutesLeft(doneBooking.holdExpiresAt) + ' دقيقة';
    }, 30000);
  }

  document.getElementById('copyDep').addEventListener('click', async function () {
    const txt = depositCfg && depositCfg.method ? depositCfg.method.value : '';
    if (!txt) { PHUI.toast('مفيش رقم محدد، كلم المحل'); return; }
    try { await navigator.clipboard.writeText(txt); PHUI.toast('اتنسخ: ' + txt); }
    catch (e) { PHUI.toast('الرقم: ' + txt); }
  });

  document.getElementById('depSent').addEventListener('click', async function () {
    if (!doneBooking) return;
    const btn = this;
    btn.disabled = true; btn.textContent = 'بنسجل…';
    try {
      const b = await PH.api.markDepositSent(doneBooking.id);
      doneBooking = Object.assign({}, doneBooking, b);
      PHUI.toast('تمام · مستني تأكيد المحل');
      btn.hidden = true;
      document.getElementById('depHint').hidden = true;
      renderBookings();
    } catch (e) { PHUI.toast(e.message); btn.disabled = false; btn.textContent = 'أنا بعت الصورة'; }
  });

  /* ---------- my bookings ---------- */"""
assert old in s; s = s.replace(old, new, 1)

old = """    el.innerHTML = list.map(function (b) {
      const canCancel = b.status === 'pending';
      return '<div class="bk-card">' +
        '<div class="row-between"><div><div class="code">كود ' + PHUI.esc(b.code) + '</div>' +
        '<div class="when">' + PH.fmt.dayLabel(b.date) + ' · ' + PH.fmt.fmtHour(b.time) + ' · ' + b.duration + ' ساعة</div>' +
        '<div class="rm">' + PHUI.esc(b.room ? b.room.name : (b.roomName || 'غرفة')) + (b.room ? '' : ' · الغرفة اتشالت من الموقع') + ' · ' + money(b.total) + ' كاش في المحل</div></div>' +
        PHUI.pill(b.status) + '</div>' +
        (canCancel ? '<div class="acts"><button class="btn btn-sm btn-bad" data-cancel="' + b.id + '">إلغاء الحجز</button></div>' : '') +
        '</div>';
    }).join('');"""
new = """    el.innerHTML = list.map(function (b) {
      const canCancel = b.status === 'pending';
      const rname = b.room ? b.room.name : (b.roomName || 'غرفة');
      let dep = '';
      if (b.deposit) {
        if (b.status === 'expired') dep = '<div class="dep-line bad">العربون ما وصلش في الوقت · الحجز اتشال والغرفة اتحررت</div>';
        else if (b.status === 'confirmed') dep = '<div class="dep-line ok">العربون ' + b.deposit + ' ج.م · الحجز متأكد</div>';
        else if (b.depositState === 'sent') dep = '<div class="dep-line wait">مستني تأكيد المحل · العربون ' + b.deposit + ' ج.م</div>';
        else dep = '<div class="dep-line bad">مستني العربون ' + b.deposit + ' ج.م · فاضل ' + minutesLeft(b.holdExpiresAt) + ' دقيقة</div>';
      }
      const waBtn = (b.status === 'pending' && b.depositState !== 'sent' && b.deposit)
        ? '<div class="acts"><a class="btn btn-sm btn-wa" href="' + PHUI.waLink(depositMsg(b, rname)) + '" target="_blank" rel="noopener">ابعت صورة التحويل</a>' +
          '<button class="btn btn-sm" data-dsent="' + b.id + '">بعت الصورة</button></div>'
        : '';
      return '<div class="bk-card">' +
        '<div class="row-between"><div><div class="code">كود ' + PHUI.esc(b.code) + '</div>' +
        '<div class="when">' + PH.fmt.dayLabel(b.date) + ' · ' + PH.fmt.fmtHour(b.time) + ' · ' + b.duration + ' ساعة</div>' +
        '<div class="rm">' + PHUI.esc(rname) + (b.room ? '' : ' · الغرفة اتشالت من الموقع') + ' · ' + money(b.total) + '</div></div>' +
        PHUI.pill(b.status) + '</div>' + dep + waBtn +
        (canCancel ? '<div class="acts"><button class="btn btn-sm btn-bad" data-cancel="' + b.id + '">إلغاء الحجز</button></div>' : '') +
        '</div>';
    }).join('');
    PHUI.qsa('[data-dsent]').forEach(function (btn) {
      btn.addEventListener('click', async function () {
        try { await PH.api.markDepositSent(btn.dataset.dsent); PHUI.toast('مستني تأكيد المحل'); renderBookings(); }
        catch (e) { PHUI.toast(e.message); }
      });
    });"""
assert old in s; s = s.replace(old, new, 1)

old = """  renderRooms(); renderBookings(); renderOffers(); refreshBadge();"""
new = """  PH.api.getDepositConfig().then(function (cfg) { depositCfg = cfg; updateTotal(); });
  renderRooms(); renderBookings(); renderOffers(); refreshBadge();"""
assert old in s; s = s.replace(old, new, 1)
wr(p,s)
print('app ok')
