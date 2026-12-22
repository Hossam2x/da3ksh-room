# -*- coding: utf-8 -*-
import io

def rd(p): return io.open(p,encoding='utf-8').read()
def wr(p,s): io.open(p,'w',encoding='utf-8').write(s)

p='admin.html'; s=rd(p)

# 1) section markup
old = """  <section class="admin-sec">
    <h2>حالة الغرف <span class="cnt">اضغط على السويتش عشان تحوّل الغرفة مشغولة أو متاحة</span></h2>
    <div class="contact-box" id="roomToggles"></div>
  </section>"""
new = """  <section class="admin-sec" id="roomsSec">
    <h2>الغرف <span class="cnt">عدّل · أضف · احذف</span></h2>
    <div id="roomEdits"></div>
    <p class="dim" style="margin-top:8px">أي تعديل هنا بيظهر فوراً للاعبين في «الغرف والأسعار» وفي الحجز. السعر الجديد بيسري على الحجوزات الجديدة، والحجز المتأكد بيفضل بسعره اللي اتفق عليه.</p>
  </section>"""
assert old in s; s = s.replace(old, new, 1)

# 2) replace renderRooms function
start = s.index("  async function renderRooms() {")
end = s.index("\n  }\n\n  document.getElementById('sendOfferBtn')", start) + len("\n  }")
newfn = """  function roomField(label, inner, mt) {
    return '<div class="field"' + (mt ? ' style="margin-top:8px"' : '') + '><label>' + label + '</label>' + inner + '</div>';
  }

  async function renderRoomEdits() {
    const rooms = await PH.api.getRooms();

    const cards = rooms.map(function (r) {
      const on = r.status === 'free';
      return '<div class="pay-edit" data-room-card="' + r.id + '">' +
        '<div class="pe-head"><div class="pe-label">' + PHUI.esc(r.name) + '</div>' + PHUI.pill(r.status) + '</div>' +
        roomField('اسم الغرفة', '<input class="input" data-rf="name" value="' + PHUI.esc(r.name) + '">') +
        roomField('السعر بالساعة (ج.م)', '<input class="input ltr" type="number" inputmode="numeric" min="1" data-rf="price" value="' + r.price + '">', true) +
        roomField('عدد الأفراد', '<input class="input ltr" type="number" inputmode="numeric" min="1" data-rf="seats" value="' + r.seats + '">', true) +
        roomField('المواصفات (شاشة / بروجيكتور / كنب / تكييف)', '<input class="input" data-rf="screen" value="' + PHUI.esc(r.screen || '') + '" placeholder="مثال: شاشة 55 بوصة + كنب + تكييف">', true) +
        roomField('وصف إضافي', '<input class="input" data-rf="note" value="' + PHUI.esc(r.note || '') + '" placeholder="مثال: تاخد شلة لحد 6 أفراد">', true) +
        '<div class="pe-row" style="margin-top:10px">' +
        '<button class="btn btn-sm btn-primary" data-rsave="' + r.id + '">حفظ التعديل</button>' +
        '<button class="btn btn-sm" data-rtoggle="' + r.id + '">' + (on ? 'خليها مشغولة' : 'خليها متاحة') + '</button>' +
        '<button class="btn btn-sm btn-bad" data-rdel="' + r.id + '">حذف الغرفة</button>' +
        '</div></div>';
    }).join('');

    const addForm =
      '<div class="pay-edit pay-new" id="roomNew">' +
      '<div class="pe-head"><div class="pe-label">إضافة غرفة جديدة</div><span class="pill neutral">بتظهر للاعبين فوراً</span></div>' +
      roomField('اسم الغرفة', '<input class="input" id="newRoomName" placeholder="مثال: غرفة 6">') +
      roomField('السعر بالساعة (ج.م)', '<input class="input ltr" type="number" inputmode="numeric" min="1" id="newRoomPrice" placeholder="70">', true) +
      roomField('عدد الأفراد', '<input class="input ltr" type="number" inputmode="numeric" min="1" id="newRoomSeats" placeholder="4">', true) +
      roomField('المواصفات (شاشة / بروجيكتور / كنب / تكييف)', '<input class="input" id="newRoomScreen" placeholder="شاشة 55 بوصة + كنب + تكييف">', true) +
      roomField('وصف إضافي', '<input class="input" id="newRoomNote" placeholder="اختياري">', true) +
      '<button class="btn btn-primary btn-block" id="addRoomBtn" style="margin-top:12px">إضافة الغرفة</button>' +
      '</div>';

    document.getElementById('roomEdits').innerHTML = cards + addForm;

    PHUI.qsa('[data-rsave]').forEach(function (btn) {
      btn.addEventListener('click', async function () {
        const card = btn.closest('[data-room-card]');
        const patch = {
          name: card.querySelector('[data-rf="name"]').value,
          price: card.querySelector('[data-rf="price"]').value,
          seats: card.querySelector('[data-rf="seats"]').value,
          screen: card.querySelector('[data-rf="screen"]').value,
          note: card.querySelector('[data-rf="note"]').value
        };
        btn.disabled = true; btn.textContent = 'بيحفظ…';
        try {
          await PH.api.saveRoom(btn.dataset.rsave, patch);
          PHUI.toast('الغرفة اتحفظت وظهرت للاعبين');
          await renderRoomEdits(); renderKpis();
        } catch (e) {
          PHUI.toast(e.message);
          btn.disabled = false; btn.textContent = 'حفظ التعديل';
        }
      });
    });

    PHUI.qsa('[data-rtoggle]').forEach(function (btn) {
      btn.addEventListener('click', async function () {
        const r = await PH.api.toggleRoom(btn.dataset.rtoggle);
        PHUI.toast(r.name + ' بقى ' + (r.status === 'free' ? 'متاح' : 'مشغول'));
        await renderRoomEdits(); renderKpis();
      });
    });

    PHUI.qsa('[data-rdel]').forEach(function (btn) {
      btn.addEventListener('click', async function () {
        const card = btn.closest('[data-room-card]');
        const name = card.querySelector('[data-rf="name"]').value || 'الغرفة';
        const id = btn.dataset.rdel;
        btn.disabled = true;
        try {
          await PH.api.removeRoom(id, false);
          PHUI.toast('الغرفة اتشالت');
          await renderRoomEdits(); renderKpis();
          return;
        } catch (e) {
          btn.disabled = false;
          if (!e.needsConfirm) { PHUI.toast(e.message); return; }
          const ok = confirm('«' + name + '» فيها ' + e.upcoming + ' حجز لسه جاي أو نشط.\\nلو حذفتها، الحجوزات دي هتفضل في السجل بس الغرفة مش هتظهر للاعبين.\\nتكمل؟');
          if (!ok) return;
          btn.disabled = true;
          try {
            await PH.api.removeRoom(id, true);
            PHUI.toast('الغرفة اتشالت، وحجوزاتها فضلت في السجل');
            await renderRoomEdits(); renderKpis();
          } catch (e2) { PHUI.toast(e2.message); btn.disabled = false; }
        }
      });
    });

    const addBtn = document.getElementById('addRoomBtn');
    if (addBtn) addBtn.addEventListener('click', async function () {
      addBtn.disabled = true; addBtn.textContent = 'بيضيف…';
      try {
        await PH.api.addRoom({
          name: document.getElementById('newRoomName').value,
          price: document.getElementById('newRoomPrice').value,
          seats: document.getElementById('newRoomSeats').value,
          screen: document.getElementById('newRoomScreen').value,
          note: document.getElementById('newRoomNote').value
        });
        PHUI.toast('الغرفة اتضافت وظهرت للاعبين');
        await renderRoomEdits(); renderKpis();
      } catch (e) {
        PHUI.toast(e.message);
        addBtn.disabled = false; addBtn.textContent = 'إضافة الغرفة';
      }
    });
  }"""
s = s[:start] + newfn + s[end:]

# 3) booking card fallback for a removed room
old = "'<div class=\"det\"><b>' + PHUI.esc(b.room ? b.room.name : '·') + '</b>"
new = "'<div class=\"det\"><b>' + PHUI.esc(b.room ? b.room.name : (b.roomName ? b.roomName + ' (اتشالت)' : '·')) + '</b>"
assert old in s; s = s.replace(old, new, 1)

# 4) boot call
old = "    renderKpis(); renderBookings(); renderRooms(); renderPayments();"
new = "    renderKpis(); renderBookings(); renderRoomEdits(); renderPayments();"
assert old in s; s = s.replace(old, new, 1)

wr(p,s)
print('admin.html ok')
