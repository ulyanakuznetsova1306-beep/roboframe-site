# -*- coding: utf-8 -*-
"""Смелый вариант оформления. Запускать после tools/build.py: python3 tools/build_v2.py
Берёт готовые страницы из корня, кладёт копию в папку v2/ и меняет только внешний вид.
Тексты, формы и настройки остаются общими с основным вариантом."""
import os, re, shutil, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'v2')

HERO = '''  <section class="band night hero home bold">
    <script>document.documentElement.classList.add('js')</script>
    <div class="lay base"><div class="wrap">%(c)s</div></div>
    <div class="lay paint" aria-hidden="true" inert><div class="wrap">%(c)s</div></div>
    <i class="edge" aria-hidden="true"></i>
  </section>
'''
HERO_C = '''
      <h1>Отделку выполняют роботы. За результат отвечаем мы</h1>
      <div class="hrow">
        <p class="lead">Выполняем отделочные работы на вашем объекте своей техникой и командой. Вы принимаете объём работ по акту. Работаем в Москве и Московской области.</p>
        <div class="row"><a class="btn" href="vidy-rabot.html#zayavka">Обсудить объект</a><a class="btn ghost" href="vidy-rabot.html">Виды работ</a></div>
      </div>
      <div class="readout" aria-hidden="true"><span>Проход <b class="pn">12</b> из <b class="pt">12</b></span><span class="bar"><i></i></span><span class="pc"><b class="pp">100</b>%</span></div>
    '''

