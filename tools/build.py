#!/usr/bin/env python3
"""Сборка сайта Робофрейм.

Запуск из корня репозитория:  python3 tools/build.py

Содержимое страниц лежит в tools/src/*.html, повторяемые материалы
(виды работ, проекты, вакансии) описаны ниже списками. Сборка оборачивает
всё общей шапкой, формой и подвалом и кладёт готовые страницы в корень.
Готовые страницы руками не править.

Правило заглушек: значение, которое начинается с «[», считается ещё не
заполненным. На сайте оно скрыто (hidden data-wait), в коде остаётся.
"""
import os, re, html, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', 'src')
E = html.escape

# ====================== НАСТРОЙКИ ======================
SITE_URL = 'https://ulyanakuznetsova1306-beep.github.io/roboframe-site'  # заменить на домен компании
INDEXABLE = False    # True = открыть сайт поисковикам
# False = вместо форм стоят телефон и почта, ссылки на политику и согласие скрыты.
# Включить, когда подключим приём заявок на хостинге и юрист утвердит тексты.
FORMS_ON = False
YEAR = '2026'

# Контакты отдела продаж. Пусто = на сайте стоит заметная заглушка.
SALES_PHONE = '+7 (916) 332-33-46'
SALES_EMAIL = 'info@roboframe.ru'
# Реквизиты. Пусто = заметная заглушка.
COMPANY = dict(name='РОБОФРЕЙМ', inn='9701333445', kpp='770101001', ogrn='1267700345747',
               address='105082, г. Москва, вн. тер. г. муниципальный округ Басманный, пл. Спартаковская, д. 14, стр. 3, помещ. 3Н')
CARD_FILE = ''       # файл карточки предприятия, например 'docs/kartochka.pdf'. Пусто = ссылка скрыта

# Результат с испытательной площадки для главной. Показывается, пока нет опубликованных проектов.
TEST_RESULT = dict(photo='', caption='[Что на фото: операция, площадь, дата]')

# ====================== ВИДЫ РАБОТ ======================
# Поля: slug (якорь на «Видах работ»), name, short (одна фраза в карточке), old (старые якоря)
WORKS = [
    # rate — производительность; video — путь к видео (пусто = рамка «Видео скоро»); about — что происходит на видео
    dict(slug='shpaklevanie', name='Шпаклевание', rate='до 100 м² в час', video='',
         about='Робот наносит шпаклёвку на стену и выравнивает слой. Оператор задаёт участок обработки и следит за проходом.'),
    dict(slug='shlifovanie', name='Шлифование', rate='до 150 м² в час', video='',
         about='Робот шлифует высохшую шпаклёвку, проходя стену полосами. Оператор задаёт участок и проверяет поверхность.'),
    dict(slug='okraska', name='Окраска', rate='до 200 м² в час', video='',
         about='Робот наносит краску на стену ровными проходами. Оператор задаёт участок и следит за покрытием.'),
]

# ====================== ПРОЕКТЫ ======================
# Поля: slug, published, kind ('Пилот' или 'Подряд'), title, task, conditions, volume, result,
#       media (путь к фото/видео), client (название заказчика, только по согласованию), client_logo
# Раздел появляется в меню и на главной, когда есть хотя бы один проект с published=True.
PROJECTS = [
    dict(slug='shablon', published=False, kind='Пилот', title='[Название объекта]',
         task='[Задача: что нужно было сделать и зачем]',
         conditions='[Условия на объекте: тип помещений, состояние стен, сроки]',
         volume='[Выполненный объём, м²]',
         result='[Фактический результат: качество, время цикла]',
         media='', client='[Заказчик — только по согласованию]', client_logo=''),
]

# ====================== ВАКАНСИИ ======================
# Поля: slug, published, title, short (карточка), shift (как проходит смена), reqs, terms
VACANCIES = [
    dict(slug='operator', published=True, title='Оператор строительного робота',
         short='Работа для специалистов по внутренней отделке. Объекты в Москве и Московской области. Работе с роботом обучаем.',
         shift='Готовите оборудование и материал, задаёте участок обработки и запускаете робота. Во время работы следите за проходом и проверяете поверхность. В конце смены очищаете оборудование и передаёте инженеру замечания.',
         reqs='Опыт внутренней отделки на строительных объектах от трёх лет. Работе с роботом обучаем. Опыт работы с окрасочным оборудованием будет преимуществом.',
         terms='Полная занятость, трудовой договор. Объекты в Москве и Московской области.'),
]
# =========================================================

HAS_PROJECTS = any(p['published'] for p in PROJECTS)

ARR = '<svg class="arr" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2"/></svg>'
CHK = '<svg class="chk" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12.5l5.2 5.2L20 6.5" fill="none" stroke="currentColor" stroke-width="2.6"/></svg>'
CROSS = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.2"/></svg>'

NAV = [('o-kompanii', 'o-kompanii.html', 'О компании'), ('vidy-rabot', 'vidy-rabot.html', 'Виды работ'), ('tehnologiya', 'tehnologiya.html', 'Технология')]
if HAS_PROJECTS:
    NAV.append(('proekty', 'proekty.html', 'Проекты'))
NAV += [('kariera', 'kariera.html', 'Карьера')]


def is_ph(v):
    return isinstance(v, str) and v.strip().startswith('[')


def W(why='content'):
    return ' hidden data-wait="%s"' % why


def items(lst, demo=False):
    """Список: незаполненные пункты скрыты. Возвращает (html, есть_ли_видимые)."""
    lst = lst if isinstance(lst, (list, tuple)) else [lst]
    out, vis = [], False
    for x in lst:
        hide = is_ph(x) and not demo
        vis = vis or not hide
        out.append('<li%s>%s</li>' % (W() if hide else '', E(x)))
    return '<ul>%s</ul>' % ''.join(out), vis


def row(label, value, demo=False):
    """Строка «подпись — значение». Целиком скрыта, если значение не заполнено."""
    if isinstance(value, (list, tuple)):
        body, vis = items(value, demo)
    else:
        body, vis = '<p>%s</p>' % E(value), (not is_ph(value) or demo)
    return '<div class="frow"%s><dt>%s</dt><dd>%s</dd></div>' % ('' if vis else W(), E(label), body)


def tel(v):
    return ''.join(c for c in v if c.isdigit() or c == '+')


def sales_contacts():
    return ('<h3>Контакты</h3><p class="contact"><a href="tel:%s">%s</a></p><p class="contact"><a href="mailto:%s">%s</a></p>'
            % (tel(SALES_PHONE), E(SALES_PHONE), E(SALES_EMAIL), E(SALES_EMAIL)))


def contacts_block():
    c = COMPANY
    return f"""<div class="plate ink">
      <p class="contact"><a href="tel:{tel(SALES_PHONE)}">{E(SALES_PHONE)}</a></p>
      <p class="contact"><a href="mailto:{E(SALES_EMAIL)}">{E(SALES_EMAIL)}</a></p>
      <dl class="reqs">
        <dt>Реквизиты</dt>
        <dd>ООО «{E(c['name'])}». ИНН {E(c['inn'])}. КПП {E(c['kpp'])}. ОГРН {E(c['ogrn'])}.</dd>
        <dd>Юридический адрес — {E(c['address'])}.</dd>
      </dl>
    </div>"""


# ---------- повторяемые блоки ----------
def work_card(w):
    return ('        <a class="rowlink" href="%s.html"><span><b>%s</b><span class="meta">%s</span></span>%s</a>'
            % (w['slug'], E(w['name']), E(w['rate']), ARR))


PLAY = '<svg class="play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor"/></svg>'


