# -*- coding: utf-8 -*-
import io
def rd(p): return io.open(p,encoding='utf-8').read()
def wr(p,s): io.open(p,'w',encoding='utf-8').write(s)

# data-page attributes so desktop rules can be scoped
for p,page in [('payments.html','payments'),('login.html','login'),('admin.html','admin')]:
    s=rd(p)
    if 'data-page=' in s.split('\n')[11] or '<body data-page' in s: continue
    s=s.replace('<body>','<body data-page="%s">'%page,1)
    wr(p,s)

p='assets/css/style.css'; s=rd(p)
s += """
/* ---------- Desktop / web ---------- */
.admin-sec{scroll-margin-top:calc(var(--demo-h,0px) + 86px)}
@media(min-width:900px){
  body[data-page="payments"] .wrap-sm,body.app-body .wrap-sm{max-width:960px;padding-left:24px;padding-right:24px}
  body.app-body #roomList{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}
  body.app-body #bookingList,body.app-body #offerList{display:grid;grid-template-columns:1fr 1fr;gap:14px;align-items:start}
  body[data-page="payments"] #payList{display:grid;grid-template-columns:1fr 1fr;gap:14px;align-items:start}
  body.app-body .tabs{max-width:560px;margin-left:auto;margin-right:auto}
  .admin-bk .acts{flex-wrap:wrap}
  .admin-bk .acts .btn{flex:0 0 auto;min-width:150px}
  #adminBookings{display:grid;grid-template-columns:1fr 1fr;gap:14px;align-items:start}
  #roomEdits,#payEdits{display:grid;grid-template-columns:1fr 1fr;gap:14px;align-items:start}
  #roomEdits .pay-new,#payEdits .pay-new{grid-column:1/-1}
  #depEdits{max-width:760px}
  .sheet.open .panel{position:absolute;inset:0;margin:auto;height:fit-content;width:min(520px,92vw);
    max-height:86dvh;border-radius:20px;transform:none;animation:none}
}
@media(min-width:1200px){
  body.app-body #roomList{grid-template-columns:repeat(3,1fr)}
}
"""
wr(p,s)

for p in ['index.html','login.html','app.html','admin.html','payments.html']:
    s=rd(p); s=s.replace('.css?v=8','.css?v=9').replace('.js?v=8','.js?v=9'); wr(p,s)
print('web css ok')
