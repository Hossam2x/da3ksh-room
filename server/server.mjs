#!/usr/bin/env node
/* ==========================================================
   لاونج بلايستشن · سيرفر صغير (Node فقط، بدون أي مكتبات خارجية)
   ----------------------------------------------------------
   وظيفته:
   1) يقدّم ملفات الموقع الثابتة.
   2) يبعت كود الدخول على واتساب عن طريق WhatsApp Cloud API
      لو الإعدادات موجودة في server/.env
   3) لو الإعدادات مش موجودة، بيرجع للوضع التجريبي (الكود 1234).

   التشغيل:  node server/server.mjs
   ========================================================== */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');

/* ---------- تحميل server/.env بدون أي مكتبة ---------- */
function loadEnv(file) {
  try {
    const txt = fs.readFileSync(file, 'utf8');
    for (const raw of txt.split('\n')) {
      const line = raw.trim();
      if (!line || line.startsWith('#')) continue;
      const i = line.indexOf('=');
      if (i < 0) continue;
      const k = line.slice(0, i).trim();
      const v = line.slice(i + 1).trim().replace(/^["']|["']$/g, '');
      if (process.env[k] === undefined) process.env[k] = v;
    }
  } catch (e) { /* مفيش ملف .env، عادي */ }
}
loadEnv(path.join(__dirname, '.env'));

const CFG = {
  port: Number(process.env.PORT || 8080),
  host: process.env.HOST || '0.0.0.0',
  phoneNumberId: process.env.WHATSAPP_PHONE_NUMBER_ID || '',
  token: process.env.WHATSAPP_TOKEN || '',
  template: process.env.WHATSAPP_TEMPLATE_NAME || 'lounge_code',
  lang: process.env.WHATSAPP_TEMPLATE_LANG || 'ar',
  apiBase: process.env.WHATSAPP_API_BASE || 'https://graph.facebook.com',
  apiVersion: process.env.WHATSAPP_API_VERSION || 'v21.0',
  demoCode: process.env.DEMO_CODE || '1234'
};
const WHATSAPP_ON = Boolean(CFG.phoneNumberId && CFG.token);

/* ---------- حالة الكودات (في الذاكرة، بتتمسح مع إعادة التشغيل) ---------- */
const CODE_TTL_MS = 5 * 60 * 1000;      // الكود صالح 5 دقايق
const RESEND_MS = 30 * 1000;            // مش أكتر من كود كل 30 ثانية لنفس الرقم
const MAX_TRIES = 5;
const codes = new Map();                // phone -> { code, exp, tries, sentAt }

const EG_MOBILE = /^01[0125]\d{8}$/;
const norm = (p) => String(p || '').replace(/\s|-/g, '');
const toIntl = (p) => '20' + norm(p).replace(/^0/, '');

/* ---------- إرسال الرسالة على واتساب ---------- */
async function sendWhatsAppCode(phone, code) {
  const url = `${CFG.apiBase}/${CFG.apiVersion}/${CFG.phoneNumberId}/messages`;
  const payload = {
    messaging_product: 'whatsapp',
    recipient_type: 'individual',
    to: toIntl(phone),
    type: 'template',
    template: {
      name: CFG.template,
      language: { code: CFG.lang },
      // قالب Authentication: الكود بيتبعت كـ parameter في الـ body.
      // لو القالب فيه زرار "نسخ الكود"، ضيف هنا كمان:
      // { type:'button', sub_type:'url', index:'0', parameters:[{type:'text', text:code}] }
      components: [{ type: 'body', parameters: [{ type: 'text', text: code }] }]
    }
  };
  const res = await fetch(url, {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + CFG.token, 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) {
    const reason = (json && json.error && json.error.message) || ('HTTP ' + res.status);
    throw new Error(reason);
  }
  return json;
}

/* ---------- أدوات ---------- */
function json(res, status, body) {
  const s = JSON.stringify(body);
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  res.end(s);
}
function readBody(req) {
  return new Promise((resolve, reject) => {
    let size = 0; const chunks = [];
    req.on('data', (c) => { size += c.length; if (size > 10_000) { reject(new Error('too big')); req.destroy(); } else chunks.push(c); });
    req.on('end', () => { try { resolve(JSON.parse(Buffer.concat(chunks).toString('utf8') || '{}')); } catch (e) { resolve({}); } });
    req.on('error', reject);
  });
}
const MIME = { '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml',
  '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.ico': 'image/x-icon', '.md': 'text/markdown; charset=utf-8', '.sql': 'text/plain; charset=utf-8' };

/* ---------- المسارات ---------- */
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost');
  const p = url.pathname;

  try {
    /* إعدادات الواجهة: هل واتساب مفعّل ولا لأ؟ */
    if (p === '/api/config' && req.method === 'GET') {
      return json(res, 200, {
        whatsapp: WHATSAPP_ON,
        demoCode: WHATSAPP_ON ? null : CFG.demoCode,
        template: WHATSAPP_ON ? CFG.template : null
      });
    }

    /* إرسال الكود */
    if (p === '/api/otp/send' && req.method === 'POST') {
      const body = await readBody(req);
      const phone = norm(body.phone);
      if (!EG_MOBILE.test(phone)) return json(res, 400, { error: 'اكتب رقم موبايل مصري صح (مثال: 01012345678)' });

      const prev = codes.get(phone);
      if (prev && Date.now() - prev.sentAt < RESEND_MS) {
        return json(res, 429, { error: 'استنى شوية قبل ما تطلب كود تاني' });
      }

      const code = WHATSAPP_ON ? String(crypto.randomInt(1000, 10000)) : CFG.demoCode;
      codes.set(phone, { code, exp: Date.now() + CODE_TTL_MS, tries: 0, sentAt: Date.now() });

      if (!WHATSAPP_ON) {
        console.log('[otp] وضع تجريبي، الكود لـ', phone, '=', code);
        return json(res, 200, { sent: true, channel: 'demo', demoCode: CFG.demoCode });
      }
      try {
        const out = await sendWhatsAppCode(phone, code);
        console.log('[otp] اتبعت واتساب لـ', toIntl(phone), 'id:', (out && out.messages && out.messages[0] && out.messages[0].id) || '-');
        return json(res, 200, { sent: true, channel: 'whatsapp', expiresIn: CODE_TTL_MS / 1000 });
      } catch (err) {
        codes.delete(phone);
        console.error('[otp] فشل إرسال واتساب:', err.message);
        return json(res, 502, { error: 'مقدرناش نبعت كود واتساب دلوقتي. جرّب تاني أو كلم المحل.' });
      }
    }

    /* تأكيد الكود */
    if (p === '/api/otp/verify' && req.method === 'POST') {
      const body = await readBody(req);
      const phone = norm(body.phone);
      const code = String(body.code || '').trim();
      const rec = codes.get(phone);
      if (!rec) return json(res, 400, { error: 'اطلب كود جديد الأول' });
      if (Date.now() > rec.exp) { codes.delete(phone); return json(res, 400, { error: 'الكود خلص، اطلب كود جديد' }); }
      if (rec.tries >= MAX_TRIES) { codes.delete(phone); return json(res, 400, { error: 'جرّبت كتير، اطلب كود جديد' }); }
      rec.tries++;
      if (code !== rec.code) return json(res, 400, { error: 'الكود مش صح، جرّب تاني' });
      codes.delete(phone);
      return json(res, 200, { ok: true });
    }

    /* ملفات الموقع */
    if (req.method === 'GET' || req.method === 'HEAD') {
      let file = path.normalize(path.join(ROOT, decodeURIComponent(p)));
      if (!file.startsWith(ROOT)) return json(res, 403, { error: 'forbidden' });
      if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
      if (!fs.existsSync(file)) { res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' }); return res.end('404'); }
      const ext = path.extname(file).toLowerCase();
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
      return fs.createReadStream(file).pipe(res);
    }

    json(res, 404, { error: 'not found' });
  } catch (err) {
    console.error('server error:', err.message);
    json(res, 500, { error: 'حصلت مشكلة في السيرفر' });
  }
});

server.listen(CFG.port, CFG.host, () => {
  console.log('لاونج بلايستشن شغال على http://localhost:' + CFG.port);
  console.log(WHATSAPP_ON
    ? 'كود الدخول: واتساب (قالب: ' + CFG.template + ' · لغة: ' + CFG.lang + ')'
    : 'كود الدخول: وضع تجريبي (الكود ' + CFG.demoCode + ') · ضيف إعدادات واتساب في server/.env عشان يتبعت على واتساب');
});
