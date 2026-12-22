# -*- coding: utf-8 -*-
import io
def rd(p): return io.open(p,encoding='utf-8').read()
def wr(p,s): io.open(p,'w',encoding='utf-8').write(s)

# ---------- admin.html ----------
p='admin.html'; s=rd(p)

old = """  <section class="admin-sec" id="roomsSec">"""
new = """  <section class="admin-sec" id="depositSec">
    <h2>العربون <span class="cnt">مبلغ ثابت أو نسبة</span></h2>
    <div id="depEdits"></div>
    <p class="dim" style="margin-top:8px">الحجز بيفضل «قيد المراجعة» لحد ما اللاعب يبعت صورة التحويل على واتساب المحل وإنت توافق عليه. لو العربون ما وصلش في المدة اللي تحددها، الحجز بيتمسح لوحده والغرفة بتتحرر.</p>
  </section>

  <section class="admin-sec" id="roomsSec">"""
assert old in s; s = s.replace(old, new, 1)

# booking card deposit line
old = """        (b.note ? '<div class="dim">ملاحظة: ' + PHUI.esc(b.note) + '</div>' : '') +
        acts + '</div>';"""
new = """        (b.note ? '<div class="dim">ملاحظة: ' + PHUI.esc(b.note) + '</div>' : '') +
        '<div class="dep-line ' + depClass(b) + '">' + depText(b) + '</div>' +
        acts + '</div>';"""
assert old in s; s = s.replace(old, new, 1)

# helpers + renderDeposit before renderRoomEdits
old = """  function roomField(label, inner, mt) {"""
new = """  function depClass(b) {
    if (!b.deposit) return 'wait';
    if (b.status === 'confirmed') return 'ok';
    if (b.status === 'expired') return 'bad';
    if (b.depositState === 'sent') return 'wait';
    return 'bad';
  }
  function depText(b) {
    if (!b.deposit) return 'بدون عربون';
    if (b.status === 'confirmed') return 'العربون ' + b.deposit + ' ج.م · الحجز متأكد';
    if (b.status === 'expired') return 'العربون ' + b.deposit + ' ج.م · الوقت عدّى من غير تحويل · الحجز اتشال';
    if (b.depositState === 'sent') return 'العربون ' + b.deposit + ' ج.م · اللاعب قال إنه بعت الصورة · مستني موافقتك';
    const left = b.holdExpiresAt ? Math.max(0, Math.round((new Date(b.holdExpiresAt).getTime() - Date.now()) / 60000)) : 0;
    return 'العربون ' + b.deposit + ' ج.م · لسه ما اتبعتش · فاضل ' + left + ' دقيقة';
  }

  async function renderDeposit() {
    const cfg = await PH.api.getDepositConfig();
    const pays = await PH.api.getPayments();
    const opt = pays.map(function (p) {
      return '<option value="' + p.id + '"' + (p.id === cfg.methodId ? ' selected' : '') + '>' +
        PHUI.esc(p.label) + ' · ' + PHUI.esc(p.value) + '</option>';
    }).join('');
    document.getElementById('depEdits').innerHTML =
      '<div class="pay-edit">' +
      '<div class="pe-head"><div class="pe-label">إعدادات العربون</div><span class="pill neutral">بيتحسب على كل حجز جديد</span></div>' +
      roomField('طريقة الحساب', '<select class="input" id="depMode">' +
        '<option value="fixed"' + (cfg.mode === 'fixed' ? ' selected' : '') + '>مبلغ ثابت لكل حجز</option>' +
        '<option value="percent"' + (cfg.mode === 'percent' ? ' selected' : '') + '>نسبة من إجمالي الحجز</option>' +
        '</select>') +
      roomField('القيمة', '<input class="input ltr" type="number" inputmode="numeric" min="1" id="depValue" value="' + cfg.value + '">', true) +
      roomField('بتتحول على', '<select class="input" id="depMethod">' + opt + '</select>', true) +
      roomField('مدة الحجز المؤقت (دقيقة)', '<input class="input ltr" type="number" inputmode="numeric" min="5" max="240" id="depHold" value="' + cfg.holdMinutes + '">', true) +
      '<p class="dim" style="margin-top:10px" id="depHelp">·</p>' +
      '<button class="btn btn-primary btn-block" id="saveDepBtn" style="margin-top:10px">حفظ إعدادات العربون</button>' +
      '</div>';

    const help = document.getElementById('depHelp');
    function refreshHelp() {
      const mode = document.getElementById('depMode').value;
      const val = Number(document.getElementById('depValue').value) || 0;
      help.textContent = mode === 'percent'
        ? 'كل حجز جديد هيتطلب ' + val + '% من إجماليه عربون، والباقي كاش في المحل.'
        : 'كل حجز جديد هيتطلب ' + val + ' ج.م عربون (أو إجمالي الحجز لو أقل)، والباقي كاش في المحل.';
    }
    refreshHelp();
    document.getElementById('depMode').addEventListener('change', refreshHelp);
    document.getElementById('depValue').addEventListener('input', refreshHelp);

    document.getElementById('saveDepBtn').addEventListener('click', async function () {
      const btn = this;
      btn.disabled = true; btn.textContent = 'بيحفظ…';
      try {
        await PH.api.saveDepositSettings({
          mode: document.getElementById('depMode').value,
          value: document.getElementById('depValue').value,
          methodId: document.getElementById('depMethod').value,
          holdMinutes: document.getElementById('depHold').value
        });
        PHUI.toast('إعدادات العربون اتحفظت');
        renderDeposit();
      } catch (e) {
        PHUI.toast(e.message);
        btn.disabled = false; btn.textContent = 'حفظ إعدادات العربون';
      }
    });
  }

  function roomField(label, inner, mt) {"""
