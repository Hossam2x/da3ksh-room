import sys


def load(p):
    return open(p, encoding='utf-8').read()


def save(p, s):
    open(p, 'w', encoding='utf-8').write(s)


def rep(s, a, b, label=''):
    if a not in s:
        print('!! missing', label, a[:70])
        sys.exit(1)
    return s.replace(a, b, 1)


# ---------------- motion.js : watch dynamically added [data-reveal] ----------------
p = 'assets/js/motion.js'
s = load(p)
s = rep(s, """      var io = new IntersectionObserver(function (entries) {""",
        """      var io = this._io = new IntersectionObserver(function (entries) {""", 'io')
s = rep(s, """      els.forEach(function (el, i) {
        el.style.transitionDelay = (Math.min(i % 4, 3) * 45) + 'ms';
        io.observe(el);
      });
    },""",
        """      els.forEach(function (el, i) {
        el.style.transitionDelay = (Math.min(i % 4, 3) * 45) + 'ms';
        io.observe(el);
      });
      this.watch();
    },

    /* عناصر بتترندر بعد كده (كروت الأسعار والعروض) بتتسجل لوحدها */
    watch: function () {
      var io = this._io;
      if (!io || !('MutationObserver' in window)) return;
      var mo = new MutationObserver(function (muts) {
        muts.forEach(function (m) {
          Array.prototype.forEach.call(m.addedNodes || [], function (n) {
            if (!n || n.nodeType !== 1) return;
            var list = (n.matches && n.matches('[data-reveal]')) ? [n] : [];
            if (n.querySelectorAll) {
              list = list.concat(Array.prototype.slice.call(n.querySelectorAll('[data-reveal]')));
            }
            list.forEach(function (el) {
              if (!el.classList.contains('is-in')) io.observe(el);
            });
          });
        });
      });
      mo.observe(document.body, { childList: true, subtree: true });
    },""", 'watch')
save(p, s)
print('motion.js ok')

# ---------------- app.html : stagger + status change ----------------
p = 'app.html'
s = load(p)
s = rep(s, """  /* ---------- rooms ---------- */
  async function renderRooms() {
    rooms = await PH.api.getRooms();""",
        """  /* ---------- rooms ---------- */
  let roomsFirstRender = true;
  const lastStatus = {};
  async function renderRooms() {
    rooms = await PH.api.getRooms();""", 'rooms head')
s = rep(s, """      return '<div class="room-card ' + r.status + '">' +""",
        """      return '<div class="room-card ' + r.status + '" data-rid="' + r.id + '">' +""", 'card rid')
s = rep(s, """    PHUI.qsa('[data-book]').forEach(function (b) {
      b.addEventListener('click', function () { openSheet(b.dataset.book); });
    });
  }""",
        """    PHUI.qsa('#roomList .room-card').forEach(function (card, i) {
      const id = card.getAttribute('data-rid');
      const status = card.classList.contains('free') ? 'free' : 'busy';
      if (!roomsFirstRender && lastStatus[id] && lastStatus[id] !== status) {
        card.classList.add('dk-changed');
        setTimeout(function () { card.classList.remove('dk-changed'); }, 950);
      }
      lastStatus[id] = status;
      if (roomsFirstRender && window.DKM && DKM.enabled) {
        card.classList.add('dk-card-in');
        card.style.animationDelay = (i * 45) + 'ms';
      }
    });
    roomsFirstRender = false;

    PHUI.qsa('[data-book]').forEach(function (b) {
      b.addEventListener('click', function () { openSheet(b.dataset.book); });
    });
  }""", 'rooms tail')
save(p, s)
print('app.html ok')

