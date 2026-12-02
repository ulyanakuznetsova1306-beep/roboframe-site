#!/usr/bin/env python3
"""Сборка сайта Робофрейм.

Запуск из корня репозитория:  python3 tools/build.py

Берёт содержимое страниц из tools/src/*.html, оборачивает общей шапкой,
формой заявки и подвалом и кладёт готовые страницы в корень репозитория.
Готовые страницы руками не править: менять tools/src и запускать сборку.
"""
import os, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', 'src')

# ---------- настройки сборки ----------
SITE_URL = 'https://ulyanakuznetsova1306-beep.github.io/roboframe-site'  # заменить на свой домен при запуске
INDEXABLE = False   # True = открыть сайт поисковикам (после заполнения реквизитов и текстов)
YEAR = '2026'
# --------------------------------------

PAGES = [
    dict(file='index.html', src='index.html', nav='index',
         title='Робофрейм — роботизированная отделка для застройщиков',
         desc='Роботизированный строительный подрядчик. Окраска стен роботами в Москве и области: вы принимаете объём работ по акту, технику и операторов привозим мы.'),
    dict(file='zastroyshchikam.html', src='zastroyshchikam.html', nav='zastroyshchikam',
         title='Застройщикам и генподрядчикам — Робофрейм',
         desc='Отделка в формате субподряда: что входит в работу, что нужно от площадки, как проходит приёмка и какой отчёт вы получаете вместе с актом.'),
    dict(file='tehnologiya.html', src='tehnologiya.html', nav='tehnologiya',
         title='Технология — Робофрейм',
         desc='Как работает роботизированная окраска стен: робот на мобильной платформе, цифровая модель этажа, оператор и инженер на каждом объекте.'),
    dict(file='kariera.html', src='kariera.html', nav='kariera', form='vacancy',
         title='Оператор строительного робота — работа в Робофрейм',
         desc='Работа оператором строительного робота в Москве и области. Опыт в строительстве не нужен, обучаем сами.'),
    dict(file='politika.html', src='politika.html', nav='', form=None,
         title='Политика конфиденциальности — Робофрейм',
         desc='Как Робофрейм обрабатывает персональные данные, оставленные на сайте.'),
    dict(file='404.html', src='404.html', nav='', form=None, noindex=True,
         title='Страница не найдена — Робофрейм',
         desc='Такой страницы нет. Перейдите на главную сайта Робофрейм.'),
]

NAV = [('index', 'index.html', 'Главная'), ('zastroyshchikam', 'zastroyshchikam.html', 'Застройщикам'),
       ('tehnologiya', 'tehnologiya.html', 'Технология'), ('kariera', 'kariera.html', 'Карьера')]

FORM_TEXT = {
    'lead': ('Расскажите про объект', 'Где строите и что нужно сделать. Оценим, подходит ли объём под нашу технику, и вернёмся с расчётом.', 'Объект и объём работ', 'Рассчитать объект'),
    'vacancy': ('Откликнуться на вакансию', 'Оставьте контакты, расскажем про условия и пригласим на объект посмотреть на работу вживую.', 'Коротко о себе', 'Откликнуться'),
}

