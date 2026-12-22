# -*- coding: utf-8 -*-
import io

def rd(p): return io.open(p,encoding='utf-8').read()
def wr(p,s): io.open(p,'w',encoding='utf-8').write(s)

# ---- index.html ----
p='index.html'; s=rd(p)
old = """    <div class="cell"><b>5</b><span>غرف PS5 <span class="ph-tag">مبدئي</span></span></div>
    <div class="cell"><b>8</b><span>أفراد في أكبر غرفة</span></div>"""
new = """    <div class="cell"><b id="roomCount">5</b><span>غرف PS5 <span class="ph-tag">مبدئي</span></span></div>
    <div class="cell"><b id="maxSeats">8</b><span>أفراد في أكبر غرفة</span></div>"""
assert old in s; s = s.replace(old, new, 1)

old = """  const rooms = await PH.api.getRooms();
"""
new = """  const rooms = await PH.api.getRooms();
  const countEl = document.getElementById('roomCount');
  const seatsEl = document.getElementById('maxSeats');
  if (countEl) countEl.textContent = rooms.length;
  if (seatsEl) seatsEl.textContent = rooms.reduce(function (m, r) { return Math.max(m, r.seats || 0); }, 0) || '·';
"""
assert old in s; s = s.replace(old, new, 1)

old = """      '<div class="sub">' + PHUI.esc(r.type) + ' · ' + PHUI.esc(r.screen) + ' · لحد ' + r.seats + ' أفراد</div></div>' +"""
new = """      '<div class="sub">' + PHUI.esc(r.type) + (r.screen ? ' · ' + PHUI.esc(r.screen) : '') + ' · لحد ' + r.seats + ' أفراد</div>' +
      (r.note ? '<div class="dim" style="font-size:12px;margin-top:4px">' + PHUI.esc(r.note) + '</div>' : '') + '</div>' +"""
assert old in s; s = s.replace(old, new, 1)
wr(p,s)

# ---- app.html ----
p='app.html'; s=rd(p)
old = """        '<div class="meta">' + PHUI.esc(r.type) + ' · ' + PHUI.esc(r.screen) + ' · لحد ' + r.seats + ' أفراد</div></div>' +"""
new = """        '<div class="meta">' + PHUI.esc(r.type) + (r.screen ? ' · ' + PHUI.esc(r.screen) : '') + ' · لحد ' + r.seats + ' أفراد</div></div>' +"""
assert old in s; s = s.replace(old, new, 1)

old = """        '<div class="rm">' + PHUI.esc(b.room ? b.room.name : 'غرفة') + ' · ' + money(b.total) + ' كاش في المحل</div></div>' +"""
new = """        '<div class="rm">' + PHUI.esc(b.room ? b.room.name : (b.roomName || 'غرفة')) + (b.room ? '' : ' · الغرفة اتشالت من الموقع') + ' · ' + money(b.total) + ' كاش في المحل</div></div>' +"""
assert old in s; s = s.replace(old, new, 1)
wr(p,s)
print('index + app ok')