def work_tile(w, i):
    if w['video']:
        media = '<img src="%s.jpg" alt="" loading="lazy">%s' % (E(w['video'][:-4]), PLAY)
    else:
        media = '%s<span class="soon">Видео скоро</span>' % PLAY
    return (f'''      <a class="wtile" href="{w['slug']}.html">
        <span class="wmedia">{media}</span>
        <span class="wbody"><span class="wnum">{i+1:02d}</span><b>{E(w['name'])}</b><span class="wrate">{E(w['rate'])}</span><span class="wgo">Смотреть, как работает робот{ARR}</span></span>
      </a>''')


def work_tiles():
    return '    <div class="wtiles">\n%s\n    </div>' % '\n'.join(work_tile(w, i) for i, w in enumerate(WORKS))


def work_page(w):
    if w['video']:
        media = ('<video controls preload="none" playsinline poster="%s.jpg" width="464" height="848" aria-label="%s: робот в работе">'
                 '<source src="%s" type="video/mp4"></video>' % (E(w['video'][:-4]), E(w['name']), E(w['video'])))
    else:
        media = '<div class="vsoon wmedia">%s<span class="soon">Видео скоро</span></div>' % PLAY
    return f'''  <section class="band night hero"><div class="wrap">
    <p class="lab"><a href="vidy-rabot.html">Виды работ</a></p>
    <h1>{E(w['name'])}</h1>
  </div></section>

  <section class="band light"><div class="wrap"><div class="split top">
    <div class="pline">
      <p class="rate">{E(w['rate'])}</p>
      <p class="lead">{E(w['about'])}</p>
      <div class="row"><a class="btn ink" href="#zayavka" data-scroll="zayavka">Обсудить объект</a></div>
    </div>
    <figure class="art reel">
      <div class="frame"><div>{media}</div></div>
    </figure>
  </div></div></section>
'''


def project_card(p):
    return ('      <a class="rowlink" href="proekt-%s.html"><span><b>%s</b><span class="rs">%s</span><span class="meta">%s</span></span>%s</a>'
            % (p['slug'], E(p['title']), E(p['result']), E(p['kind']), ARR))


def project_page(p):
    demo = not p['published']
    note = '<p class="warn" role="note"><b>Шаблон страницы проекта.</b> Страница не опубликована и не видна в меню. В квадратных скобках — поля, которые заполняются для каждого проекта.</p>' if demo else ''
    media = ('<div class="ph">[ФОТО ИЛИ ВИДЕО С ОБЪЕКТА. Видео — с обложкой и ручным запуском]</div>' if demo else
             ('<img src="%s" alt="%s">' % (E(p['media']), E(p['title'])) if p['media'] else ''))
    client = '' if (is_ph(p['client']) and not demo) or not p['client'] else '<p class="lab">Заказчик: %s</p>' % E(p['client'])
    return f'''  <section class="band night hero"><div class="wrap">
    <h1>{E(p['title'])}</h1>
    {client}
  </div></section>

  <section class="band light"><div class="wrap">
    {note}
    <div class="split top">
      <figure class="shot">{media}</figure>
      <dl class="fields">
        {row('Тип', p['kind'], demo)}
        {row('Задача', p['task'], demo)}
        {row('Условия на объекте', p['conditions'], demo)}
        {row('Выполненный объём', p['volume'], demo)}
        {row('Фактический результат', p['result'], demo)}
      </dl>
    </div>
  </div></section>

  <section class="band light"><div class="wrap">
    <div class="plate cta">
      <div><h2>Есть похожий объект?</h2><p>Расскажите, где строите и что нужно сделать.</p></div>
      <a class="btn ink" href="vidy-rabot.html#zayavka">Обсудить объект</a>
    </div>
  </div></section>
'''


def vacancy_card(v):
    return ('      <a class="rowlink" href="vakansiya-%s.html"><span><b>%s</b><span class="rs">%s</span><span class="meta">Посмотреть вакансию</span></span>%s</a>'
            % (v['slug'], E(v['title']), E(v['short']), ARR))


def vacancy_page(v):
    return f'''  <section class="band night hero"><div class="wrap">
    <h1>{E(v['title'])}</h1>
    <div class="row"><a class="btn" href="#zayavka" data-scroll="zayavka">Откликнуться</a></div>
  </div></section>

  <section class="band light"><div class="wrap">
    <dl class="fields wide">
      {row('Как проходит смена', v['shift'])}
      {row('Что нужно на входе', v['reqs'])}
      {row('Условия', v['terms'])}
    </dl>
    <p><a class="more back" href="kariera.html">{ARR}Все вакансии</a></p>
  </div></section>
'''


def home_result():
    if HAS_PROJECTS:
        cards = '\n'.join(project_card(p) for p in PROJECTS if p['published'])
        return f'''  <section class="band stone"><div class="wrap">
    <div class="head"><h2>Проекты</h2><a class="more" href="proekty.html">Все проекты{ARR}</a></div>
    <div class="rows">
{cards}
    </div>
  </div></section>'''
    hide = '' if TEST_RESULT['photo'] else W('test-result')
    img = '<img src="%s" alt="Готовая поверхность">' % E(TEST_RESULT['photo']) if TEST_RESULT['photo'] else '<div class="ph">[ФОТО ГОТОВОЙ ПОВЕРХНОСТИ]</div>'
    return f'''  <!-- Пока нет опубликованных проектов, здесь показывается результат с испытательной площадки -->
  <section class="band stone"{hide}><div class="wrap">
    <h2>Пример готовой поверхности</h2>
    <figure class="shot">{img}<figcaption class="lab">Испытательная площадка Робофрейма, не объект заказчика. {E(TEST_RESULT['caption'])}</figcaption></figure>
  </div></section>'''


