import sys


def load(p):
    return open(p, encoding='utf-8').read()


def save(p, s):
    open(p, 'w', encoding='utf-8').write(s)


def rep(s, a, b, label=''):
    if a not in s:
        print('!! missing', label, a[:80])
        sys.exit(1)
    return s.replace(a, b, 1)


# ---------------- index.html: زر دخول واضح + حالة مسجل ----------------
p = 'index.html'
s = load(p)
s = rep(s,
        """    <a class="btn btn-primary btn-sm" href="login.html">احجز دلوقتي</a>""",
        """    <div class="row" style="gap:8px">
      <a class="btn btn-sm btn-ghost" id="loginBtn" href="login.html">دخول</a>
      <a class="btn btn-primary btn-sm" href="login.html">احجز دلوقتي</a>
    </div>""", 'header cta')

s = rep(s,
        """(async function () {
  document.getElementById('waBtn').href = PHUI.waLink();""",
        """(async function () {
  /* زر الدخول: لو داخل بالفعل يبقى بيوّدي على حسابه مش على صفحة الدخول */
  (function () {
    const btn = document.getElementById('loginBtn');
    if (!btn) return;
    const user = PH.getSession();
    const admin = PH.getAdminSession();
    if (user && user.role === 'user') {
      btn.textContent = 'حسابي';
      btn.href = 'app.html';
      btn.classList.remove('btn-ghost');
      btn.classList.add('btn-ok');
    } else if (admin && admin.role === 'admin') {
      btn.textContent = 'لوحة المحل';
      btn.href = 'admin.html';
    }
  })();

  document.getElementById('waBtn').href = PHUI.waLink();""", 'login state')

s = rep(s,
        """      <a href="login.html">حجز</a>""",
        """      <a href="login.html" id="footLogin">دخول / حسابي</a>
      <a href="login.html">حجز</a>""", 'footer login')
save(p, s)
print('index ok')

# ---------------- login.html: لو مسجل دخول، مفيش تسجيل تاني ----------------
p = 'login.html'
s = load(p)
s = rep(s,
        """(function () {
  const phoneEl = document.getElementById('phone');""",
        """(function () {
  /* مسجل دخول خلاص؟ يروح على صفحته على طول، لحد ما يعمل خروج */
  const wantAdmin = new URLSearchParams(location.search).get('role') === 'admin';
  const current = PH.getSession();
  if (!wantAdmin && current && current.role === 'user') {
    location.replace('app.html');
    return;
  }

  const phoneEl = document.getElementById('phone');""", 'auto redirect')
save(p, s)
print('login ok')

# ---------------- app.html: خروج بيوضح في اللاندينج ----------------
p = 'app.html'
s = load(p)
s = rep(s,
        """  document.getElementById('logoutBtn').addEventListener('click', function () {
    PH.clearSession(); location.replace('index.html');
  });""",
        """  document.getElementById('logoutBtn').addEventListener('click', function () {
    if (!confirm('تحب تعمل خروج؟ هتحتاج تدخل تاني بكود جديد.')) return;
    PH.clearSession();
    location.replace('index.html');
  });""", 'logout confirm')
save(p, s)
print('app ok')