EXTRA_CSS = """
/* ---- добавлено при подготовке к запуску ---- */
.fmark{width:min(38%,10rem);height:auto}
h1,h2,h3{overflow-wrap:anywhere;hyphens:auto}
.day.notime{grid-template-columns:1fr}
label small.ferr,.check small.ferr{color:#FFB4A8;font-size:.82rem}
input[aria-invalid="true"]{border-color:#FFB4A8}
.check{display:flex;flex-wrap:wrap;gap:.35rem .7rem;align-items:flex-start;font-size:.9rem;color:var(--soft)}
.check input{width:1.25rem;height:1.25rem;flex:none;margin:.15rem 0 0;padding:0;accent-color:var(--signal)}
.check span{flex:1 1 14rem;min-width:0}
.check small.ferr{flex-basis:100%}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
#fnote{padding:1rem 1.25rem;background:var(--ink2);border-left:4px solid var(--signal)}
#fnote.bad{border-left-color:#FFB4A8}
#sent{background:var(--ink2);border-left:4px solid var(--signal);padding:1.25rem 1.5rem;font-size:1.1rem}
#sent:focus{outline:none}
footer .wrap{align-items:flex-start;gap:1.5rem 2.5rem}
footer .req{display:flex;flex-direction:column;gap:.35rem;font-family:var(--mono);font-size:.78rem;letter-spacing:.04em;color:var(--mute)}
#cookie{position:fixed;left:0;right:0;bottom:0;z-index:30;background:var(--ink2);color:var(--white);border-top:1px solid var(--line);padding:1rem max(1.25rem,env(safe-area-inset-right,0px)) calc(1rem + env(safe-area-inset-bottom,0px)) max(1.25rem,env(safe-area-inset-left,0px));display:flex;flex-wrap:wrap;gap:.75rem 1.5rem;align-items:center;justify-content:center;font-size:.92rem}
#cookie p{max-width:44rem}
.prose{gap:1rem}
.prose h2{font-size:1.5rem;margin-top:1.5rem}
.prose p,.prose li{max-width:46rem}
.prose ul{margin:0;padding-left:1.25rem;display:flex;flex-direction:column;gap:.4rem}
.prose mark{background:#FFE9A8;color:var(--graphite);padding:0 .25em}
.prose .warn{background:#FFE9A8;color:var(--graphite);padding:1rem 1.25rem;border-left:4px solid #B7791F;max-width:none}
"""


def page_html(p):
    body = open(os.path.join(SRC, p['src']), encoding='utf-8').read()
    kind = p.get('form', 'lead')
    robots = '' if (INDEXABLE and not p.get('noindex')) else '<meta name="robots" content="noindex, nofollow">\n'
    url = SITE_URL + '/' + ('' if p['file'] == 'index.html' else p['file'])
    nav = '\n'.join('      <a href="%s"%s>%s</a>' % (href, ' aria-current="page"' if key == p['nav'] else '', name)
                    for key, href, name in NAV)
    cta = FORM_TEXT[kind][3] if kind else ''
    head_btn = ('    <button class="btn" type="button" data-scroll="zayavka">%s</button>\n' % cta) if kind else \
               '    <a class="btn" href="index.html#zayavka">Рассчитать объект</a>\n'
    form = ''
    if kind:
        t = FORM_TEXT[kind]
        form = f'''
<section class="band dark" id="zayavka"><div class="wrap"><div class="split">
  <div><h2>{t[0]}</h2><p class="lead">{t[1]}</p><p class="lab" style="margin-top:.5rem" hidden data-wait="contacts">[Имя менеджера] · [телефон] · [почта]</p></div>
  <div>
    <form id="lead" novalidate>
      <input type="hidden" name="topic" value="{kind}">
      <label>Имя<input id="f-name" name="name" type="text" autocomplete="name" required aria-describedby="e-name"><small class="ferr" id="e-name" hidden></small></label>
      <label>Компания<input id="f-company" name="company" type="text" autocomplete="organization"></label>
      <label>Телефон<input id="f-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" required aria-describedby="e-phone"><small class="ferr" id="e-phone" hidden></small></label>
      <label>Почта<input id="f-email" name="email" type="email" autocomplete="email" aria-describedby="e-email"><small class="ferr" id="e-email" hidden></small></label>
      <label class="full">{t[2]}<textarea id="f-message" name="message" rows="4"></textarea></label>
      <label class="hp" aria-hidden="true">Не заполняйте это поле<input name="website" type="text" tabindex="-1" autocomplete="off"></label>
      <div class="full check"><input id="f-consent" name="consent" type="checkbox" required aria-describedby="e-consent"><span><label for="f-consent" style="display:inline;font-size:inherit;color:inherit">Я даю</label> <a href="politika.html#soglasie">согласие на обработку персональных данных</a> и принимаю <a href="politika.html">политику конфиденциальности</a>.</span><small class="ferr" id="e-consent" hidden></small></div>
      <div class="full"><button class="btn" type="submit">Отправить</button></div>
    </form>
    <p id="fnote" role="alert" hidden></p>
    <div id="sent" role="status" tabindex="-1" hidden><b>Заявка отправлена.</b> Мы свяжемся с вами по указанному телефону.</div>
  </div>
</div></div></section>
'''
    return f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(p['title'])}</title>