# ---------- формы ----------
def form_html(kind, vacancy=''):
    if not FORMS_ON:
        return contact_section(kind)
    agree, anchor = ('по моему обращению', 'obekt') if kind == 'lead' else ('для рассмотрения отклика', 'otklik')
    consent = ('<div class="full check"><input id="f-consent" name="consent" type="checkbox" required aria-describedby="e-consent">'
               '<span><label for="f-consent" class="inl">Даю</label> <a href="soglasie.html#%s">согласие на обработку персональных данных</a> %s.</span>'
               '<small class="ferr" id="e-consent" hidden></small></div>') % (anchor, agree)
    trap = '<label class="hp" aria-hidden="true">Не заполняйте это поле<input name="website" type="text" tabindex="-1" autocomplete="off"></label>'
    contact = ('<label>Телефон<input id="f-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" aria-describedby="e-phone e-contact"><small class="ferr" id="e-phone" hidden></small></label>\n'
               '      <label>Электронная почта<input id="f-email" name="email" type="email" autocomplete="email" aria-describedby="e-email e-contact"><small class="ferr" id="e-email" hidden></small></label>\n'
               '      <p class="full fhint" id="e-contact">Достаточно телефона или электронной почты.</p>')
    if kind == 'lead':
        head = ('<h2>Обсудить объект</h2><p class="lead">Укажите, где находится объект, какие работы нужны и когда будет готов участок. Если знаете примерный объём, добавьте его.</p>')
        fields = f'''<label class="full">Компания<input id="f-company" name="company" type="text" autocomplete="organization" required aria-describedby="e-company"><small class="ferr" id="e-company" hidden></small></label>
      {contact}
      <label class="full">Где находится объект?<input id="f-place" name="place" type="text" autocomplete="off"></label>
      <label class="full">О работах<textarea id="f-message" name="message" rows="4" aria-describedby="h-message"></textarea><small class="fhint" id="h-message">Вид работ, примерная площадь, срок готовности участка</small></label>'''
        button = '<button class="btn" type="submit">Отправить заявку</button>'
        done = 'Заявка получена. Свяжемся по указанному контакту.'
    else:
        head = ('<h2>Откликнуться на вакансию</h2><p class="lead">Оставьте контакты и коротко расскажите о своём опыте. Резюме можно приложить.</p>')
        fields = f'''<input type="hidden" name="vacancy" value="{E(vacancy)}">
      <p class="full vac">Вакансия: <b>{E(vacancy)}</b></p>
      <label class="full">Имя<input id="f-name" name="name" type="text" autocomplete="name" required aria-describedby="e-name"><small class="ferr" id="e-name" hidden></small></label>
      {contact}
      <label class="full">Опыт работы<textarea id="f-message" name="message" rows="4"></textarea></label>
      <div class="full ffile"><label for="f-file">Резюме</label><div class="fpickrow"><input class="vh" id="f-file" name="file" type="file" accept=".pdf,.docx" data-ext="pdf,docx" aria-describedby="h-file e-file"><label for="f-file" class="btn ghost fpick">Выбрать файл</label><span class="fname" id="n-file" aria-live="polite">Файл не выбран</span><button type="button" class="fclear" id="x-file" aria-label="Убрать файл" hidden>'''+CROSS+'''</button></div><small class="fhint" id="h-file">PDF или DOCX, до 10 МБ</small><small class="ferr" id="e-file" hidden></small></div>'''
        button = '<button class="btn" type="submit">Отправить отклик</button>'
        done = 'Отклик получен. Свяжемся по указанному контакту.'
    return f'''
<section class="band dark" id="zayavka"><div class="wrap"><div class="split top">
  <div>{head}</div>
  <div class="plate ink formbox">
    <form id="lead" data-form="{kind}" novalidate>
      {fields}
      {trap}
      {consent}
      <div class="full">{button}</div>
    </form>
    <p id="fnote" role="alert" hidden></p>
    <div id="sent" role="status" tabindex="-1" hidden>{done}</div>
  </div>
</div></div></section>
'''


def contact_section(kind):
    if kind == 'lead':
        head = ('<h2>Обсудить объект</h2><p class="lead">Позвоните или напишите. Расскажите, где находится объект, какие работы нужны и когда будет готов участок.</p>')
    else:
        head = ('<h2>Откликнуться на вакансию</h2><p class="lead">Позвоните или пришлите резюме на почту. Коротко расскажите о своём опыте.</p>')
    return f'''
<section class="band dark" id="zayavka"><div class="wrap"><div class="split top">
  <div>{head}</div>
  <div class="plate ink formbox">
    <p class="lab">Телефон</p>
    <p class="contact"><a href="tel:{tel(SALES_PHONE)}">{E(SALES_PHONE)}</a></p>
    <p class="lab">Электронная почта</p>
    <p class="contact"><a href="mailto:{E(SALES_EMAIL)}">{E(SALES_EMAIL)}</a></p>
  </div>
</div></div></section>
'''


def footer():
    c = COMPANY
    t = lambda v, ph: E(v) if v else '<span class="todo">[%s]</span>' % ph
    legal = '<a href="politika.html">Политика обработки персональных данных</a><a href="soglasie.html">Согласие на обработку персональных данных</a>' if FORMS_ON else ''
    card = '<a href="%s" download>Карточка предприятия</a>' % E(CARD_FILE) if CARD_FILE else '<a href="#" hidden data-wait="card">Карточка предприятия</a>'
    return f'''<footer><div class="wrap">
  <div class="fcol">
    <a class="logo" href="index.html"><img src="brand/ice-blue-gorizontalnyi-dlya-temnogo-fona.svg" alt="Робофрейм" width="283" height="30"></a>
    <p class="ftag">Промышленная робототехника в строительстве</p>
    <div class="fcontacts">{sales_contacts()}</div>
  </div>
  <nav aria-label="Меню в подвале">{''.join('<a href="%s">%s</a>' % (h, n) for _, h, n in NAV)}<a href="o-kompanii.html#kontakty">Контакты</a></nav>
  <div class="req">
    <span>ООО «{t(c['name'], 'НАЗВАНИЕ')}». ИНН {t(c['inn'], 'ИНН')}. ОГРН {t(c['ogrn'], 'ОГРН')}.</span>
    <span class="flinks">{card}{legal}</span>
    <span>© {YEAR}</span>
  </div>
</div></footer>'''


def page_html(p, body):
    robots = '' if (INDEXABLE and not p.get('noindex')) else '<meta name="robots" content="noindex, nofollow">\n'
    url = SITE_URL + '/' + ('' if p['file'] == 'index.html' else p['file'])
    nav = '\n'.join('      <a href="%s"%s>%s</a>' % (href, ' aria-current="page"' if key == p.get('nav') else '', name) for key, href, name in NAV)
    nav += '\n      <a href="o-kompanii.html#kontakty">Контакты</a>'
    form = form_html(p['form'], p.get('vacancy', '')) if p.get('form') else ''
    if p.get('form') == 'lead':
        cta = '<a class="btn" href="#zayavka" data-scroll="zayavka">Обсудить объект</a>'
    else:
        cta = '<a class="btn" href="vidy-rabot.html#zayavka">Обсудить объект</a>'
    return f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(p['title'])}</title>
<meta name="description" content="{E(p['desc'])}">
{robots}<meta property="og:type" content="website">
<meta property="og:site_name" content="Робофрейм">
<meta property="og:title" content="{E(p['title'])}">
<meta property="og:description" content="{E(p['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="ru_RU">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0E1A25">
<link rel="icon" type="image/png" sizes="64x64" href="favicon.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="assets/fonts/exo2-400-800-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css">
</head>
<body>
<a class="skip" href="#main">К содержимому</a>
<header>
  <div class="in">
    <a class="logo" href="index.html"><img class="full" src="brand/ice-blue-gorizontalnyi-dlya-temnogo-fona.svg" alt="Робофрейм — на главную" width="283" height="30"><img class="mini" src="brand/ice-blue-znak-v-konture-dlya-temnogo-fona.svg" alt="Робофрейм — на главную" width="39" height="38"></a>
    <nav id="mainnav" aria-label="Основное меню">
{nav}
    </nav>
    <button class="burger" id="burger" type="button" aria-label="Меню" aria-expanded="false" aria-controls="mainnav"><span></span></button>
    {cta}
  </div>
</header>

<main id="main">
{body}</main>
{form}
{footer()}

<div id="cookie" role="region" aria-label="Файлы cookie" hidden>
  <p>Мы используем cookie и Яндекс Метрику, чтобы понимать, как посетители пользуются сайтом. Подробнее — в <a href="politika.html">политике обработки персональных данных</a>.</p>
  <div class="row"><button class="btn" type="button" data-cookie="yes">Принять</button><button class="btn ghost" type="button" data-cookie="no">Отказаться</button></div>
</div>

