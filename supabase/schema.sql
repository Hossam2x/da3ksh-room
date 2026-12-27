-- لاونج بلايستشن · جداول النسخة الحقيقية على Supabase (الخطة المجانية)
-- نفّذ الملف ده في SQL Editor بعد ما تعمل المشروع.

create table rooms (
  id          text primary key,
  name        text not null,
  type        text not null default 'PS5',
  seats       int  not null default 2,
  price       int  not null,                 -- سعر الساعة بالجنيه
  status      text not null default 'free' check (status in ('free','busy')),
  screen      text,
  note        text
);

create table users (
  phone       text primary key,              -- 01xxxxxxxxx
  name        text,
  joined_at   timestamptz not null default now()
);

create table bookings (
  id          uuid primary key default gen_random_uuid(),
  code        text not null,
  phone       text not null references users(phone),
  name        text,
  room_id     text not null references rooms(id),
  date        date not null,
  time        int  not null,                 -- 12..23 ثم 0..2
  duration    int  not null default 1,
  total       int  not null,
  note        text,
  status      text not null default 'pending' check (status in ('pending','confirmed','rejected')),
  created_at  timestamptz not null default now()
);
create index bookings_room_date on bookings (room_id, date);

create table offers (
  id          uuid primary key default gen_random_uuid(),
  tag         text,
  title       text not null,
  body        text,
  created_at  timestamptz not null default now()
);

-- حالة «قرأ العرض» لكل مستخدم (بدل الإشعارات)
create table offer_views (
  phone       text references users(phone),
  last_seen   timestamptz not null default now(),
  primary key (phone)
);

-- عشان كل واحد يشوف بياناته بس، فعّل RLS:
alter table bookings enable row level security;
alter table users    enable row level security;

-- مثال: اللاعب يشوف حجوزاته هو بس (بيتحدد من رقمه في الـ JWT بعد تفعيل Auth)
-- create policy "own bookings" on bookings for select using (phone = auth.jwt() ->> 'phone');
