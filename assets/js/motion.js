/* حركة خفيفة: ظهور عند التمرير + انتقالات + عدّاد أرقام */
(function (global) {
  'use strict';
  var reduced = function () {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  };

  var DKM = {
    enabled: false,

    init: function () {
      if (reduced()) return;                 // مفيش أي حركة لو المستخدم طالب تقليلها
      this.enabled = true;
      document.documentElement.classList.add('js-anim');
      var booting = this.boot();
      this.hero(booting);
      this.reveals();
      this.links();
    },

    /* لحظة تشغيل: أول زيارة في الجلسة بس، وبتتقفل خالص مع تقليل الحركة */
    boot: function () {
      if (document.body.getAttribute('data-page') !== 'landing') return false;
      if (!document.querySelector('.hero')) return false;
      var KEY = 'dk.booted.v1';
      try { if (sessionStorage.getItem(KEY)) return false; sessionStorage.setItem(KEY, '1'); }
      catch (e) { /* التخزين مقفول: منعملهاش عشان ما تتكررش مع كل صفحة */ return false; }

      var el = document.createElement('div');
      el.className = 'dk-boot';
      el.setAttribute('aria-hidden', 'true');
      el.innerHTML = '<i class="dk-boot-sweep"></i><i class="dk-boot-dot"></i>';
      document.documentElement.classList.add('dk-booting');
      document.documentElement.appendChild(el);

      setTimeout(function () { el.classList.add('is-out'); }, 700);
      setTimeout(function () {
        if (el.parentNode) el.parentNode.removeChild(el);
        document.documentElement.classList.remove('dk-booting');
        document.body.classList.add('dk-booted');
      }, 1000);
      return true;
    },

    hero: function (afterBoot) {
      var list = document.querySelectorAll('.hero-in');
      if (!list.length) return;
      var show = function () {
        requestAnimationFrame(function () {
          requestAnimationFrame(function () {
            Array.prototype.forEach.call(list, function (el) { el.classList.add('in'); });
          });
        });
      };
      if (afterBoot) setTimeout(show, 620); else show();
    },

    reveals: function () {
      var els = Array.prototype.slice.call(document.querySelectorAll('[data-reveal]'));
      if (!els.length) return;
      if (!('IntersectionObserver' in window)) {
        els.forEach(function (el) { el.classList.add('is-in'); });
        return;
      }
      var io = this._io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (!e.isIntersecting) return;
          e.target.classList.add('is-in');
          io.unobserve(e.target);
        });
      }, { rootMargin: '0px 0px -6% 0px', threshold: 0.06 });
      els.forEach(function (el, i) {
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
    },

    links: function () {
      document.addEventListener('click', function (ev) {
        var a = ev.target && ev.target.closest ? ev.target.closest('a[href]') : null;
        if (!a) return;
        var href = a.getAttribute('href') || '';
        if (!href || href.charAt(0) === '#' || a.target === '_blank' || a.hasAttribute('download')) return;
        if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.button !== 0) return;
        if (a.host && a.host !== location.host) return;
        if (!/\.html?(\?|$)/.test(href)) return;
        ev.preventDefault();
        document.body.classList.add('dk-leaving');
        setTimeout(function () { location.href = a.href; }, 130);
      }, true);
    },

    /* عدّاد أرقام: بيحافظ على أي لاحقة زي «ج.م» أو «/5» */
    countTo: function (el, to, suffix, ms) {
      if (!el) return;
      to = Number(to) || 0;
      if (!this.enabled) { el.textContent = to + (suffix || ''); return; }
      var from = Number(el.getAttribute('data-dk-from'));
      if (isNaN(from)) from = 0;
      var dur = ms || 520, t0 = performance.now();
      el.setAttribute('data-dk-from', to);
      function step(t) {
        var p = Math.min((t - t0) / dur, 1);
        var e = 1 - Math.pow(1 - p, 3);
        el.textContent = Math.round(from + (to - from) * e) + (suffix || '');
        if (p < 1) requestAnimationFrame(step);
      }
      requestAnimationFrame(step);
    },

    flash: function (el, cls, ms) {
      if (!el || !this.enabled) return;
      el.classList.add(cls);
      setTimeout(function () { el.classList.remove(cls); }, ms || 1000);
    }
  };

  global.DKM = DKM;
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { DKM.init(); });
  } else {
    DKM.init();
  }
})(window);