assert old in s; s = s.replace(old, new, 1)

# boot
old = "    renderKpis(); renderBookings(); renderRoomEdits(); renderPayments();"
new = "    renderKpis(); renderBookings(); renderDeposit(); renderRoomEdits(); renderPayments();"
assert old in s; s = s.replace(old, new, 1)
wr(p,s)

# ---------- index.html + login.html copy ----------
p='index.html'; s=rd(p)
old = """      <p class="dim" style="margin-top:12px">الدفع كاش في المحل · الحجز مجاني ومش بياخد أي عربون.</p>"""
new = """      <p class="dim" style="margin-top:12px">الحجز بيتم بعربون بسيط على المحفظة أو إنستاباي · الباقي كاش في المحل.</p>"""
assert old in s; s = s.replace(old, new, 1)
wr(p,s)

p='login.html'; s=rd(p)
old = """DA3KSH Room · الدفع كاش في المحل · الحجز مجاني"""
new = """DA3KSH Room · الحجز بعربون بسيط والباقي كاش في المحل"""
assert old in s; s = s.replace(old, new, 1)
wr(p,s)

# ---------- css ----------
p='assets/css/style.css'; s=rd(p)
s += """
/* العربون */
.dep-preview{margin-top:10px;font-size:13px;color:var(--muted);background:rgba(255,255,255,.04);border:1px solid var(--line);border-radius:12px;padding:10px 12px;line-height:1.6}
.dep-preview b{color:#ffd166}
.dep-box{margin:4px 0;padding:14px;border-radius:16px;background:rgba(255,45,155,.07);border:1px solid rgba(255,45,155,.28);text-align:right}
.dep-amt{font-size:15px;font-weight:600;margin-bottom:6px}
.dep-amt b{color:#ffd166;font-size:19px}
.dep-line{font-size:12.5px;margin-top:8px;padding:7px 10px;border-radius:10px;line-height:1.6}
.dep-line.ok{background:rgba(52,211,153,.12);color:#6ee7b7}
.dep-line.wait{background:rgba(251,191,36,.12);color:#fcd34d}
.dep-line.bad{background:rgba(251,113,133,.12);color:#fda4af}
.pay-edit[data-room-card] .pe-row{flex-wrap:wrap}
.pay-edit[data-room-card] .pe-row .btn{flex:1 1 44%}
"""
wr(p,s)
print('admin + copy + css ok')