CSS = r'''
/* ================= СМЕЛЫЙ ВАРИАНТ (папка v2) ================= */
h1,h2{text-transform:uppercase;letter-spacing:-.015em}
h1{font-size:clamp(2.3rem,6.4vw,5.25rem);line-height:.98}
h2{font-size:clamp(1.9rem,4.6vw,3.75rem);line-height:1}
.prose h2,.claim h2{text-transform:none;letter-spacing:0}
.prose h2{font-size:1.5rem;line-height:1.15}
.hero:not(.home) .wrap>*{max-width:52rem}
.btn{min-height:3.5rem;padding:.9rem 1.9rem;font-size:1.05rem}
header .btn{min-height:3rem;padding:.8rem 1.6rem;font-size:1rem}

/* первый экран: весь экран закрашивается полосами, как стена */
.hero.bold{--n:12;background-image:linear-gradient(#13232F 1px,transparent 1px),linear-gradient(90deg,#13232F 1px,transparent 1px);background-size:3rem 3rem;background-repeat:repeat;background-position:0 0}
.hero.bold .lay .wrap{min-height:calc(100svh - 4.6rem);padding-block:clamp(3rem,7vw,5.5rem) 2rem;gap:2.5rem;justify-content:space-between}
.hero.bold h1{font-size:clamp(2.3rem,7.4vw,6rem);line-height:.96;max-width:none}
.hero.bold .hrow{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:1.75rem 3rem;margin-top:auto}
.hero.bold .lead{flex:1 1 22rem;max-width:36rem;font-size:1.3rem}
.hero.bold .readout{font-size:.95rem}
.hero.bold .paint{position:absolute;inset:0;z-index:2;pointer-events:none;--surface:var(--signal);background-color:var(--signal);background-image:linear-gradient(90deg,transparent calc(100% - 2px),rgba(14,26,37,.2) 0);background-size:calc(100% / var(--n)) 100%;color:var(--graphite)}
.js .hero.bold .paint{clip-path:inset(0 100% 0 0)}
.hero.bold .paint .lead{color:#17303F}
.hero.bold .paint .btn{background:var(--graphite);color:#fff}
.hero.bold .paint .btn.ghost{color:var(--graphite)}
.hero.bold .paint .readout{color:#17303F}
.hero.bold .paint .readout b{color:var(--graphite)}
.hero.bold .paint .readout .bar{background:rgba(14,26,37,.25)}
.hero.bold .paint .readout .bar i{background:var(--graphite)}
.hero.bold .edge{position:absolute;z-index:3;height:6px;margin-top:-3px;background:#fff;opacity:0;pointer-events:none}
@media (max-width:44rem){.hero.bold{--n:6}.hero.bold .paint{background-image:linear-gradient(90deg,transparent calc(100% - 1px),rgba(14,26,37,.13) 0)}.hero.bold .lead{font-size:1.15rem}}

/* что вы покупаете */
.strike{font-size:clamp(2.3rem,7.6vw,6rem);text-transform:uppercase;line-height:1.02}
.strike .yes{background:var(--signal);color:var(--graphite);padding:.14em .32em .1em;margin:.3em 0 0 -.06em;--k:.3em;clip-path:polygon(var(--k) 0,100% 0,100% calc(100% - var(--k)),calc(100% - var(--k)) 100%,0 100%,0 var(--k))}
.claim .wrap{padding-block:clamp(5rem,11vw,9rem)}

/* вид работ: крупная строка */
.rowlink b{font-size:clamp(2rem,4.4vw,3.5rem);text-transform:uppercase;line-height:1}
.rowlink>.arr{width:4.5rem;height:4.5rem;padding:1.3rem}
.rowlink{padding:2.25rem 0}

/* этапы: крупные строки во всю ширину */
.tl:not(.v){display:block;overflow:visible;border-bottom:1px solid var(--steel)}
.tl:not(.v) li{display:grid;grid-template-columns:minmax(5rem,11rem) minmax(0,1fr) minmax(0,1.15fr);gap:.5rem 2.5rem;align-items:center;padding:1.6rem 1.5rem;margin-inline:-1.5rem;border-top:1px solid var(--steel);transition:background-color .3s,color .3s}
.tl:not(.v) li::before{position:static;width:auto;height:auto;display:block;background:none;clip-path:none;color:var(--signal);font:800 clamp(3.2rem,7vw,5.75rem)/.9 var(--sans);letter-spacing:-.03em;transition:color .3s}
.tl:not(.v) li::after{display:none}
.tl:not(.v) h3{margin:0;font-size:clamp(1.5rem,3vw,2.4rem);text-transform:uppercase;line-height:1}
.tl:not(.v) p{max-width:none;font-size:1.15rem;transition:color .3s}
.tl:not(.v) li:hover{background:var(--signal);color:var(--graphite)}
.tl:not(.v) li:hover::before,.tl:not(.v) li:hover p{color:var(--graphite)}
@media (max-width:52rem){
  .tl:not(.v) li{grid-template-columns:4.25rem minmax(0,1fr);padding:1.4rem 1.25rem;margin-inline:-1.25rem;align-items:start}
  .tl:not(.v) li::before{grid-row:1/span 2;font-size:3rem}
  .tl:not(.v) p{grid-column:2;font-size:1.05rem}
}

/* призыв: голубая полоса во весь экран */
.band:has(>.wrap>.plate.cta){--surface:var(--signal);background-color:var(--signal);background-image:linear-gradient(rgba(14,26,37,.1) 1px,transparent 1px),linear-gradient(90deg,rgba(14,26,37,.1) 1px,transparent 1px);background-size:3rem 3rem}
.plate.cta{clip-path:none;background:none;padding:0;gap:2.5rem}
.plate.cta>div{flex:1 1 100%;max-width:none;gap:1.25rem}
.plate.cta h2{font-size:clamp(2.3rem,7vw,5.5rem);line-height:.96}
.plate.cta p{font-size:1.25rem;max-width:40rem}
.plate.cta .btn{min-height:4.25rem;padding:1.1rem 2.5rem;font-size:1.25rem}

/* подвал: знак и название во всю ширину */
.biglogo{max-width:75rem;margin:0 auto;padding:clamp(2.5rem,6vw,4.5rem) max(1.25rem,env(safe-area-inset-right,0px)) 0 max(1.25rem,env(safe-area-inset-left,0px))}
.biglogo img{display:block;width:100%;height:auto}
footer .fcol>.logo{display:none}
@media (prefers-reduced-motion:reduce){.js .hero.bold .paint{clip-path:none}.tl:not(.v) li,.tl:not(.v) li::before,.tl:not(.v) p{transition:none}}
'''