# ---------------- admin.html : counters + approve flash ----------------
p = 'admin.html'
s = load(p)
s = rep(s, """  async function renderKpis() {
    const st = await PH.api.getStats();
    document.getElementById('userCount').textContent = st.users;
    document.getElementById('todayLabel').textContent = PH.fmt.fmtDate(PH.api.todayISO()) + ' · ' + PH.fmt.fmtHour(new Date().getHours());
    document.getElementById('kpis').innerHTML =
      '<div class="kpi"><b>' + st.todayCount + '</b><span>حجوزات النهارده</span></div>' +
      '<div class="kpi hi"><b>' + st.pending + '</b><span>في انتظار الموافقة</span></div>' +
      '<div class="kpi"><b>' + st.revenue + ' <small style="font-size:11px;color:var(--dim)">ج.م</small></b><span>إيراد النهارده (كاش)</span></div>' +
      '<div class="kpi"><b>' + st.freeRooms + '/' + st.totalRooms + '</b><span>غرف متاحة</span></div>';
  }""",
        """  const kpiPrev = {};
  function kpiCell(key, value, suffix, extraClass) {
    const from = (key in kpiPrev) ? kpiPrev[key] : 0;
    kpiPrev[key] = value;
    return '<div class="kpi' + (extraClass ? ' ' + extraClass : '') + '"><b data-kpi="' + key + '" data-from="' + from +
      '" data-to="' + value + '" data-suffix="' + (suffix || '') + '">' + value + (suffix || '') + '</b>';
  }

  async function renderKpis() {
    const st = await PH.api.getStats();
    document.getElementById('userCount').textContent = st.users;
    document.getElementById('todayLabel').textContent = PH.fmt.fmtDate(PH.api.todayISO()) + ' · ' + PH.fmt.fmtHour(new Date().getHours());
    document.getElementById('kpis').innerHTML =
      kpiCell('today', st.todayCount, '', '') + '<span>حجوزات النهارده</span></div>' +
      kpiCell('pending', st.pending, '', 'hi') + '<span>في انتظار الموافقة</span></div>' +
      kpiCell('revenue', st.revenue, ' ج.م', '') + '<span>إيراد النهارده (كاش)</span></div>' +
      '<div class="kpi"><b>' + st.freeRooms + '/' + st.totalRooms + '</b><span>غرف متاحة</span></div>';

    PHUI.qsa('#kpis [data-kpi]').forEach(function (b) {
      const to = Number(b.getAttribute('data-to')) || 0;
      const from = Number(b.getAttribute('data-from')) || 0;
      const suffix = b.getAttribute('data-suffix') || '';
      if (!window.DKM || !DKM.enabled || from === to) { b.textContent = to + suffix; return; }
      b.classList.add('dk-bump');
      setTimeout(function () { b.classList.remove('dk-bump'); }, 650);
      const t0 = performance.now();
      (function step(t) {
        const p = Math.min((t - t0) / 520, 1);
        const e = 1 - Math.pow(1 - p, 3);
        b.textContent = Math.round(from + (to - from) * e) + suffix;
        if (p < 1) requestAnimationFrame(step);
      })(t0);
    });
  }""", 'kpis')
s = rep(s, """      return '<div class="admin-bk ' + b.status + '">' +""",
        """      return '<div class="admin-bk ' + b.status + '" data-bid="' + b.id + '">' +""", 'bk bid')
s = rep(s, """        await PH.api.setBookingStatus(btn.dataset.ok, 'confirmed');
        PHUI.toast('الحجز اتأكد'); renderBookings(); renderKpis();""",
        """        await PH.api.setBookingStatus(btn.dataset.ok, 'confirmed');
        PHUI.toast('الحجز اتأكد');
        await renderBookings(); renderKpis();
        if (window.DKM) DKM.flash(document.querySelector('.admin-bk[data-bid="' + btn.dataset.ok + '"]'), 'dk-approved');""", 'ok flash')
s = rep(s, """        await PH.api.setBookingStatus(btn.dataset.no, 'rejected');
        PHUI.toast('الحجز اترفض'); renderBookings(); renderKpis();""",
        """        await PH.api.setBookingStatus(btn.dataset.no, 'rejected');
        PHUI.toast('الحجز اترفض');
        await renderBookings(); renderKpis();
        if (window.DKM) DKM.flash(document.querySelector('.admin-bk[data-bid="' + btn.dataset.no + '"]'), 'dk-rejected');""", 'no flash')
save(p, s)
print('admin.html ok')
