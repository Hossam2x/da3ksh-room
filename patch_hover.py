p = 'assets/css/motion.css'
s = open(p, encoding='utf-8').read()
old = """@media (hover:hover){
  .btn:hover{transform:translateY(-1px)}
  .btn-primary:hover::after{transform:translateX(130%);transition:transform .65s var(--ease)}
}"""
new = """@media (hover:hover){
  .btn-primary:hover::after{transform:translateX(130%);transition:transform .65s var(--ease)}
}
/* الرفعة بتحصل مع الماوس، وعلى الموتايل بتبان لحظة اللمس */
.btn:hover{transform:translateY(-1px)}"""
assert old in s
s = s.replace(old, new)

old2 = """@media (hover:hover){
  .room-card:hover{transform:translateY(-3px);box-shadow:0 20px 38px -24px rgba(255,45,155,.85)}
  .price-card:hover{transform:translateY(-2px)}
}"""
new2 = """.room-card:hover{transform:translateY(-3px);box-shadow:0 20px 38px -24px rgba(255,45,155,.85);border-color:rgba(255,45,155,.45)}
.price-card:hover{transform:translateY(-2px)}"""
assert old2 in s
s = s.replace(old2, new2)
open(p, 'w', encoding='utf-8').write(s)
print('css ok')
