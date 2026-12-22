import sys

p = 'index.html'
s = open(p, encoding='utf-8').read()


def rep(a, b):
    global s
    if a not in s:
        print('!! missing', a[:70])
        sys.exit(1)
    s = s.replace(a, b, 1)


rep("""      <a class="btn btn-sm btn-ghost" id="loginBtn" href="login.html">دخول</a>
      <a class="btn btn-primary btn-sm" href="login.html">احجز دلوقتي</a>""",
    """      <a class="btn btn-sm btn-ghost" id="loginBtn" href="login.html">دخول</a>
      <a class="btn btn-primary btn-sm" href="login.html">احجز</a>""")
open(p, 'w', encoding='utf-8').write(s)
print('header ok')

css = open('assets/css/motion.css', encoding='utf-8').read()
css += """
/* ---------- تظبيط الهيدر على الموبايل ---------- */
@media (max-width:430px){
  .topbar-in{gap:6px}
  .topbar-in .brand .neonword{font-size:15px}
  .topbar-in .brand small{font-size:10px}
  .topbar-in .btn-sm{padding:8px 10px;font-size:12.5px;border-radius:10px}
  .topbar-in .logo{width:34px;height:34px;font-size:11px}
}
"""
open('assets/css/motion.css', 'w', encoding='utf-8').write(css)
print('css ok')
