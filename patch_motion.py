import sys

files = ['index.html', 'login.html', 'app.html', 'admin.html', 'payments.html']
for f in files:
    s = open(f, encoding='utf-8').read()
    if 'motion.css' not in s:
        s = s.replace('<link rel="stylesheet" href="assets/css/style.css">',
                      '<link rel="stylesheet" href="assets/css/style.css">\n<link rel="stylesheet" href="assets/css/motion.css">')
    if 'motion.js' not in s:
        s = s.replace('<script src="assets/js/ui.js"></script>',
                      '<script src="assets/js/ui.js"></script>\n<script src="assets/js/motion.js"></script>')
    open(f, 'w', encoding='utf-8').write(s)
print('includes ok')

p = 'index.html'
s = open(p, encoding='utf-8').read()


def rep(a, b):
    global s
    if a not in s:
        print('!! missing:', a[:70])
        sys.exit(1)
    s = s.replace(a, b, 1)


rep('  <section class="hero">\n    <div>',
    '  <section class="hero">\n    <div class="hero-glow" aria-hidden="true"></div>\n    <div class="hero-in">')
rep('    <aside class="live-panel">', '    <aside class="live-panel hero-in">')
rep('  <section class="strip">', '  <section class="strip" data-reveal>')
rep('<section class="block" id="features">', '<section class="block" id="features" data-reveal>')
rep('<section class="block" id="prices">', '<section class="block" id="prices" data-reveal>')
rep('<section class="block" id="offers">', '<section class="block" id="offers" data-reveal>')
rep('<section class="block" id="contact">', '<section class="block" id="contact" data-reveal>')
rep('<div class="contact-box">\n        <div class="contact-line">',
    '<div class="contact-box" data-reveal>\n        <div class="contact-line">')
rep("""    return '<div class="price-card">' +""", """    return '<div class="price-card" data-reveal>' +""")
rep("""    return '<div class="offer-card"><span class="tag">'""", """    return '<div class="offer-card" data-reveal><span class="tag">'""")
open(p, 'w', encoding='utf-8').write(s)
print('index ok')