<meta name="description" content="{html.escape(p['desc'])}">
{robots}<meta property="og:type" content="website">
<meta property="og:site_name" content="Робофрейм">
<meta property="og:title" content="{html.escape(p['title'])}">
<meta property="og:description" content="{html.escape(p['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="ru_RU">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0E1A25">
<link rel="icon" type="image/png" sizes="64x64" href="favicon.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Exo+2:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="assets/site.css">
</head>
<body>
<a class="skip" href="#main">К содержимому</a>
<header>
  <div class="in">
    <a class="logo" href="index.html"><img class="full" src="brand/ice-blue-gorizontalnyi-dlya-temnogo-fona.svg" alt="Робофрейм" width="283" height="30"><img class="mini" src="brand/ice-blue-znak-v-konture-dlya-temnogo-fona.svg" alt="Робофрейм" width="39" height="38"></a>
    <nav id="mainnav" aria-label="Основное меню">
{nav}
    </nav>
    <button class="burger" id="burger" type="button" aria-label="Меню" aria-expanded="false" aria-controls="mainnav"><span></span></button>
{head_btn}  </div>
</header>

<main id="main">
{body}</main>
{form}
<footer><div class="wrap">
  <a class="logo" href="index.html"><img src="brand/ice-blue-s-podpisyu-dlya-temnogo-fona.svg" alt="Робофрейм, роботизированный строительный подрядчик" width="283" height="37"></a>
  <nav aria-label="Меню в подвале"><a href="zastroyshchikam.html">Застройщикам</a><a href="tehnologiya.html">Технология</a><a href="kariera.html">Карьера</a><a href="politika.html">Политика конфиденциальности</a></nav>
  <div class="req"><span>ООО «[НАЗВАНИЕ]» · ИНН [ИНН] · ОГРН [ОГРН]</span><span>[ЮРИДИЧЕСКИЙ АДРЕС] · [ПОЧТА]</span><span>© {YEAR}</span></div>
</div></footer>

<div id="cookie" role="region" aria-label="Файлы cookie" hidden>
  <p>Мы используем cookie и Яндекс Метрику, чтобы понимать, как посетители пользуются сайтом. Подробнее — в <a href="politika.html">политике конфиденциальности</a>.</p>
  <div class="row"><button class="btn" type="button" data-cookie="yes">Принять</button><button class="btn ghost" type="button" data-cookie="no">Отказаться</button></div>
</div>

<script src="assets/site.js"></script>
</body>
</html>
'''


def main():
    css = open(os.path.join(SRC, '_base.css'), encoding='utf-8').read()
    css = css.replace('.view{animation:in .35s ease-out}\n', '').replace('@keyframes in{from{transform:translateY(10px)}to{transform:none}}\n', '')
    css = 'body{margin:0}img{max-width:100%}[hidden]{display:none!important}\n' \
          '.skip{position:absolute;left:-9999px}.skip:focus{left:1rem;top:1rem;z-index:99;background:#fff;color:#0E1A25;padding:.6rem 1rem}\n' + css + EXTRA_CSS
    os.makedirs(os.path.join(ROOT, 'assets'), exist_ok=True)
    open(os.path.join(ROOT, 'assets', 'site.css'), 'w', encoding='utf-8').write(css)
    for p in PAGES:
        open(os.path.join(ROOT, p['file']), 'w', encoding='utf-8').write(page_html(p))
    robots = ('User-agent: *\nAllow: /\n' if INDEXABLE else
              '# Сайт закрыт от поисковиков до запуска.\n# Чтобы открыть: в tools/build.py поставить INDEXABLE = True и пересобрать.\nUser-agent: *\nDisallow: /\n')
    open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8').write(robots)
    print('built', [p['file'] for p in PAGES], 'indexable=%s' % INDEXABLE)


if __name__ == '__main__':
    main()
