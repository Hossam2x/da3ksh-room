# -*- coding: utf-8 -*-
import io, re
def rd(p): return io.open(p,encoding='utf-8').read()
def wr(p,s): io.open(p,'w',encoding='utf-8').write(s)

BAR = """
<div class="demo-bar" role="note" aria-label="نسخة تجريبية">
  <b>نسخة تجريبية</b> · الأرقام وبيانات الدفع هنا مش حقيقية · متحوّلش أي فلوس
</div>
"""

for p in ['index.html','login.html','app.html','admin.html','payments.html']:
    s = rd(p)
    if 'demo-bar' in s: continue
    m = re.search(r'<body[^>]*>', s)
    assert m, p
    s = s[:m.end()] + BAR + s[m.end():]
    wr(p, s)

p='assets/css/style.css'; s=rd(p)
s += """
/* تنبيه النسخة التجريبية */
.demo-bar{position:fixed;top:0;left:0;right:0;z-index:60;background:#f59e0b;color:#1a1206;
  font-size:11.5px;font-weight:600;line-height:1.4;padding:6px 12px;text-align:center;
  padding-top:calc(6px + env(safe-area-inset-top,0px))}
.demo-bar b{font-weight:800}
body{padding-top:var(--demo-h,0px)}
.topbar{top:var(--demo-h,0px)!important}
.pay-demo-note{margin:0 0 14px;padding:9px 12px;border-radius:12px;background:rgba(245,158,11,.12);
  border:1px solid rgba(245,158,11,.35);color:#fcd34d;font-size:12.5px;line-height:1.5}
.dep-warn{margin-top:8px;font-size:12px;color:#fcd34d;background:rgba(245,158,11,.12);
  border:1px solid rgba(245,158,11,.3);border-radius:10px;padding:7px 9px;line-height:1.5}
"""
wr(p,s)

p='assets/js/ui.js'; s=rd(p)
old = """    cfg() { return (global.DK && global.DK.config) || {}; },"""
new = """    cfg() { return (global.DK && global.DK.config) || {}; },
    /* بنقيس ارتفاع شريط النسخة التجريبية عشان الهيدر ما يتغطاش */
    demoBar() {
      const bar = document.querySelector('.demo-bar');
      if (!bar) { document.documentElement.style.setProperty('--demo-h', '0px'); return; }
      const apply = function () { document.documentElement.style.setProperty('--demo-h', bar.offsetHeight + 'px'); };
      apply();
      global.addEventListener('resize', apply);
      if (global.ResizeObserver) new global.ResizeObserver(apply).observe(bar);
    },"""
assert old in s; s = s.replace(old, new, 1)
old2 = """  global.PHUI = PHUI;"""
new2 = """  global.PHUI = PHUI;
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { PHUI.demoBar(); });
    else PHUI.demoBar();
  }"""
assert old2 in s; s = s.replace(old2, new2, 1)
wr(p,s)

p='assets/js/api.js'; s=rd(p)
old = """      payments: [
        { id: 'vodafone', kind: 'vodafone', label: 'فودافون كاش', value: '0100 123 4567', holder: 'DA3KSH Room' },
        { id: 'wallet-bmisr', kind: 'wallet', label: 'محفظة بنك مصر', value: '0111 234 5678', holder: 'DA3KSH Room' },
        { id: 'instapay', kind: 'instapay', label: 'إنستاباي', value: 'da3ksh@instapay', holder: 'DA3KSH Room' }
      ],"""
new = """      payments: [
        { id: 'vodafone', kind: 'vodafone', label: 'فودافون كاش', value: '0100 000 0000', holder: 'DA3KSH Room · تجريبي' },
        { id: 'wallet-bmisr', kind: 'wallet', label: 'محفظة بنك مصر', value: '0111 000 0000', holder: 'DA3KSH Room · تجريبي' },
        { id: 'instapay', kind: 'instapay', label: 'إنستاباي', value: 'demo@notreal', holder: 'DA3KSH Room · تجريبي' }
      ],"""
assert old in s; s = s.replace(old, new, 1)

old = """      d.settings = Object.assign({}, DEFAULT_SETTINGS, d.settings || {});"""
new = """      d.settings = Object.assign({}, DEFAULT_SETTINGS, d.settings || {});
      /* الأرقام القديمة التجريبية بتتحول لأرقام شكلها تجريبي واضح */
      const FAKE = { '0100 123 4567': '0100 000 0000', '0111 234 5678': '0111 000 0000', 'da3ksh@instapay': 'demo@notreal' };
      let migrated = false;
      (d.payments || []).forEach(function (p) {
        if (FAKE[p.value]) { p.value = FAKE[p.value]; p.holder = (p.holder || 'DA3KSH Room') + ' · تجريبي'; migrated = true; }
      });
      if (migrated) write(d);"""
assert old in s; s = s.replace(old, new, 1)
wr(p,s)

p='app.html'; s=rd(p)
old = """        <p class="dim" id="depWhere">·</p>"""
new = """        <p class="dim" id="depWhere">·</p>
        <p class="dep-warn">دي نسخة تجريبية · الرقم اللي فوق مش حقيقي · متحوّلش فلوس</p>"""
assert old in s; s = s.replace(old, new, 1)
wr(p,s)

p='payments.html'; s=rd(p)
old = """  <div id="adminNote"></div>"""
new = """  <div id="adminNote"></div>
  <p class="pay-demo-note">دي نسخة تجريبية للمحل: الأرقام اللي تحت مش أرقام حقيقية. متحوّلش عليها أي فلوس.</p>"""
assert old in s; s = s.replace(old, new, 1)
old2 = """تحوّل على المحل قبل ما تيجي، أو تدفع كاش في المكان. الأرقام دي بتاعت المحل ومتأكدة من الإدارة."""
new2 = """الدفع الأساسي كاش في المحل. لو حوّلت على المحفظة، حوّل على الرقم اللي المحل يأكده لك بنفسه."""
assert old2 in s; s = s.replace(old2, new2, 1)
wr(p,s)

for p in ['index.html','login.html','app.html','admin.html','payments.html']:
    s = rd(p)
    s = s.replace('.css?v=7', '.css?v=8').replace('.js?v=7', '.js?v=8')
    wr(p,s)
print('demo notice ok')
