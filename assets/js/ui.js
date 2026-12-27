/* أدوات واجهة مشتركة */
(function (global) {
  'use strict';
  const PHUI = {
    qs(sel, root) { return (root || document).querySelector(sel); },
    qsa(sel, root) { return Array.from((root || document).querySelectorAll(sel)); },
    esc(s) {
      return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
        return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
      });
    },
    toast(msg, ms) {
      let t = document.getElementById('toast');
      if (!t) { t = document.createElement('div'); t.id = 'toast'; document.body.appendChild(t); }
      t.textContent = msg; t.classList.add('show');
      clearTimeout(t._h); t._h = setTimeout(function () { t.classList.remove('show'); }, ms || 2600);
    },
    pill(status) {
      const map = {
        pending: ['pending', 'قيد المراجعة'],
        confirmed: ['confirmed', 'متأكد'],
        rejected: ['rejected', 'مرفوض'],
        expired: ['rejected', 'انتهى وقته'],
        busy: ['busy', 'مشغول'],
        free: ['free', 'متاح']
      };
      const m = map[status] || ['neutral', status];
      return '<span class="pill ' + m[0] + '"><i class="pd"></i>' + m[1] + '</span>';
    },
    requireUser() {
      const s = PH.getSession();
      if (s && s.role === 'user') return s;
      const admin = PH.getAdminSession();
      if (admin && admin.role === 'admin') { location.replace('admin.html'); return null; }
      location.replace('login.html');
      return null;
    },
    requireAdmin() {
      const s = PH.getAdminSession();
      if (!s || s.role !== 'admin') return null;
      return s;
    },
    cfg() { return (global.DK && global.DK.config) || {}; },
    /* بيكتب اسم البراند والمدينة وعنوان التاب من config.js في كل مكان معلّم data-brand */
    brand() {
      const c = this.cfg();
      const name = c.brand || 'لاونج بلايستشن';
      const sub = [c.venue, c.city].filter(Boolean).join(' · ');
      this.qsa('[data-brand]').forEach(function (el) { el.textContent = name; });
      this.qsa('[data-brand-sub]').forEach(function (el) { el.textContent = sub; });
      this.qsa('[data-brand-mark]').forEach(function (el) { el.textContent = c.mark || 'LP'; });
      const page = (document.body && document.body.getAttribute('data-page')) || '';
      const t = (c.titles || {})[page];
      if (t) document.title = page === 'landing' ? name + ' · ' + t : t + ' · ' + name;
    },
    /* بنقيس ارتفاع شريط النسخة التجريبية عشان الهيدر ما يتغطاش */
    demoBar() {
      const bar = document.querySelector('.demo-bar');
      if (!bar) { document.documentElement.style.setProperty('--demo-h', '0px'); return; }
      const apply = function () { document.documentElement.style.setProperty('--demo-h', bar.offsetHeight + 'px'); };
      apply();
      global.addEventListener('resize', apply);
      if (global.ResizeObserver) new global.ResizeObserver(apply).observe(bar);
    },
    waLink(text) {
      const c = this.cfg();
      return 'https://wa.me/' + (c.whatsapp || '201000000000') + '?text=' +
        encodeURIComponent(text || ('أهلاً، عايز أحجز غرفة في ' + (c.brand || 'لاونج بلايستشن')));
    },
    telLink() { return 'tel:' + (this.cfg().phone || '+201000000000'); }
  };
  global.PHUI = PHUI;
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { PHUI.brand(); PHUI.demoBar(); });
    else { PHUI.brand(); PHUI.demoBar(); }
  }
})(window);
