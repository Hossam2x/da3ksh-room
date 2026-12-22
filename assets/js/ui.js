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
    waLink(text) {
      const c = this.cfg();
      return 'https://wa.me/' + (c.whatsapp || '201001234567') + '?text=' +
        encodeURIComponent(text || ('أهلاً، عايز أحجز غرفة في ' + (c.name || 'DA3KSH Room')));
    },
    telLink() { return 'tel:' + (this.cfg().phone || '+201001234567'); }
  };
  global.PHUI = PHUI;
})(window);
