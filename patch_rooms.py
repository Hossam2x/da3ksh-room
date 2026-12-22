# -*- coding: utf-8 -*-
import io

def rd(p): return io.open(p,encoding='utf-8').read()
def wr(p,s): io.open(p,'w',encoding='utf-8').write(s)

p='assets/js/api.js'; s=rd(p)

old = "      d.users = d.users || []; d.seen = d.seen || {};"
new = """      d.users = d.users || []; d.seen = d.seen || {};
      d.rooms.forEach(function (r) {
        if (r.price === undefined || r.price === null) r.price = 0;
        if (r.seats === undefined || r.seats === null) r.seats = 4;
        if (!r.type) r.type = 'PS5';
        if (typeof r.screen !== 'string') r.screen = '';
        if (typeof r.note !== 'string') r.note = '';
        if (!r.status) r.status = 'free';
      });"""
assert old in s; s = s.replace(old, new, 1)

old = """      const total = room.price * duration;
      const booking = {
        id: uid('bk'), code: 'DK-' + Math.floor(1000 + Math.random() * 9000),
        phone: s.phone, name: s.name, roomId: info.roomId, date, time, duration, total,"""
new = """      const total = room.price * duration;
      const booking = {
        id: uid('bk'), code: 'DK-' + Math.floor(1000 + Math.random() * 9000),
        phone: s.phone, name: s.name, roomId: info.roomId, roomName: room.name, pricePerHour: room.price,
        date, time, duration, total,"""
assert old in s; s = s.replace(old, new, 1)

anchor = "    async adminBookings() {"
crud = """    /* ---------- إدارة الغرف (من لوحة المحل) ---------- */
    async saveRoom(id, patch) {
      await sleep(240);
      const d = read();
      const room = d.rooms.find(function (r) { return r.id === id; });
      if (!room) throw new Error('الغرفة مش موجودة');
      if (patch.name !== undefined) {
        const n = String(patch.name).trim();
        if (!n) throw new Error('اكتب اسم الغرفة');
        const dup = d.rooms.some(function (r) { return r.id !== id && r.name.trim() === n; });
        if (dup) throw new Error('فيه غرفة تانية بنفس الاسم');
        room.name = n;
      }
      if (patch.type !== undefined) room.type = String(patch.type).trim() || room.type;
      if (patch.screen !== undefined) room.screen = String(patch.screen).trim();
      if (patch.note !== undefined) room.note = String(patch.note).trim();
      if (patch.seats !== undefined) {
        const seats = Number(patch.seats);
        if (!(seats >= 1)) throw new Error('عدد الأفراد لازم يبقى 1 على الأقل');
        if (seats > 30) throw new Error('عدد الأفراد كبير، راجعه');
        room.seats = Math.round(seats);
      }
      if (patch.price !== undefined) {
        const price = Number(patch.price);
        if (!(price > 0)) throw new Error('اكتب سعر الساعة');
        if (price > 5000) throw new Error('السعر كبير أوي، راجعه');
        room.price = Math.round(price);
      }
      write(d);
      return Object.assign({}, room);
    },

    async addRoom(data) {
      await sleep(260);
      const d = read();
      const name = String((data && data.name) || '').trim();
      if (!name) throw new Error('اكتب اسم الغرفة');
      if (d.rooms.some(function (r) { return r.name.trim() === name; })) throw new Error('فيه غرفة بنفس الاسم');
      const price = Number(data && data.price);
      if (!(price > 0)) throw new Error('اكتب سعر الساعة');
      if (price > 5000) throw new Error('السعر كبير أوي، راجعه');
      const seats = Number(data && data.seats);
      if (!(seats >= 1)) throw new Error('اكتب عدد الأفراد');
      if (seats > 30) throw new Error('عدد الأفراد كبير، راجعه');
      const room = {
        id: 'room-' + Math.random().toString(36).slice(2, 7),
        name: name,
        type: String((data && data.type) || 'PS5').trim() || 'PS5',
        seats: Math.round(seats),
        price: Math.round(price),
        status: 'free',
        screen: String((data && data.screen) || '').trim(),
        note: String((data && data.note) || '').trim()
      };
      d.rooms.push(room);
      write(d);
      return Object.assign({}, room);
    },

    /* الحذف بيتوقف لو فيه حجز جاي أو نشط، إلا لو الأدمن أكّد بعد التحذير */
    async removeRoom(id, force) {
      await sleep(220);
      const d = read();
      const room = d.rooms.find(function (r) { return r.id === id; });
      if (!room) throw new Error('الغرفة مش موجودة');
      const t = todayISO();
      const upcoming = d.bookings.filter(function (b) {
        return b.roomId === id && (b.status === 'pending' || b.status === 'confirmed') && b.date >= t;
      });
      if (upcoming.length && !force) {
        const err = new Error('الغرفة فيها ' + upcoming.length + ' حجز لسه جاي أو نشط');
        err.upcoming = upcoming.length;
        err.needsConfirm = true;
        throw err;
      }
      d.rooms = d.rooms.filter(function (r) { return r.id !== id; });
      d.bookings.forEach(function (b) {
        if (b.roomId === id) { b.roomName = b.roomName || room.name; b.roomDeleted = true; }
      });
      write(d);
      return { removed: true, upcoming: upcoming.length };
    },

    async adminBookings() {"""
assert anchor in s; s = s.replace(anchor, crud, 1)
wr(p,s)
print('api.js ok')
