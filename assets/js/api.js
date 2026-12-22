/* ==========================================================
   DA3KSH Room · طبقة البيانات (Mock Data Layer)
   ----------------------------------------------------------
   كل الدوال هنا async وبترجع Promise، وكلها بتتكلم مع
   localStorage بدل سيرفر. لما تحب توصّلها بداتابيز حقيقية
   (Supabase مجانًا مثلًا) بتغيّر جسم الدوال بس — أسماء
   الدوال والـ interface بيفضل زي ما هو، فالصفحات مش هتتغير.
   التفاصيل في README.md
   ========================================================== */
(function (global) {
  'use strict';

  const DB_KEY = 'da3ksh.db.v1';
  const SESSION_KEY = 'da3ksh.session.v1';   // جلسة اللاعب
  const ADMIN_KEY = 'da3ksh.admin.v1';       // جلسة المحل (منفصلة عشان الأدمن ما يعملش خروج للاعب)
  const ADMIN_PASSWORD = 'admin1234';   // كلمة سر الأدمن للتجربة
  const DEMO_CODE = '1234';             // كود الدخول للتجربة (مفيش SMS)
  const LAST_SLOT_END = 15;             // آخر ميعاد: 3 الفجر

  const WEEKDAYS = ['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'];
  const MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'];

  /* ---------- helpers ---------- */
  const pad = (n) => String(n).padStart(2, '0');
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const uid = (p) => p + '-' + Math.random().toString(36).slice(2, 7).toUpperCase();

  function todayISO(d) {
    d = d || new Date();
    return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  }
  function addDays(iso, n) {
    const parts = iso.split('-').map(Number);
    const dt = new Date(parts[0], parts[1] - 1, parts[2] + n);
    return todayISO(dt);
  }
  function parseISO(iso) {
    const parts = iso.split('-').map(Number);
    return new Date(parts[0], parts[1] - 1, parts[2]);
  }
  function fmtDate(iso) {
    const d = parseISO(iso);
    return WEEKDAYS[d.getDay()] + ' ' + d.getDate() + ' ' + MONTHS[d.getMonth()];
  }
  function dayLabel(iso) {
    const t = todayISO();
    if (iso === t) return 'النهارده';
    if (iso === addDays(t, 1)) return 'بكره';
    return fmtDate(iso);
  }
  const SLOTS = [12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 0, 1, 2];
  function slotOffset(h) { return h < 12 ? h + 24 - 12 : h - 12; }
  function fmtHour(h) {
    const suffix = h >= 12 && h < 24 ? 'م' : 'ص';
    let hh = h % 12; if (hh === 0) hh = 12;
    return hh + ':00 ' + suffix;
  }
  function money(n) { return n + ' ج.م'; }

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
  }

  /* ---------- seed ---------- */
  function seed() {
    const t = todayISO();
    const now = new Date().toISOString();
    return {
      /* الغرف مرقّمة زي ما هي في المحل، والأسعار مبدئية (PLACEHOLDER) */
      rooms: [
        { id: 'room-1', name: 'غرفة 1', type: 'PS5', seats: 4, price: 60, status: 'free', screen: 'شاشة 55 بوصة', note: 'كنب + تكييف' },
        { id: 'room-2', name: 'غرفة 2', type: 'PS5', seats: 4, price: 60, status: 'busy', screen: 'شاشة 55 بوصة', note: '' },
        { id: 'room-3', name: 'غرفة 3', type: 'PS5', seats: 6, price: 70, status: 'free', screen: 'شاشة 65 بوصة', note: 'تاخد شلة لحد 6 أفراد' },
        { id: 'room-4', name: 'غرفة 4', type: 'PS5', seats: 4, price: 60, status: 'busy', screen: 'شاشة 55 بوصة', note: '' },
        { id: 'room-proj', name: 'غرفة البروجيكتور', type: 'PS5', seats: 8, price: 90, status: 'free', screen: 'بروجيكتور + كنب كبير', note: 'أكبر غرفة، للشلل لحد 8 أفراد' }
      ],
      bookings: [
        { id: 'bk-seed1', code: 'DK-1042', phone: '01098765432', name: 'محمود سيد', roomId: 'room-2', date: t, time: 19, duration: 2, total: 120, status: 'confirmed', createdAt: now },
        { id: 'bk-seed2', code: 'DK-1043', phone: '01122334455', name: 'كريم مصطفى', roomId: 'room-1', date: t, time: 22, duration: 1, total: 60, status: 'pending', createdAt: now },
        { id: 'bk-seed3', code: 'DK-1044', phone: '01233445566', name: 'أحمد جمال', roomId: 'room-proj', date: addDays(t, 1), time: 20, duration: 3, total: 270, status: 'confirmed', createdAt: now }
      ],
      offers: [
        { id: 'of-1', tag: 'عرض الشلة', title: '3 ساعات على غرفة البروجيكتور', body: 'لحد 8 أفراد على الكنب الكبير، ومعاها 4 مشروبات. العرض ساري من 12 الضهر لحد 6 المغرب.', createdAt: now },
        { id: 'of-2', tag: 'الويك إند', title: 'ساعتين بسعر ساعة ونص', body: 'على الغرف المرقّمة يوم الخميس والجمعة، للشلل من 4 أفراد وطالع.', createdAt: now }
      ],
      payments: [
        { id: 'vodafone', kind: 'vodafone', label: 'فودافون كاش', value: '0100 000 0000', holder: 'DA3KSH Room · تجريبي' },
        { id: 'wallet-bmisr', kind: 'wallet', label: 'محفظة بنك مصر', value: '0111 000 0000', holder: 'DA3KSH Room · تجريبي' },
        { id: 'instapay', kind: 'instapay', label: 'إنستاباي', value: 'demo@notreal', holder: 'DA3KSH Room · تجريبي' }
      ],
      users: [
        { phone: '01098765432', name: 'محمود سيد', joinedAt: now },
        { phone: '01122334455', name: 'كريم مصطفى', joinedAt: now }
      ],
      settings: { depositMode: 'fixed', depositValue: 50, depositMethodId: 'vodafone', holdMinutes: 30 },
      seen: {}
    };
  }

  /* ---------- storage ---------- */
  function read() {
    try {
      const raw = localStorage.getItem(DB_KEY);
      if (!raw) { const d = seed(); localStorage.setItem(DB_KEY, JSON.stringify(d)); return d; }
      const d = JSON.parse(raw);
      d.rooms = d.rooms || []; d.bookings = d.bookings || []; d.offers = d.offers || [];
      d.users = d.users || []; d.seen = d.seen || {};
      if (!d.rooms.length) { d.rooms = seed().rooms; write(d); }   // حماية: المحل ما يفضلش من غير غرف
      d.rooms.forEach(function (r) {
        if (r.price === undefined || r.price === null) r.price = 0;
        if (r.seats === undefined || r.seats === null) r.seats = 4;
        if (!r.type) r.type = 'PS5';
        if (typeof r.screen !== 'string') r.screen = '';
        if (typeof r.note !== 'string') r.note = '';
        if (!r.status) r.status = 'free';
      });
      if (!Array.isArray(d.payments)) { d.payments = seed().payments; write(d); }  // لو المحل مسح كل الطرق، مش بترجع لوحدها
      d.settings = Object.assign({}, DEFAULT_SETTINGS, d.settings || {});
      /* الأرقام القديمة التجريبية بتتحول لأرقام شكلها تجريبي واضح */
      const FAKE = { '0100 123 4567': '0100 000 0000', '0111 234 5678': '0111 000 0000', 'da3ksh@instapay': 'demo@notreal' };
      let migrated = false;
      (d.payments || []).forEach(function (p) {
        if (FAKE[p.value]) { p.value = FAKE[p.value]; p.holder = (p.holder || 'DA3KSH Room') + ' · تجريبي'; migrated = true; }
      });
      if (migrated) write(d);
      expireStale(d);
      return d;
    } catch (e) { const d = seed(); try { localStorage.setItem(DB_KEY, JSON.stringify(d)); } catch (_) {} return d; }
  }
  function write(d) { try { localStorage.setItem(DB_KEY, JSON.stringify(d)); } catch (e) {} }

  /* ---------- session ---------- */
  function getSession() {
    try { return JSON.parse(localStorage.getItem(SESSION_KEY) || 'null'); } catch (e) { return null; }
  }
  function getAdminSession() {
    try { return JSON.parse(localStorage.getItem(ADMIN_KEY) || 'null'); } catch (e) { return null; }
  }
  function setSession(s) {
    try {
      if (s && s.role === 'admin') localStorage.setItem(ADMIN_KEY, JSON.stringify(s));
      else localStorage.setItem(SESSION_KEY, JSON.stringify(s));
    } catch (e) {}
  }
  function clearSession(role) {
    try { localStorage.removeItem(role === 'admin' ? ADMIN_KEY : SESSION_KEY); } catch (e) {}
  }

  /* ---------- validation ---------- */
  const EG_MOBILE = /^01[0125]\d{8}$/;
  function validPhone(p) { return EG_MOBILE.test(String(p || '').replace(/\s|-/g, '')); }

  /* ---------- الاتصال بالسيرفر (كود واتساب) ----------
     لو الموقع شغال على server/server.mjs، بنسأل /api/config:
     - whatsapp: true  => الكود بيتبعت على واتساب (WhatsApp Cloud API)
     - whatsapp: false أو مفيش سيرفر => الوضع التجريبي بالكود الثابت
     ------------------------------------------------ */
  const API_BASE = (typeof window !== 'undefined' && window.PLAYHUB_CONFIG && window.PLAYHUB_CONFIG.apiBase) || '';
  let modePromise = null;

  function detectMode() {
    if (modePromise) return modePromise;
    /* على استضافة ملفات ثابتة (GitHub Pages) مفيش سيرفر، فمنسألش أصلاً */
    if (typeof location !== 'undefined' && /(^|\.)github\.io$/.test(location.hostname)) {
      modePromise = Promise.resolve('demo');
      return modePromise;
    }
    modePromise = (async function () {
      try {
        const ctl = new AbortController();
        const timer = setTimeout(function () { ctl.abort(); }, 2500);
        const r = await fetch(API_BASE + 'api/config', { signal: ctl.signal, headers: { Accept: 'application/json' } });
        clearTimeout(timer);
        if (!r.ok) throw new Error('no-api');
        const j = await r.json();
        return (j && j.whatsapp) ? 'whatsapp' : 'demo';
      } catch (e) { return 'demo'; }
    })();
    return modePromise;
  }

  async function postJson(pathname, body) {
    const r = await fetch(API_BASE + pathname, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });
    let j = {};
    try { j = await r.json(); } catch (e) {}
    if (!r.ok) throw new Error((j && j.error) || 'حصلت مشكلة، جرّب تاني');
    return j;
  }

  /* ---------- API ---------- */
  const api = {
    ADMIN_PASSWORD, DEMO_CODE, SLOTS, validPhone,

    async getRooms() {
      await sleep(120);
      const d = read();
      return d.rooms.map((r) => Object.assign({}, r));
    },

    async getOffers() {
      await sleep(100);
      return read().offers.slice().sort((a, b) => (a.createdAt < b.createdAt ? 1 : -1));
    },

    hasUser(phone) {
      const d = read();
      return d.users.some(function (u) { return u.phone === String(phone || '').replace(/\s|-/g, ''); });
    },

    /* بيبعت الكود على واتساب لو السيرفر متظبط، وإلا وضع تجريبي */
    async requestCode(phone) {
      phone = String(phone || '').replace(/\s|-/g, '');
      if (!validPhone(phone)) throw new Error('اكتب رقم موبايل مصري صح (مثال: 01012345678)');
      const mode = await detectMode();
      if (mode === 'whatsapp') {
        const out = await postJson('api/otp/send', { phone: phone });
        return { sent: true, channel: out.channel || 'whatsapp' };
      }
      await sleep(400);
      return { sent: true, channel: 'demo', demoCode: DEMO_CODE };
    },

    /* الوضع الحالي: 'whatsapp' أو 'demo' */
    async getMode() { return detectMode(); },

    async verifyCode(phone, code, name) {
      phone = String(phone || '').replace(/\s|-/g, '');
      const mode = await detectMode();
      if (mode === 'whatsapp') {
        await postJson('api/otp/verify', { phone: phone, code: String(code || '').trim() });
      } else {
        await sleep(450);
        if (String(code || '').trim() !== DEMO_CODE) throw new Error('الكود مش صح، جرّب تاني');
      }
      const d = read();
      let user = d.users.find((u) => u.phone === phone);
      if (!user) {
        user = { phone, name: (name || '').trim() || 'لاعب جديد', joinedAt: new Date().toISOString() };
        d.users.push(user); write(d);
      } else if (name && name.trim()) {
        user.name = name.trim(); write(d);
      }
      const s = { role: 'user', phone: user.phone, name: user.name };
      setSession(s);
      return s;
    },

    async adminLogin(password) {
      await sleep(350);
      if (String(password || '') !== ADMIN_PASSWORD) throw new Error('كلمة السر غلط');
      const s = { role: 'admin', name: 'إدارة المحل' };
      setSession(s);
      return s;
    },

    logout() { clearSession(); },

    async createBooking(info) {
      await sleep(520);
      const d = read();
      const s = getSession();
      if (!s || s.role !== 'user') throw new Error('لازم تسجل دخول الأول');
      const room = d.rooms.find((r) => r.id === info.roomId);
      if (!room) throw new Error('الغرفة مش موجودة');
      const date = info.date;
      if (!date) throw new Error('اختار اليوم');
      const t = todayISO();
      if (date < t) throw new Error('التاريخ اللي فات مش متاح');
      const time = Number(info.time);
      const duration = Number(info.duration) || 1;
      const start = slotOffset(time), end = start + duration;
      if (end > LAST_SLOT_END) throw new Error('المحل بيقفل 3 الفجر، قلل المدة أو غيّر الميعاد');
      const clash = d.bookings.some((b) =>
        b.roomId === info.roomId && b.date === date && (b.status === 'pending' || b.status === 'confirmed') &&
        slotOffset(b.time) < end && slotOffset(b.time) + b.duration > start
      );
      if (clash) throw new Error('الغرفة محجوزة في الوقت ده، اختار ميعاد تاني');

      const total = room.price * duration;
      const settings = d.settings || DEFAULT_SETTINGS;
      const deposit = depositAmount(settings, total);
      const holdMinutes = Math.min(Math.max(Number(settings.holdMinutes) || 30, 5), 240);
      const holdExpiresAt = new Date(Date.now() + holdMinutes * 60000).toISOString();
      const booking = {
        id: uid('bk'), code: 'DK-' + Math.floor(1000 + Math.random() * 9000),
        phone: s.phone, name: s.name, roomId: info.roomId, roomName: room.name, pricePerHour: room.price,
        date, time, duration, total,
        deposit, depositState: 'unpaid', holdExpiresAt,
        note: (info.note || '').trim(), status: 'pending', createdAt: new Date().toISOString()
      };
      d.bookings.push(booking); write(d);
      return booking;
    },

    async myBookings() {
      await sleep(140);
      const s = getSession(); const d = read();
      if (!s || s.role !== 'user') return [];
      return d.bookings
        .filter((b) => b.phone === s.phone)
        .sort((a, b) => (a.date + a.time) < (b.date + b.time) ? 1 : -1)
        .map((b) => Object.assign({}, b, { room: d.rooms.find((r) => r.id === b.roomId) || null }));
    },

    async cancelBooking(id) {
      await sleep(300);
      const d = read(); const s = getSession();
      const b = d.bookings.find((x) => x.id === id);
      if (!b) throw new Error('الحجز مش موجود');
      if (b.phone !== (s && s.phone)) throw new Error('مش مسموح');
      if (b.status === 'confirmed') throw new Error('الحجز متأكد، كلم المحل لو عايز تلغيه');
      d.bookings = d.bookings.filter((x) => x.id !== id);
      write(d); return true;
    },

    /* ---------- طرق الدفع ---------- */
    async getPayments() {
      await sleep(110);
      return read().payments.map(function (p) { return Object.assign({}, p); });
    },

    async savePayment(id, patch) {
      await sleep(260);
      const d = read();
      const item = d.payments.find(function (p) { return p.id === id; });
      if (!item) throw new Error('طريقة الدفع مش موجودة');
      if (patch.value !== undefined) {
        const v = String(patch.value).trim();
        if (!v) throw new Error('اكتب الرقم أو العنوان');
        item.value = v;
      }
      if (patch.holder !== undefined) item.holder = String(patch.holder).trim();
      if (patch.label !== undefined) item.label = String(patch.label).trim();
      write(d);
      return item;
    },

    async addPayment(data) {
      await sleep(200);
      const d = read();
      const label = String((data && data.label) || '').trim();
      const value = String((data && data.value) || '').trim();
      if (!label) throw new Error('اكتب اسم طريقة الدفع');
      if (!value) throw new Error('اكتب الرقم أو العنوان');
      const item = {
        id: 'pay-' + Math.random().toString(36).slice(2, 7),
        kind: (data && data.kind) || 'other',
        label: label,
        value: value,
        holder: String((data && data.holder) || '').trim()
      };
      d.payments.push(item);
      write(d);
      return item;
    },

    async removePayment(id) {
      await sleep(180);
      const d = read();
      const before = d.payments.length;
      d.payments = d.payments.filter(function (p) { return p.id !== id; });
      if (d.payments.length === before) throw new Error('طريقة الدفع مش موجودة');
      write(d);
      return true;
    },

    /* ---------- العربون ---------- */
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

    /* ---------- إدارة الغرف (من لوحة المحل) ---------- */
    async saveRoom(id, patch) {
      await sleep(240);
      const d = read();
      const room = d.rooms.find(function (r) { return r.id === id; });
      if (!room) throw new Error('الغرفة مش موجودة');
      if (patch.name !== undefined) {
        const n = String(patch.name).trim();
        if (!n) throw new Error('اكتب اسم الغرفة');
        const dup = d.rooms.some(function (r) { return r.id !== id && r.name.trim() === n; });
        if (dup) throw new Error('فيه غرفة تانية بنفس الاسم');
        room.name = n;
      }
      if (patch.type !== undefined) room.type = String(patch.type).trim() || room.type;
      if (patch.screen !== undefined) room.screen = String(patch.screen).trim();
      if (patch.note !== undefined) room.note = String(patch.note).trim();
      if (patch.seats !== undefined) {
        const seats = Number(patch.seats);
        if (!(seats >= 1)) throw new Error('عدد الأفراد لازم يبقى 1 على الأقل');
        if (seats > 30) throw new Error('عدد الأفراد كبير، راجعه');
        room.seats = Math.round(seats);
      }
      if (patch.price !== undefined) {
        const price = Number(patch.price);
        if (!(price > 0)) throw new Error('اكتب سعر الساعة');
        if (price > 5000) throw new Error('السعر كبير أوي، راجعه');
        room.price = Math.round(price);
      }
      write(d);
      return Object.assign({}, room);
    },

    async addRoom(data) {
      await sleep(260);
      const d = read();
      const name = String((data && data.name) || '').trim();
      if (!name) throw new Error('اكتب اسم الغرفة');
      if (d.rooms.some(function (r) { return r.name.trim() === name; })) throw new Error('فيه غرفة بنفس الاسم');
      const price = Number(data && data.price);
      if (!(price > 0)) throw new Error('اكتب سعر الساعة');
      if (price > 5000) throw new Error('السعر كبير أوي، راجعه');
      const seats = Number(data && data.seats);
      if (!(seats >= 1)) throw new Error('اكتب عدد الأفراد');
      if (seats > 30) throw new Error('عدد الأفراد كبير، راجعه');
      const room = {
        id: 'room-' + Math.random().toString(36).slice(2, 7),
        name: name,
        type: String((data && data.type) || 'PS5').trim() || 'PS5',
        seats: Math.round(seats),
        price: Math.round(price),
        status: 'free',
        screen: String((data && data.screen) || '').trim(),
        note: String((data && data.note) || '').trim()
      };
      d.rooms.push(room);
      write(d);
      return Object.assign({}, room);
    },

    /* الحذف بيتوقف لو فيه حجز جاي أو نشط، إلا لو الأدمن أكّد بعد التحذير */
    async removeRoom(id, force) {
      await sleep(220);
      const d = read();
      const room = d.rooms.find(function (r) { return r.id === id; });
      if (!room) throw new Error('الغرفة مش موجودة');
      if (d.rooms.length <= 1) throw new Error('لازم تسيب غرفة واحدة على الأقل في المحل');
      const t = todayISO();
      const upcoming = d.bookings.filter(function (b) {
        return b.roomId === id && (b.status === 'pending' || b.status === 'confirmed') && b.date >= t;
      });
      if (upcoming.length && !force) {
        const err = new Error('الغرفة فيها ' + upcoming.length + ' حجز لسه جاي أو نشط');
        err.upcoming = upcoming.length;
        err.needsConfirm = true;
        throw err;
      }
      d.rooms = d.rooms.filter(function (r) { return r.id !== id; });
      d.bookings.forEach(function (b) {
        if (b.roomId === id) { b.roomName = b.roomName || room.name; b.roomDeleted = true; }
      });
      write(d);
      return { removed: true, upcoming: upcoming.length };
    },

    async adminBookings() {
      await sleep(160);
      const d = read();
      return d.bookings
        .slice()
        .sort((a, b) => {
          const rank = { pending: 0, confirmed: 1, rejected: 2 };
          if (rank[a.status] !== rank[b.status]) return rank[a.status] - rank[b.status];
          return (b.createdAt > a.createdAt) ? 1 : -1;
        })
        .map((b) => Object.assign({}, b, { room: d.rooms.find((r) => r.id === b.roomId) || null }));
    },

    async setBookingStatus(id, status) {
      await sleep(280);
      const d = read();
      const b = d.bookings.find((x) => x.id === id);
      if (!b) throw new Error('الحجز مش موجود');
      b.status = status; write(d);
      return b;
    },

    async toggleRoom(id) {
      await sleep(220);
      const d = read();
      const r = d.rooms.find((x) => x.id === id);
      if (!r) throw new Error('الغرفة مش موجودة');
      r.status = r.status === 'busy' ? 'free' : 'busy'; write(d);
      return r;
    },

    async sendOffer(info) {
      await sleep(400);
      if (!info.title || !info.title.trim()) throw new Error('اكتب عنوان العرض');
      const d = read();
      const offer = {
        id: uid('of'), tag: (info.tag || 'عرض جديد').trim(),
        title: info.title.trim(), body: (info.body || '').trim(), createdAt: new Date().toISOString()
      };
      d.offers.unshift(offer);
      d.seen = {};
      write(d);
      return { offer: offer, recipients: d.users.length };
    },

    async getStats() {
      await sleep(100);
      const d = read(); const t = todayISO();
      const today = d.bookings.filter((b) => b.date === t);
      return {
        todayCount: today.length,
        pending: d.bookings.filter((b) => b.status === 'pending').length,
        revenue: today.filter((b) => b.status === 'confirmed').reduce((s, b) => s + b.total, 0),
        freeRooms: d.rooms.filter((r) => r.status === 'free').length,
        totalRooms: d.rooms.length,
        users: d.users.length
      };
    },

    async getNewOffers() {
      const d = read(); const s = getSession();
      if (!s || s.role !== 'user') return [];
      const last = d.seen[s.phone];
      return d.offers.filter((o) => !last || o.createdAt > last);
    },
    async markOffersSeen() {
      const d = read(); const s = getSession();
      if (!s || s.role !== 'user') return;
      d.seen[s.phone] = new Date().toISOString(); write(d);
    },

    reset() { try { localStorage.removeItem(DB_KEY); localStorage.removeItem(SESSION_KEY); localStorage.removeItem(ADMIN_KEY); } catch (e) {} },
    todayISO: todayISO, addDays: addDays, fmtDate: fmtDate, dayLabel: dayLabel, fmtHour: fmtHour, money: money, slotOffset: slotOffset
  };

  global.PH = {
    api: api, getSession: getSession, getAdminSession: getAdminSession, setSession: setSession, clearSession: clearSession,
    fmt: { fmtDate: fmtDate, dayLabel: dayLabel, fmtHour: fmtHour, money: money, todayISO: todayISO, addDays: addDays }
  };
})(window);