<script src="assets/vendor/gsap.min.js"></script>
<script src="assets/vendor/ScrollTrigger.min.js"></script>
<script src="assets/vendor/SplitText.min.js"></script>
<script src="assets/vendor/lenis.min.js"></script>
<script src="assets/motion.js"></script>
<script src="assets/site.js"></script>
</body>
</html>
'''



def bust(page):
    """Метка версии у своих стилей и скриптов (?v=...): браузер сразу берёт новый файл после правки,
    а не старый из своей памяти. Иначе новая страница может встретиться со старыми стилями."""
    def rep(m):
        path = os.path.join(ROOT, 'assets', m.group(2))
        if not os.path.exists(path):
            return m.group(0)
        v = hashlib.md5(open(path, 'rb').read()).hexdigest()[:8]
        return '%sassets/%s?v=%s"' % (m.group(1), m.group(2), v)
    return re.sub(r'((?:src|href)=")assets/([\w./-]+\.(?:css|js))"', rep, page)

EXTRA_CSS = """
/* ---- добавлено при подготовке к запуску ---- */
.fmark{width:min(38%,10rem);height:auto}
h1,h2,h3{overflow-wrap:anywhere}
label small.ferr,.check small.ferr{color:#FFB4A8;font-size:.82rem}
input[aria-invalid="true"]{border-color:#FFB4A8}
.fhint{font-size:.82rem;color:var(--mute);margin:0}
.fhint.bad{color:#FFB4A8}
.check{display:flex;flex-wrap:wrap;gap:.35rem .7rem;align-items:flex-start;font-size:.9rem;color:var(--soft)}
.check input{width:1.25rem;height:1.25rem;flex:none;margin:.15rem 0 0;padding:0;accent-color:var(--signal)}
.check span{flex:1 1 14rem;min-width:0}
.check small.ferr{flex-basis:100%}
label.inl{display:inline;font-size:inherit;color:inherit}
.topic{border:0;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:.5rem;min-width:0}
.topic legend{font-size:.82rem;color:var(--mute);padding:0;margin-bottom:.35rem;width:100%}
.topic label{flex-direction:row;align-items:center;gap:.5rem;font-size:1rem;color:var(--white);border:1px solid var(--steel);padding:.6rem 1rem;min-height:2.75rem;cursor:pointer}
.topic input{width:1.1rem;height:1.1rem;margin:0;padding:0;accent-color:var(--signal)}
.topic label:has(input:checked){border-color:var(--signal)}
.ffile{display:flex;flex-direction:column;gap:.35rem;min-width:0}
.fpickrow{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem .9rem;position:relative}
.vh{position:absolute;width:1px;height:1px;opacity:0;overflow:hidden;padding:0;border:0}
.fpick{flex-direction:row;cursor:pointer;font-size:.95rem;min-height:2.75rem;padding:.5rem 1.1rem}
.vh:focus-visible+.fpick{outline:3px solid var(--signal);outline-offset:3px}
.vh[aria-invalid="true"]+.fpick{border-color:#FFB4A8}
.fname{flex:1 1 8rem;min-width:0;overflow-wrap:anywhere;color:var(--soft);font-size:.95rem}
.fclear{width:2.75rem;height:2.75rem;flex:none;border:1px solid var(--steel);background:none;color:var(--white);font-size:1.4rem;line-height:1;cursor:pointer}
.vac{margin:0;color:var(--soft)}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
#fnote{padding:1rem 1.25rem;background:var(--ink2);border-left:4px solid var(--signal)}
#fnote.bad{border-left-color:#FFB4A8}
#sent{background:var(--ink2);border-left:4px solid var(--signal);padding:1.25rem 1.5rem;font-size:1.1rem}
#sent:focus{outline:none}
/* повторяемые материалы: вид работ, проект, вакансия */
.fields{margin:0;display:flex;flex-direction:column;gap:.75rem}
.fields.wide{max-width:52rem}
.frow{background:var(--white);padding:1.25rem 1.5rem;display:flex;flex-direction:column;gap:.4rem}
.white .frow{background:var(--concrete)}
.frow dt{font-family:var(--mono);font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;color:var(--steel)}
.frow dd{margin:0}
.frow ul{margin:0;padding-left:1.15rem;display:flex;flex-direction:column;gap:.3rem}
a.card.link{text-decoration:none;color:inherit;border-left:4px solid var(--signal);transition:transform .15s}
a.card.link:hover{transform:translateY(-2px)}
a.card.link .more{padding:.2rem 0 0}
.shot{margin:0;display:flex;flex-direction:column;gap:.6rem;min-width:0}
.shot img{width:100%;height:auto;display:block}
ol.short{margin:0;padding:0;list-style:none;counter-reset:s;display:grid;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));gap:1.25rem}
ol.short li{counter-increment:s;border-top:3px solid var(--steel);padding-top:.9rem;color:var(--mute)}
ol.short li:first-child{border-top-color:var(--signal)}
ol.short li b{display:block;color:var(--white);font-size:1.15rem}
.step.dk .n{color:var(--steel)}
.step.dk{border-top-color:var(--rule)}
.step.dk:first-child .n{color:var(--graphite)}
.step.dk:first-child{border-top-color:var(--graphite)}
.todo{background:#FFE9A8;color:var(--graphite);padding:0 .3em}
.warn{background:#FFE9A8;color:var(--graphite);padding:1rem 1.25rem;border-left:4px solid #B7791F}
.contact{font-size:1.15rem;font-weight:600}
/* подвал */
footer .wrap{align-items:flex-start;gap:2rem 3rem}
.fcol{display:flex;flex-direction:column;gap:1.25rem;min-width:0}
.fcontacts h3{font-size:.78rem;font-family:var(--mono);font-weight:500;letter-spacing:.08em;text-transform:uppercase;color:var(--mute);margin-bottom:.4rem}
.fcontacts .contact{color:var(--white)}
footer nav{flex-direction:column;gap:.1rem}
footer nav a{padding:.45rem 0}
footer .req{display:flex;flex-direction:column;gap:.45rem;font-family:var(--mono);font-size:.78rem;letter-spacing:.04em;color:var(--mute);max-width:26rem}
.flinks{display:flex;flex-direction:column;gap:.35rem;font-family:var(--sans);font-size:.9rem;letter-spacing:0;margin-top:.4rem}
#cookie{position:fixed;left:0;right:0;bottom:0;z-index:30;background:var(--ink2);color:var(--white);border-top:1px solid var(--line);padding:1rem max(1.25rem,env(safe-area-inset-right,0px)) calc(1rem + env(safe-area-inset-bottom,0px)) max(1.25rem,env(safe-area-inset-left,0px));display:flex;flex-wrap:wrap;gap:.75rem 1.5rem;align-items:center;justify-content:center;font-size:.92rem}
#cookie p{max-width:44rem}
.prose{gap:1rem}
.prose h2{font-size:1.5rem;margin-top:1.5rem}
.prose p,.prose li{max-width:46rem}
.prose ul{margin:0;padding-left:1.25rem;display:flex;flex-direction:column;gap:.4rem}
.prose mark{background:#FFE9A8;color:var(--graphite);padding:0 .25em}
.prose .warn{max-width:none}
/* ================= ПЕРЕРАБОТКА ВНЕШНЕГО ВИДА =================
   Язык брендбука: срезанные углы у кнопок и плашек, голубая линия, крупная надпись.
   Структура вместо одинаковых карточек: строки-ссылки, шкала этапов, колонки с линией, плашки только для главного. */
:root{--cut:1.5rem;--ease:cubic-bezier(.16,1,.3,1)}
::selection{background:var(--signal);color:var(--graphite)}
html{scrollbar-color:var(--steel) var(--night)}
input,textarea{caret-color:var(--signal)}
a{text-underline-offset:.2em;text-decoration-thickness:1px}
body{font-size:1.0625rem}
h1{font-size:clamp(2.4rem,5.6vw,4.75rem);letter-spacing:-.02em;line-height:1.02}
h2{font-size:clamp(1.85rem,3.4vw,2.75rem);letter-spacing:-.015em;line-height:1.08}
h3{font-size:1.35rem}
.lead{font-size:1.2rem;line-height:1.5;max-width:38rem}
h2+.lead{margin-top:1rem}
.split>*>h2+.lead{margin-top:0}
.wrap{padding-block:clamp(4rem,8vw,7rem);gap:3rem}
.band{--surface:var(--concrete)}.white{--surface:#fff}.stone{--surface:var(--concrete2)}.dark{--surface:var(--graphite)}.night{--surface:var(--night)}
header{--surface:var(--graphite);border-bottom:1px solid var(--line)}
#cookie{--surface:var(--ink2)}
footer{border-top:1px solid var(--line)}
.split.top{align-items:flex-start}
.vhid{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}

/* кнопки со срезанными углами */
.btn{position:relative;isolation:isolate;--k:.7rem;clip-path:polygon(var(--k) 0,100% 0,100% calc(100% - var(--k)),calc(100% - var(--k)) 100%,0 100%,0 var(--k));transition:transform .3s var(--ease),background-color .2s;letter-spacing:.01em}
.btn:hover{transform:translateY(-2px);background-color:#A5E0F5}
.btn:active{transform:none}
.btn:focus-visible{outline:none;box-shadow:inset 0 0 0 3px var(--graphite)}
.btn.ink:hover{background-color:#1B3044}
.btn.ink:focus-visible{box-shadow:inset 0 0 0 3px var(--signal)}
.btn.ghost{background:var(--mute);border:0;color:inherit}
.btn.ghost::before{content:"";position:absolute;inset:1.5px;z-index:-1;background:var(--surface);clip-path:polygon(calc(var(--k) - .5px) 0,100% 0,100% calc(100% - var(--k) + .5px),calc(100% - var(--k) + .5px) 100%,0 100%,0 calc(var(--k) - .5px))}
.btn.ghost:hover,.btn.ghost:focus-visible{background:var(--signal);box-shadow:none}
.btn.ghost:focus-visible::before{inset:3px}
.vh:focus-visible+.fpick{outline:none;background:var(--signal)}
.vh:focus-visible+.fpick::before{inset:3px}
nav a{transition:border-color .2s}

/* первый экран */
.hero{position:relative;overflow:hidden}
.hero .wrap{padding-block:clamp(4rem,9vw,7.5rem);gap:1.75rem}
.hero .lead{font-size:1.25rem;margin-top:0}
.hero:not(.home) .wrap>*{max-width:42rem;position:relative;z-index:1}
.hero:not(.home)::after{content:"";position:absolute;top:50%;right:max(1.25rem,calc(50% - 37.5rem + 1.25rem));width:min(15rem,22vw);aspect-ratio:487/480;transform:translateY(-50%);pointer-events:none;background:url("../brand/ice-blue-znak-v-konture-dlya-temnogo-fona.svg") center/contain no-repeat}
@media (max-width:66rem){.hero:not(.home)::after{display:none}}
.hero.home .split{align-items:center;gap:3rem 4rem}
.split>.htext{flex:1.15 1 26rem;gap:1.75rem}
.art{margin:0;flex:1 1 22rem;display:flex;flex-direction:column;gap:.9rem;min-width:0}
.art .frame{--c:2.25rem;padding:3px}
.art .frame>div{--c:2.15rem;padding:0;display:block}
.pass{display:block;width:100%;height:100%}
.lanes{stroke-dasharray:1;stroke-dashoffset:0}
.pass.play .lanes{animation:lanes 3.6s cubic-bezier(.65,0,.35,1) .35s both}
@keyframes lanes{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
.art figcaption{font-size:.85rem;color:var(--mute)}

/* строки-ссылки вместо карточек */
.rows{display:flex;flex-direction:column;border-bottom:1px solid var(--rule)}
.split>.rows{gap:0}
.rowlink{display:grid;grid-template-columns:1fr auto;align-items:center;gap:1.5rem;padding:1.6rem 0;border-top:1px solid var(--rule);text-decoration:none;color:inherit}
.rowlink b{display:block;font-size:1.6rem;font-weight:800;line-height:1.15;letter-spacing:-.01em;transition:color .2s}
.rowlink .rs{display:block;color:var(--steel);margin-top:.4rem;max-width:36rem}
.rowlink .meta{display:block;font-size:.9rem;color:var(--steel);margin-top:.4rem}
.rowlink:hover b{color:#235F77}
.arr{width:1.5rem;height:1.5rem;flex:none;transition:transform .35s var(--ease)}
.rowlink:hover .arr{transform:translateX(.5rem)}
.more{display:inline-flex;align-items:center;gap:.5rem;font-weight:700;text-decoration:none;border-bottom:1px solid currentColor;padding:.2rem 0}
.more .arr{width:1.1rem;height:1.1rem}
.more:hover .arr{transform:translateX(.3rem)}
.more.back .arr{transform:scaleX(-1)}
.more.back:hover .arr{transform:scaleX(-1) translateX(.3rem)}

/* шкала этапов */
.tl{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(13rem,1fr));gap:2.5rem 2rem;counter-reset:t;overflow:hidden}
.tl li{counter-increment:t;position:relative;padding-top:3.75rem}
.tl li::before{content:counter(t,decimal-leading-zero);position:absolute;top:0;left:0;width:2.5rem;height:2.5rem;display:grid;place-items:center;background:var(--signal);color:var(--graphite);font:500 .85rem var(--mono);clip-path:polygon(.45rem 0,100% 0,100% calc(100% - .45rem),calc(100% - .45rem) 100%,0 100%,0 .45rem)}
.tl li::after{content:"";position:absolute;top:1.25rem;left:3.1rem;right:-1.4rem;height:1px;background:var(--line)}
.tl li:last-child::after{display:none}
.tl h3{margin-bottom:.5rem}
.tl p{color:var(--mute);max-width:24rem}
.tl.lt li::after{background:var(--rule)}
.tl.lt p{color:var(--steel);max-width:34rem}
.tl.v{grid-template-columns:1fr;gap:0;max-width:46rem}
.tl.v li{padding:0 0 2.5rem 4.25rem}
.tl.v li::after{top:2.9rem;bottom:.4rem;left:1.25rem;right:auto;width:1px;height:auto}
.tl.v li:last-child{padding-bottom:0}
@media (max-width:44rem){
  .tl{grid-template-columns:1fr;gap:0}
  .tl li,.tl.v li{padding:0 0 2rem 3.75rem}
  .tl li::after{top:2.9rem;bottom:.4rem;left:1.25rem;right:auto;width:1px;height:auto}
  .tl li:last-child{padding-bottom:0}
}

/* колонки с линией сверху */
.cols3{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:2.5rem 3rem}
.split>.cols3{display:grid;flex:1.2 1 22rem}
.cols3.two{grid-template-columns:repeat(auto-fit,minmax(13rem,1fr))}
.cols3>div{border-top:2px solid var(--graphite);padding-top:1.1rem;display:flex;flex-direction:column;gap:.5rem}
.cols3 p{color:var(--steel)}
.dark .cols3>div{border-top-color:var(--signal)}
.dark .cols3 p{color:var(--mute)}

/* плашки со срезанными углами: только для главного */
.plate{--surface:#fff;background:#fff;color:var(--graphite);padding:clamp(1.75rem,4vw,3rem);clip-path:polygon(var(--cut) 0,calc(100% - var(--cut)) 0,100% var(--cut),100% calc(100% - var(--cut)),calc(100% - var(--cut)) 100%,var(--cut) 100%,0 calc(100% - var(--cut)),0 var(--cut))}
.plate.cta{--surface:var(--signal);background:var(--signal);display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:2rem 3rem;padding:clamp(2rem,5vw,3.75rem)}
.plate.cta>div{flex:1 1 24rem;display:flex;flex-direction:column;gap:.75rem;max-width:40rem}
.plate.cta p{font-size:1.1rem}
.split>.plate.result{--surface:var(--signal);background:var(--signal);gap:1.25rem;flex:1 1 20rem}
.split>.plate.ink,.plate.ink{--surface:var(--ink2);background:var(--ink2);color:#fff;display:flex;flex-direction:column;gap:1rem}
.plate.ink .contact a{color:#fff}
.checks{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:.7rem;font-size:1.15rem;font-weight:600}
.checks li{display:flex;gap:.7rem;align-items:flex-start}
.chk{width:1.4rem;height:1.4rem;flex:none;margin-top:.15rem}

/* образец отчёта как документ */
.doc{background:#fff;--cut:1.25rem;clip-path:polygon(var(--cut) 0,calc(100% - var(--cut)) 0,100% var(--cut),100% calc(100% - var(--cut)),calc(100% - var(--cut)) 100%,var(--cut) 100%,0 calc(100% - var(--cut)),0 var(--cut))}
.dochead{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:.4rem 2rem;padding:1.1rem 1.75rem;background:var(--graphite);color:#fff}
.dochead span{color:var(--mute);font-size:.9rem}
.doc .tbl{background:none}
.doc td,.doc th{padding-inline:1.75rem .5rem}
.duty th[scope=row]{font:700 1rem var(--sans);letter-spacing:0;text-transform:none;color:var(--graphite);white-space:nowrap}
.duty td{color:var(--steel)}

/* поля материала: строки с линиями, без коробок */
.fields{gap:0;border-bottom:1px solid var(--rule)}
.fields .frow,.white .fields .frow{background:none;padding:1.25rem 0;border-top:1px solid var(--rule);display:grid;grid-template-columns:minmax(9rem,13rem) 1fr;gap:.5rem 2rem}
.frow dt{font:700 1rem var(--sans);letter-spacing:0;text-transform:none;color:var(--graphite)}
.frow dd{color:var(--steel)}
@media (max-width:36rem){.fields .frow,.white .fields .frow{grid-template-columns:1fr}}

/* форма */
.formbox{padding:clamp(1.5rem,4vw,2.5rem)}
.formbox input,.formbox textarea{background:var(--graphite)}
#fnote,#sent{border:1px solid var(--signal);border-left-width:1px}
#fnote.bad{border-color:#FFB4A8}
.warn{border:1px solid #B7791F;border-left-width:1px}
.fclear{display:grid;place-items:center}
.fclear[hidden]{display:none}

/* появление при прокрутке: скрываем только то, что ниже экрана и только когда скрипт готов показать */
.rv-wait{opacity:0;transform:translateY(22px)}
.rv-wait.rv-in{opacity:1;transform:none;transition:opacity .8s var(--ease),transform .8s var(--ease)}
@media (prefers-reduced-motion:reduce){.btn,.arr,.rowlink b{transition:none}.pass.play .lanes{animation:none}.rv-wait{opacity:1;transform:none}}

/* ================= ДЕТАЛИ И ХАРАКТЕР =================
   Язык строительного чертежа: развёртка стены, оси, размерные линии, план этажа. */
/* первый экран: сетка подсвечивается под курсором, по низу идёт линейка */
.hero{background-image:linear-gradient(90deg,#3A566A 1px,transparent 1px),linear-gradient(90deg,#2A4152 1px,transparent 1px),linear-gradient(#13232F 1px,transparent 1px),linear-gradient(90deg,#13232F 1px,transparent 1px);background-size:3rem .9rem,.6rem .4rem,3rem 3rem,3rem 3rem;background-repeat:repeat-x,repeat-x,repeat,repeat;background-position:left bottom,left bottom,0 0,0 0}
.hero::before{content:"";position:absolute;inset:0;pointer-events:none;background-image:linear-gradient(#2F5269 1px,transparent 1px),linear-gradient(90deg,#2F5269 1px,transparent 1px);background-size:3rem 3rem;-webkit-mask-image:radial-gradient(17rem circle at var(--mx,-99rem) var(--my,-99rem),#000,transparent);mask-image:radial-gradient(17rem circle at var(--mx,-99rem) var(--my,-99rem),#000,transparent)}
.hero .wrap{position:relative;z-index:1}
.hero.home h1{font-size:clamp(2.4rem,5vw,4.1rem)}
.split>.htext{flex:1 1 25rem}
.art{flex:1.15 1 24rem}
.art .frame{aspect-ratio:4/3}
.art .frame>div{background:#07101A}
.pfront{stroke-dasharray:.0018 .9982;stroke-dashoffset:0;opacity:0}
.pass.play .lanes{animation:none}
.readout{display:flex;align-items:center;gap:1rem;font:500 .85rem var(--mono);color:var(--mute);font-variant-numeric:tabular-nums}
.readout b{font-weight:500;color:#fff}
.readout .bar{flex:1;height:2px;background:var(--line);position:relative}
.readout .bar i{position:absolute;inset:0;background:var(--signal);transform-origin:left;transform:scaleX(var(--p,1))}
.readout .pc{min-width:3.2rem;text-align:right}

/* что покупает заказчик */
.claim .wrap{gap:1.5rem}
.claim h2{font-size:1.35rem;letter-spacing:0;color:var(--mute);font-weight:600}
.strike{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:.1em;font-weight:800;font-size:clamp(2.1rem,6.4vw,5rem);line-height:1.08;letter-spacing:-.02em}
.strike li{width:fit-content;max-width:100%;overflow-wrap:anywhere}
.strike s{text-decoration:none;color:#6F8A9C;position:relative;display:inline-block}
.strike s::after{content:"";position:absolute;left:-.12em;right:-.12em;top:54%;height:.07em;background:var(--signal);transform-origin:left;transition:transform .9s var(--ease)}
.strike li.rv-wait{opacity:1;transform:none}
.strike li.rv-wait s::after{transform:scaleX(0)}
.strike li.rv-wait.rv-in s::after{transform:none}
.strike li:nth-child(2) s::after{transition-delay:.18s}.strike li:nth-child(3) s::after{transition-delay:.36s}
.strike .yes{color:var(--signal);margin-top:.18em}
.strike li.yes.rv-wait{opacity:0;transform:translateY(.25em)}
.strike li.yes.rv-wait.rv-in{opacity:1;transform:none;transition:opacity .8s var(--ease) .6s,transform .8s var(--ease) .6s}
.claim .lead{margin-top:1rem}

/* строка вида работ: стрелка в плашке */
.rowlink>.arr{width:3.25rem;height:3.25rem;padding:.95rem;background:var(--graphite);color:#fff;clip-path:polygon(.6rem 0,100% 0,100% calc(100% - .6rem),calc(100% - .6rem) 100%,0 100%,0 .6rem);transition:background-color .25s,color .25s}
.rowlink:hover>.arr{transform:none;background:var(--signal);color:var(--graphite)}
.rowlink b{font-size:clamp(1.6rem,2.6vw,2.1rem)}

/* шкала этапов: линия прочерчивается */
.tl li.rv-wait:not(.rv-in)::after{transform:scaleX(0)}
.tl li.rv-wait.rv-in::after{transform:none;transition:transform 1.1s var(--ease) .25s}
.tl li::after{transform-origin:left top}
.tl.v li.rv-wait:not(.rv-in)::after{transform:scaleY(0)}
@media (max-width:44rem){.tl li.rv-wait:not(.rv-in)::after{transform:scaleY(0)}}
.dark .tl li::after{background:var(--steel)}

/* рисунки к шагам технологии */
.tl.v{max-width:54rem}
.tl.v li{display:grid;grid-template-columns:minmax(0,1fr) 6.5rem;column-gap:2.5rem;align-content:start}
.tl.v li>*{grid-column:1}
.tl.v li>.ico{grid-column:2;grid-row:1/span 2;width:6.5rem;height:6.5rem}
.tl.v li>.ph{grid-column:1/-1;margin-top:1rem}
.ico path,.ico circle{fill:none;stroke:var(--graphite);stroke-width:1.5}
.ico .f{fill:var(--signal);stroke:none}
.ico .d{fill:var(--graphite)}
@media (max-width:44rem){.tl.v li{grid-template-columns:minmax(0,1fr) 4rem;column-gap:1rem}.tl.v li>.ico{width:4rem;height:4rem}}

/* отчёт: план этажа рядом с таблицей */
.head>div{flex:1 1 26rem;max-width:44rem}
.docbody{display:grid;grid-template-columns:minmax(0,1fr)}
.plan{display:block;width:100%;height:auto;padding:1.5rem 1.75rem;box-sizing:border-box;border-bottom:1px solid var(--concrete2)}
.plan .rn{font:700 12.5px var(--sans);fill:var(--graphite)}
.plan .ra{font:500 11.5px var(--mono);fill:#2E4A5C}
.plan .rm{transition:opacity .2s}
.doc:has(.hot) .plan g[data-room]:not(.hot) .rm{opacity:.45}
.doc tr[data-room]{transition:background-color .2s}
.doc tr.hot{background:#E3F4FB}
.doc .tbl table{min-width:31rem}
.st.w::before{background:repeating-linear-gradient(45deg,var(--signal) 0 2px,#DDF1FA 2px 4px)}
.st.p::before{background:#fff}
@media (min-width:64rem){
  .docbody{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);align-items:center}
  .plan{border-bottom:0;border-right:1px solid var(--concrete2)}
  .doc .tbl table{min-width:0;font-size:.9rem}
  .doc td,.doc th{padding-inline:1rem .25rem}
  .doc th{font-size:.68rem}
}
@media (max-width:36rem){.plan{padding:1rem}.plan text,.plan .rl{display:none}}

/* голубая плашка: сетка внутри */
.plate.cta{background-image:linear-gradient(rgba(14,26,37,.09) 1px,transparent 1px),linear-gradient(90deg,rgba(14,26,37,.09) 1px,transparent 1px);background-size:3rem 3rem;background-position:-1px -1px}
@media (prefers-reduced-motion:reduce){.strike s::after,.tl li::after{transition:none!important;transform:none!important}.strike li.yes.rv-wait{opacity:1;transform:none}}

/* ---- тексты от 3 декабря 2026 ---- */
.ftag{color:var(--mute);font-size:.92rem;max-width:22rem;margin:0}
.doc .docnote{margin:0;padding:1rem 1.75rem 1.4rem;color:var(--steel);font-size:.95rem;border-top:1px solid var(--concrete2)}
.doc .tbl table{min-width:28rem}
.reqs{margin:.5rem 0 0;padding-top:1rem;border-top:1px solid var(--line);display:flex;flex-direction:column;gap:.35rem;font-size:.92rem;color:var(--mute)}
.reqs dt{font:500 .78rem var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--mute);margin-bottom:.2rem}
.reqs dd{margin:0}
.hero .aud{color:var(--mute);margin:0}
.pline{display:flex;flex-direction:column;gap:1rem;max-width:46rem}
.pline p{color:var(--steel)}
.dark .pline p{color:var(--mute)}
.plate.result p{font-size:1.05rem}
#otchet .doc,#vedomost .doc{max-width:52rem}
.split>h2{flex:1 1 20rem}
.split>.pline,.split>.fields{flex:1.4 1 28rem}
html.gl3d .hero.home .stage-gl::after{background:linear-gradient(90deg,rgba(10,20,29,.94) 0,rgba(10,20,29,.86) 38%,rgba(10,20,29,0) 62%)}
html.gl3d .hero.home .htext .lead{max-width:31rem}
@media (max-width:36rem){#otchet .doc .tbl table{min-width:0;font-size:.85rem}#otchet .doc td,#otchet .doc th{padding-inline:.75rem .25rem}#otchet .doc th{font-size:.62rem;letter-spacing:.04em}.doc .docnote{padding-inline:1rem}.dochead{padding-inline:1rem}}

/* ---- ТЗ от 6 декабря 2026 ---- */
:target,[id]{scroll-margin-top:6rem}
h1,h2,h3{overflow-wrap:normal;-webkit-hyphens:manual;hyphens:manual}
h1[style]{hyphens:manual!important}
.split>h2{flex:1 1 22rem}
.split>.pline{flex:1 1 28rem}
@media (max-width:30rem){h1{font-size:clamp(1.9rem,8.4vw,2.4rem)}}
.hero:not(.home) h1{font-size:clamp(2.2rem,4.6vw,3.75rem)}
.contact a{overflow-wrap:anywhere}
@media (max-width:30rem){.hero h1,.hero:not(.home) h1{font-size:clamp(1.75rem,8vw,2.3rem)}}
html.mo .hero h1,html.mo .hero .htext>*{visibility:visible}
.art.reel{flex:0 1 20rem;max-width:22rem;margin-inline:auto}
.art.reel .frame{aspect-ratio:auto}
.art.reel .frame>div{background:#07101A}
.art.reel video{display:block;width:100%;height:auto;aspect-ratio:464/848;object-fit:cover;background:#07101A}
.hero.home .split{justify-content:space-between}
.hero.home .htext{max-width:40rem}
.split>.pline:has(+.art.reel){flex:1 1 24rem}
.works>div{scroll-margin-top:7rem}
.works h3{font-size:clamp(1.5rem,2.4vw,1.9rem)}
.works p{color:var(--steel)}
@media (max-width:44rem){.art.reel{max-width:18rem}}
.rate{font-family:var(--sans);font-weight:800;font-size:clamp(1.6rem,3vw,2.4rem);line-height:1.1;margin:0 0 1rem;color:var(--graphite)}
.vsoon{display:flex;align-items:center;justify-content:center;aspect-ratio:464/848!important;background:var(--ink2);color:var(--mute);font-family:var(--mono);font-size:.9rem;letter-spacing:.08em;text-transform:uppercase}
.hero .lab a{color:var(--mute);text-decoration:none}.hero .lab a:hover{color:var(--signal)}
.prep{list-style:none;margin:0;padding:0}.prep li{position:relative;padding:0 0 1rem 1.6rem;font-size:1.05rem;line-height:1.55;color:var(--steel)}.prep li:before{content:"";position:absolute;left:0;top:.62em;width:.7rem;height:2px;background:var(--signal)}
.wtiles{display:grid;grid-template-columns:repeat(3,1fr);gap:1.5rem}
@media (max-width:56rem){.wtiles{grid-template-columns:1fr}}
.wtile{display:flex;flex-direction:column;text-decoration:none;color:inherit;background:var(--surface);clip-path:polygon(1rem 0,100% 0,100% calc(100% - 1rem),calc(100% - 1rem) 100%,0 100%,0 1rem);transition:transform .25s}
.wtile:hover{transform:translateY(-4px)}
.wmedia{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.9rem;aspect-ratio:4/3;background:var(--ink2);background-image:linear-gradient(var(--line) 1px,transparent 1px),linear-gradient(90deg,var(--line) 1px,transparent 1px);background-size:2rem 2rem;overflow:hidden}
.wmedia img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.wmedia .play{position:relative;width:3.5rem;height:3.5rem;padding:.9rem;background:var(--signal);color:var(--graphite);clip-path:polygon(.6rem 0,100% 0,100% calc(100% - .6rem),calc(100% - .6rem) 100%,0 100%,0 .6rem);transition:transform .25s}
.wtile:hover .play{transform:scale(1.08)}
.wmedia .soon{position:relative;font-family:var(--mono);font-size:.75rem;letter-spacing:.1em;text-transform:uppercase;color:var(--mute)}
.wbody{display:flex;flex-direction:column;gap:.35rem;padding:1.4rem 1.5rem 1.6rem}
.wnum{font-family:var(--mono);font-size:.8rem;color:var(--steel)}
.wbody b{font-size:1.6rem;font-weight:800;line-height:1.15;letter-spacing:-.01em}
.wrate{font-size:1.05rem;font-weight:600;color:#235F77}
.wgo{display:flex;align-items:center;gap:.5rem;margin-top:.8rem;font-size:.95rem;font-weight:600}
.wgo .arr,.wgo svg{width:1rem;height:1rem}
.secthead{margin-bottom:2rem}.secthead p{color:var(--steel);max-width:40rem;margin-top:.6rem}
"""


def src(name):
    t = open(os.path.join(SRC, name), encoding='utf-8').read()
    t = t.replace('{{ARR}}', ARR).replace('{{CHK}}', CHK)
    t = re.sub(r'(<h1) style="max-width:\d+rem;hyphens:auto"', r'\1 style="hyphens:auto"', t)
    return re.sub(r'(<h1) style="max-width:\d+rem"', r'\1', t)


def main():
    css = src('_base.css')
    css = css.replace('.view{animation:in .35s ease-out}\n', '').replace('@keyframes in{from{transform:translateY(10px)}to{transform:none}}\n', '')
    css = css.replace('@media (max-width:56rem){', '@media (max-width:66rem){')   # меню длиннее: бургер включается раньше
    css = ('body{margin:0}img{max-width:100%}[hidden]{display:none!important}\n'
           '.skip{position:absolute;left:-9999px}.skip:focus{left:1rem;top:1rem;z-index:99;background:#fff;color:#0E1A25;padding:.6rem 1rem}\n' + css + EXTRA_CSS)
    os.makedirs(os.path.join(ROOT, 'assets'), exist_ok=True)
    open(os.path.join(ROOT, 'assets', 'site.css'), 'w', encoding='utf-8').write(css)

    pages = [
        (dict(file='index.html', nav='index',
              title='Робофрейм — работы на стройке с помощью промышленных роботов',
              desc='Шпаклевание, шлифование и окраска стен и потолков с помощью промышленных роботов. Обсудите объект с Робофреймом.'),
         src('index.html').replace('{{WORK_CARDS}}', work_tiles()).replace('{{RESULT_OR_PROJECTS}}', home_result())),
        (dict(file='vidy-rabot.html', nav='vidy-rabot', form='lead',
              title='Роботизированная отделка стен и потолков — Робофрейм',
              desc='Виды работ, подходящие участки и запрос по вашему объекту.'),
         src('vidy-rabot.html').replace('{{WORKS}}', work_tiles())),
    ] + [
        (dict(file='%s.html' % w['slug'], nav='vidy-rabot', form='lead',
              title='%s стен и потолков роботом — Робофрейм' % w['name'],
              desc='%s с помощью промышленного робота: %s.' % (w['name'], w['rate'])), work_page(w))
        for w in WORKS
    ] + [
        (dict(file='tehnologiya.html', nav='tehnologiya',
              title='Робот в работе — технология Робофрейма',
              desc='Как промышленный робот и оператор выполняют работы на стройке. Возможность начать с пробного участка.'),
         src('tehnologiya.html')),
        (dict(file='o-kompanii.html', nav='o-kompanii',
              title='О компании и контакты — Робофрейм',
              desc='Российская технологическая компания в строительстве. Команда, контакты и реквизиты.'),
         src('o-kompanii.html').replace('{{CONTACTS}}', contacts_block())),
        (dict(file='politika.html', title='Политика обработки персональных данных — Робофрейм',
              desc='Сведения об обработке персональных данных на сайте Робофрейма и контакты для обращений.'), src('politika.html')),
        (dict(file='soglasie.html', title='Согласие на обработку персональных данных — Робофрейм',
              desc='Условия обработки данных из обращения по объекту и из отклика на вакансию.'), src('soglasie.html')),
        (dict(file='404.html', noindex=True, title='Страница не найдена — Робофрейм',
              desc='Такой страницы нет. Перейдите на главную сайта Робофрейм.'), src('404.html')),
    ]

    # карьера: список + страница каждой вакансии
    open_v = [v for v in VACANCIES if v['published']]
    lst = '\n'.join(vacancy_card(v) for v in open_v) if open_v else '      <p class="lead">Сейчас открытых вакансий нет.</p>'
    pages.append((dict(file='kariera.html', nav='kariera', title='Карьера — Робофрейм',
                       desc='Вакансии для специалистов по внутренней отделке и работе с промышленными роботами.'),
                  f'''  <section class="band night hero"><div class="wrap">
    <h1>Карьера</h1>
  </div></section>

  <section class="band light"><div class="wrap">
    <!-- ВАКАНСИЯ: строка в списке, у каждой своя страница -->
    <div class="rows">
{lst}
    </div>
  </div></section>