JS = r'''
/* смелый вариант: первый экран закрашивается полосами один раз при загрузке */
(function () {
  'use strict';
  var h = document.querySelector('.hero.bold'); if (!h) return;
  var paint = h.querySelector('.paint'), edge = h.querySelector('.edge');
  var N = parseInt(getComputedStyle(h).getPropertyValue('--n'), 10) || 12;
  var all = function (s) { return [].slice.call(h.querySelectorAll(s)); };
  var pn = all('.pn'), pp = all('.pp'), bars = all('.bar i');
  all('.pt').forEach(function (e) { e.textContent = N; });
  var put = function (list, v) { list.forEach(function (e) { if (e.textContent !== v) e.textContent = v; }); };
  var set = function (p) {
    if (p >= 1) { paint.style.clipPath = 'none'; edge.style.opacity = 0; }
    else {
      var x = p * N, k = Math.floor(x), f = x - k, a = k / N * 100, b = (k + 1) / N * 100, up = k % 2 === 0, y = (up ? 1 - f : f) * 100;
      paint.style.clipPath = up
        ? 'polygon(0 0,' + a + '% 0,' + a + '% ' + y + '%,' + b + '% ' + y + '%,' + b + '% 100%,0 100%)'
        : 'polygon(0 0,' + b + '% 0,' + b + '% ' + y + '%,' + a + '% ' + y + '%,' + a + '% 100%,0 100%)';
      edge.style.cssText = 'opacity:1;left:' + a + '%;width:' + (b - a) + '%;top:' + y + '%';
    }
    put(pn, String(Math.min(N, Math.floor(p * N) + 1))); put(pp, String(Math.round(p * 100)));
    bars.forEach(function (e) { e.style.setProperty('--p', p.toFixed(3)); });
  };
  if (window.matchMedia('(prefers-reduced-motion:reduce)').matches) { set(1); return; }
  var T = N * 300, t0 = null;
  set(0);
  var tick = function (ts) {
    if (t0 === null) t0 = ts + 450;
    var p = Math.max(0, Math.min(1, (ts - t0) / T));
    set(p);
    if (p < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
})();
'''


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'assets'))
    shutil.copytree(os.path.join(ROOT, 'brand'), os.path.join(OUT, 'brand'))
    for f in ('favicon.png', 'apple-touch-icon.png', 'og.png'):
        shutil.copy(os.path.join(ROOT, f), OUT)
    css = open(os.path.join(ROOT, 'assets', 'site.css'), encoding='utf-8').read()
    open(os.path.join(OUT, 'assets', 'site.css'), 'w', encoding='utf-8').write(css + CSS)
    js = open(os.path.join(ROOT, 'assets', 'site.js'), encoding='utf-8').read()
    open(os.path.join(OUT, 'assets', 'site.js'), 'w', encoding='utf-8').write(js + JS)
    big = '<div class="biglogo"><img src="brand/ice-blue-gorizontalnyi-dlya-temnogo-fona.svg" alt="" width="1200" height="127"></div>'
    n = 0
    for path in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
        name = os.path.basename(path)
        if name.startswith('brandbook') or name == 'logos.html':
            continue
        t = open(path, encoding='utf-8').read()
        if 'assets/site.css' not in t:          # заглушки-переадресации копируем как есть
            open(os.path.join(OUT, name), 'w', encoding='utf-8').write(t); continue
        if name == 'index.html':
            a = t.index('  <section class="band night hero home">'); b = t.index('</section>', a) + len('</section>\n')
            t = t[:a] + HERO % {'c': HERO_C} + t[b:]
        t = re.sub(r'(<footer[^>]*>)', r'\1' + big, t, count=1)
        if 'name="robots"' not in t:
            t = t.replace('<link rel="stylesheet" href="assets/site.css">', '<meta name="robots" content="noindex">\n<link rel="stylesheet" href="assets/site.css">')
        open(os.path.join(OUT, name), 'w', encoding='utf-8').write(t); n += 1
    print('v2 built:', n, 'pages')


if __name__ == '__main__':
    main()