'''))
    for v in open_v:
        pages.append((dict(file='vakansiya-%s.html' % v['slug'], nav='kariera', form='vacancy', vacancy=v['title'],
                           title='%s — Робофрейм' % v['title'],
                           desc='Задачи, требования и условия работы оператора строительного робота.'), vacancy_page(v)))

    # проекты: список и страницы; неопубликованные собираются как шаблон без ссылок на них
    if HAS_PROJECTS:
        cards = '\n'.join(project_card(p) for p in PROJECTS if p['published'])
        pages.append((dict(file='proekty.html', nav='proekty', title='Проекты — Робофрейм',
                           desc='Выполненные пилоты и подряды Робофрейма: задача, условия, объём и фактический результат.'),
                      f'''  <section class="band night hero"><div class="wrap">
    <h1>Проекты</h1>
    <p class="lead">Пилоты и подряды: задача, условия на объекте и фактический результат.</p>
  </div></section>

  <section class="band light"><div class="wrap">
    <div class="rows">
{cards}
    </div>
  </div></section>
'''))
    for p in PROJECTS:
        pages.append((dict(file='proekt-%s.html' % p['slug'], nav='proekty', noindex=not p['published'],
                           title='%s — проект Робофрейм' % p['title'], desc='%s: %s' % (p['kind'], p['task'])), project_page(p)))

    for meta, body in pages:
        open(os.path.join(ROOT, meta['file']), 'w', encoding='utf-8').write(bust(page_html(meta, body)))

    # старый адрес «Застройщикам» ведёт на «Виды работ»
    open(os.path.join(ROOT, 'zastroyshchikam.html'), 'w', encoding='utf-8').write(
        '<!doctype html>\n<html lang="ru"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=vidy-rabot.html">'
        '<link rel="canonical" href="vidy-rabot.html"><title>Виды работ — Робофрейм</title></head><body><p><a href="vidy-rabot.html">Виды работ</a></p></body></html>\n')
    robots = ('User-agent: *\nAllow: /\n' if INDEXABLE else
              '# Сайт закрыт от поисковиков до запуска.\n# Чтобы открыть: в tools/build.py поставить INDEXABLE = True и пересобрать.\nUser-agent: *\nDisallow: /\n')
    open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8').write(robots)
    print('built', [m['file'] for m, _ in pages], 'projects_in_menu=%s indexable=%s' % (HAS_PROJECTS, INDEXABLE))


if __name__ == '__main__':
    main()
