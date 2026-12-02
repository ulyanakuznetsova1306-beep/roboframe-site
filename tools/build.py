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
import os, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', 'src')
E = html.escape

# ====================== НАСТРОЙКИ ======================
SITE_URL = 'https://ulyanakuznetsova1306-beep.github.io/roboframe-site'  # заменить на домен компании
INDEXABLE = False    # True = открыть сайт поисковикам
YEAR = '2026'

# Контакты отдела продаж. Пусто = на сайте стоит заметная заглушка.
SALES_PHONE = ''     # например '+7 495 000-00-00'
SALES_EMAIL = ''     # например 'sales@roboframe.ru'
# Реквизиты. Пусто = заметная заглушка.
COMPANY = dict(name='', inn='', ogrn='', address='')
CARD_FILE = ''       # файл карточки предприятия, например 'docs/kartochka.pdf'. Пусто = ссылка скрыта

# Результат с испытательной площадки для главной. Показывается, пока нет опубликованных проектов.
TEST_RESULT = dict(photo='', caption='[Что на фото: операция, площадь, дата]')

# ====================== ВИДЫ РАБОТ ======================
# Поля: slug, name, short, surfaces, scope (список), manual, result
WORKS = [
    dict(slug='okraska-sten', name='Окраска стен',
         short='Роботизированная окраска стен внутри помещений.',
         surfaces='[Какие поверхности: стены, перегородки, колонны; основания; высота]',
         scope=['Подготовка маршрутов робота по вашим планировкам',
                'Доставка, монтаж и вывоз техники',
                'Окраска стен',
                '[Число слоёв и тип краски]',
                'Работа оператора на объекте и инженерная поддержка'],
         manual='[Углы, откосы и места, куда робот не достаёт: кто и как доделывает]',
         result='Окрашенные стены, сданные по акту, и отчёт по каждому помещению.'),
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
# Поля: slug, published, title, short, tasks, reqs, place, schedule, terms (списки или строки)
VACANCIES = [
    dict(slug='operator', published=True, title='Оператор строительного робота',
         short='Работа на объекте рядом с техникой. Опыт в строительстве не нужен, обучаем сами.',
         tasks=['Готовить помещение и перевозить робота между помещениями',
                'Запускать робота и следить за качеством',
                'Решать, что делать, когда что-то идёт не по плану',
                'Передавать замечания инженерам: они напрямую влияют на технику'],
         reqs=['Опыт в строительстве не требуется',
               'Готовность к физической работе: весь день на ногах, на этаже без отделки',
               'Интерес к технике'],
         place='Объекты в Москве и Московской области',
         schedule='[График и смены]',
         terms=['[Оплата]', '[Обучение и спецодежда]', '[Компенсация проезда]']),
]
# =========================================================

HAS_PROJECTS = any(p['published'] for p in PROJECTS)

NAV = [('vidy-rabot', 'vidy-rabot.html', 'Виды работ'), ('tehnologiya', 'tehnologiya.html', 'Технология')]
if HAS_PROJECTS:
    NAV.append(('proekty', 'proekty.html', 'Проекты'))
NAV += [('o-kompanii', 'o-kompanii.html', 'О компании'), ('kariera', 'kariera.html', 'Карьера')]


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


def sales_contacts():
    ph = '<a href="tel:%s">%s</a>' % (''.join(c for c in SALES_PHONE if c.isdigit() or c == '+'), E(SALES_PHONE)) if SALES_PHONE else '<span class="todo">[ТЕЛЕФОН ОТДЕЛА ПРОДАЖ]</span>'
    em = '<a href="mailto:%s">%s</a>' % (E(SALES_EMAIL), E(SALES_EMAIL)) if SALES_EMAIL else '<span class="todo">[ПОЧТА ОТДЕЛА ПРОДАЖ]</span>'
    return '<h3>Отдел продаж</h3><p class="contact">%s</p><p class="contact">%s</p>' % (ph, em)


# ---------- повторяемые блоки ----------
def work_card(w):
    return ('        <a class="card link" href="vidy-rabot.html#%s"><h3>%s</h3><p class="mut">%s</p><span class="more">Состав работ и требования →</span></a>'
            % (w['slug'], E(w['name']), E(w['short'])))


def work_block(w, i):
    band = 'light' if i % 2 == 0 else 'white'
    return f'''  <!-- ВИД РАБОТ: повторяемый блок -->
  <section class="band {band}" id="{w['slug']}"><div class="wrap"><div class="split">
    <div><h2>{E(w['name'])}</h2><p class="lead">{E(w['short'])}</p></div>
    <dl class="fields">
      {row('Поверхности', w['surfaces'])}
      {row('Состав работ', w['scope'])}
      {row('Ручная доводка', w['manual'])}
      {row('Результат к приёмке', w['result'])}
    </dl>
  </div></div></section>
'''


def project_card(p):
    return ('      <a class="card link" href="proekt-%s.html"><span class="lab">%s</span><h3>%s</h3><p class="mut">%s</p><span class="more">Смотреть проект →</span></a>'
            % (p['slug'], E(p['kind']), E(p['title']), E(p['result'])))


def project_page(p):
    demo = not p['published']
    note = '<p class="warn" role="note"><b>Шаблон страницы проекта.</b> Страница не опубликована и не видна в меню. В квадратных скобках — поля, которые заполняются для каждого проекта.</p>' if demo else ''
    media = ('<div class="ph">[ФОТО ИЛИ ВИДЕО С ОБЪЕКТА. Видео — с обложкой и ручным запуском]</div>' if demo else
             ('<img src="%s" alt="%s">' % (E(p['media']), E(p['title'])) if p['media'] else ''))
    client = '' if (is_ph(p['client']) and not demo) or not p['client'] else '<p class="lab">Заказчик: %s</p>' % E(p['client'])
    return f'''  <section class="band night hero"><div class="wrap">
    <p class="lab">{E(p['kind'])}</p>
    <h1 style="max-width:52rem">{E(p['title'])}</h1>
    {client}
  </div></section>

  <section class="band light"><div class="wrap">
    {note}
    <div class="split">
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

  <section class="band sig"><div class="wrap" style="padding-block:4rem;flex-direction:row;flex-wrap:wrap;align-items:center;justify-content:space-between">
    <div style="flex:1 1 24rem"><h2>Есть похожий объект?</h2></div>
    <a class="btn ink" href="vidy-rabot.html#zayavka">Обсудить объект</a>
  </div></section>
'''


def vacancy_card(v):
    return ('      <a class="card link" href="vakansiya-%s.html"><h3>%s</h3><p class="mut">%s</p><p class="lab">%s</p><span class="more">Описание и отклик →</span></a>'
            % (v['slug'], E(v['title']), E(v['short']), E(v['place'])))


def vacancy_page(v):
    return f'''  <section class="band night hero"><div class="wrap">
    <p class="lab">Вакансия</p>
    <h1 style="max-width:52rem">{E(v['title'])}</h1>
    <p class="lead">{E(v['short'])}</p>
    <div class="row"><button class="btn" type="button" data-scroll="zayavka">Откликнуться</button></div>
  </div></section>

  <section class="band light"><div class="wrap">
    <dl class="fields wide">
      {row('Задачи', v['tasks'])}
      {row('Требования', v['reqs'])}
      {row('Место', v['place'])}
      {row('График', v['schedule'])}
      {row('Условия', v['terms'])}
    </dl>
    <p><a class="more" href="kariera.html">← Все вакансии</a></p>
  </div></section>
'''


def home_result():
    if HAS_PROJECTS:
        cards = '\n'.join(project_card(p) for p in PROJECTS if p['published'])
        return f'''  <section class="band stone"><div class="wrap">
    <div class="head"><h2>Проекты</h2><a class="more" href="proekty.html">Все проекты →</a></div>
    <div class="grid">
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
    consent = ('<div class="full check"><input id="f-consent" name="consent" type="checkbox" required aria-describedby="e-consent">'
               '<span><label for="f-consent" class="inl">Я даю</label> <a href="soglasie.html">согласие на обработку персональных данных</a> и принимаю <a href="politika.html">политику конфиденциальности</a>.</span>'
               '<small class="ferr" id="e-consent" hidden></small></div>')
    trap = '<label class="hp" aria-hidden="true">Не заполняйте это поле<input name="website" type="text" tabindex="-1" autocomplete="off"></label>'
    contact = ('<label>Телефон<input id="f-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" aria-describedby="e-phone e-contact"><small class="ferr" id="e-phone" hidden></small></label>\n'
               '      <label>Почта<input id="f-email" name="email" type="email" autocomplete="email" aria-describedby="e-email e-contact"><small class="ferr" id="e-email" hidden></small></label>\n'
               '      <p class="full fhint" id="e-contact">Достаточно одного контакта: телефона или почты.</p>')
    if kind == 'lead':
        head = ('<h2>Обсудить объект</h2><p class="lead">Расскажите, где строите и что нужно сделать. Оценим, подходит ли объём под нашу технику, и вернёмся с расчётом.</p>')
        fields = f'''<fieldset class="full topic"><legend>Тема</legend>
        <label><input type="radio" name="topic" value="raschet" checked> Расчёт работ</label>
        <label><input type="radio" name="topic" value="pilot"> Пилот</label>
      </fieldset>
      <label class="full">Компания<input id="f-company" name="company" type="text" autocomplete="organization" required aria-describedby="e-company"><small class="ferr" id="e-company" hidden></small></label>
      {contact}
      <label class="full">Комментарий об объекте<textarea id="f-message" name="message" rows="4" aria-describedby="h-message"></textarea><small class="fhint" id="h-message">Город, вид работ, площадь, сроки. Необязательно.</small></label>
      <div class="full ffile"><label for="f-file">План или ведомость</label><div class="fpickrow"><input class="vh" id="f-file" name="file" type="file" accept=".pdf,.xlsx,.jpg,.jpeg,.png" data-ext="pdf,xlsx,jpg,jpeg,png" aria-describedby="h-file e-file"><label for="f-file" class="btn ghost fpick">Выбрать файл</label><span class="fname" id="n-file" aria-live="polite">Файл не выбран</span><button type="button" class="fclear" id="x-file" aria-label="Убрать файл" hidden>×</button></div><small class="fhint" id="h-file">Один файл PDF, XLSX, JPG или PNG, до 10 МБ. Необязательно.</small><small class="ferr" id="e-file" hidden></small></div>'''
        done = '<b>Заявка отправлена.</b> Мы свяжемся с вами по указанному контакту.'
    else:
        head = ('<h2>Откликнуться на вакансию</h2><p class="lead">Оставьте контакт, расскажем про условия и пригласим на объект посмотреть на работу вживую.</p>')
        fields = f'''<input type="hidden" name="topic" value="vakansiya">
      <input type="hidden" name="vacancy" value="{E(vacancy)}">
      <p class="full vac">Вакансия: <b>{E(vacancy)}</b></p>
      <label class="full">Имя<input id="f-name" name="name" type="text" autocomplete="name" required aria-describedby="e-name"><small class="ferr" id="e-name" hidden></small></label>
      {contact}
      <label class="full">Комментарий<textarea id="f-message" name="message" rows="4" aria-describedby="h-message"></textarea><small class="fhint" id="h-message">Коротко о себе. Необязательно.</small></label>
      <div class="full ffile"><label for="f-file">Резюме</label><div class="fpickrow"><input class="vh" id="f-file" name="file" type="file" accept=".pdf,.docx" data-ext="pdf,docx" aria-describedby="h-file e-file"><label for="f-file" class="btn ghost fpick">Выбрать файл</label><span class="fname" id="n-file" aria-live="polite">Файл не выбран</span><button type="button" class="fclear" id="x-file" aria-label="Убрать файл" hidden>×</button></div><small class="fhint" id="h-file">Один файл PDF или DOCX, до 10 МБ. Необязательно.</small><small class="ferr" id="e-file" hidden></small></div>'''
        done = '<b>Отклик отправлен.</b> Мы свяжемся с вами по указанному контакту.'
    return f'''
<section class="band dark" id="zayavka"><div class="wrap"><div class="split">
  <div>{head}</div>
  <div>
    <form id="lead" data-form="{kind}" novalidate>
      {fields}
      {trap}
      {consent}
      <div class="full"><button class="btn" type="submit">Отправить</button></div>
    </form>
    <p id="fnote" role="alert" hidden></p>
    <div id="sent" role="status" tabindex="-1" hidden>{done}</div>
  </div>
</div></div></section>
'''


def footer():
    c = COMPANY
    t = lambda v, ph: E(v) if v else '<span class="todo">[%s]</span>' % ph
    card = '<a href="%s" download>Карточка предприятия</a>' % E(CARD_FILE) if CARD_FILE else '<a href="#" hidden data-wait="card">Карточка предприятия</a>'
    return f'''<footer id="kontakty"><div class="wrap">
  <div class="fcol">
    <a class="logo" href="index.html"><img src="brand/ice-blue-s-podpisyu-dlya-temnogo-fona.svg" alt="Робофрейм, роботизированный строительный подрядчик" width="283" height="37"></a>
    <div class="fcontacts">{sales_contacts()}</div>
  </div>
  <nav aria-label="Меню в подвале">{''.join('<a href="%s">%s</a>' % (h, n) for _, h, n in NAV)}</nav>
  <div class="req">
    <span>ООО «{t(c['name'], 'НАЗВАНИЕ')}» · ИНН {t(c['inn'], 'ИНН')} · ОГРН {t(c['ogrn'], 'ОГРН')}</span>
    <span>{t(c['address'], 'ЮРИДИЧЕСКИЙ АДРЕС')}</span>
    <span class="flinks">{card}<a href="politika.html">Политика конфиденциальности</a><a href="soglasie.html">Согласие на обработку данных</a></span>
    <span>© {YEAR}</span>
  </div>
</div></footer>'''


def page_html(p, body):
    robots = '' if (INDEXABLE and not p.get('noindex')) else '<meta name="robots" content="noindex, nofollow">\n'
    url = SITE_URL + '/' + ('' if p['file'] == 'index.html' else p['file'])
    nav = '\n'.join('      <a href="%s"%s>%s</a>' % (href, ' aria-current="page"' if key == p.get('nav') else '', name) for key, href, name in NAV)
    nav += '\n      <a href="#kontakty">Контакты</a>'
    form = form_html(p['form'], p.get('vacancy', '')) if p.get('form') else ''
    if p.get('form') == 'lead':
        cta = '<button class="btn" type="button" data-scroll="zayavka">Обсудить объект</button>'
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
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Exo+2:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500&display=swap">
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
  <p>Мы используем cookie и Яндекс Метрику, чтобы понимать, как посетители пользуются сайтом. Подробнее — в <a href="politika.html">политике конфиденциальности</a>.</p>
  <div class="row"><button class="btn" type="button" data-cookie="yes">Принять</button><button class="btn ghost" type="button" data-cookie="no">Отказаться</button></div>
</div>

<script src="assets/site.js"></script>
</body>
</html>
'''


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
"""


def src(name):
    return open(os.path.join(SRC, name), encoding='utf-8').read()


def main():
    css = src('_base.css')
    css = css.replace('.view{animation:in .35s ease-out}\n', '').replace('@keyframes in{from{transform:translateY(10px)}to{transform:none}}\n', '')
    css = css.replace('@media (max-width:56rem){', '@media (max-width:66rem){')   # меню длиннее: бургер включается раньше
    css = ('body{margin:0}img{max-width:100%}[hidden]{display:none!important}\n'
           '.skip{position:absolute;left:-9999px}.skip:focus{left:1rem;top:1rem;z-index:99;background:#fff;color:#0E1A25;padding:.6rem 1rem}\n' + css + EXTRA_CSS)
    os.makedirs(os.path.join(ROOT, 'assets'), exist_ok=True)
    open(os.path.join(ROOT, 'assets', 'site.css'), 'w', encoding='utf-8').write(css)

    works_names = ', '.join(w['name'].lower() for w in WORKS)
    pages = [
        (dict(file='index.html', nav='index',
              title='Робофрейм — роботизированная отделка для застройщиков',
              desc='Роботизированный строительный подрядчик. Выполняем отделочные работы на объекте своей техникой и командой: вы принимаете объём по акту. Москва и Московская область.'),
         src('index.html').replace('{{WORK_CARDS}}', '\n'.join(work_card(w) for w in WORKS)).replace('{{RESULT_OR_PROJECTS}}', home_result())),
        (dict(file='vidy-rabot.html', nav='vidy-rabot', form='lead',
              title='Виды работ — Робофрейм',
              desc='Что Робофрейм выполняет на объекте: %s. Состав работ, требования к площадке, цена и график, порядок сдачи, условия пилота.' % works_names),
         src('vidy-rabot.html').replace('{{WORKS}}', '\n'.join(work_block(w, i) for i, w in enumerate(WORKS)))),
        (dict(file='tehnologiya.html', nav='tehnologiya',
              title='Технология — Робофрейм',
              desc='Как проходит роботизированная отделка: подготовка, сканирование помещения, работа робота и оператора, ручная доводка и контроль качества.'),
         src('tehnologiya.html')),
        (dict(file='o-kompanii.html', nav='o-kompanii',
              title='О компании — Робофрейм',
              desc='Робофрейм — российская технологическая компания, роботизированный строительный подрядчик. Работаем в Москве и Московской области.'),
         src('o-kompanii.html').replace('{{SALES_CONTACTS}}', sales_contacts())),
        (dict(file='politika.html', title='Политика конфиденциальности — Робофрейм',
              desc='Как Робофрейм обрабатывает персональные данные, оставленные на сайте.'), src('politika.html')),
        (dict(file='soglasie.html', title='Согласие на обработку персональных данных — Робофрейм',
              desc='Текст согласия на обработку персональных данных для форм сайта Робофрейм.'), src('soglasie.html')),
        (dict(file='404.html', noindex=True, title='Страница не найдена — Робофрейм',
              desc='Такой страницы нет. Перейдите на главную сайта Робофрейм.'), src('404.html')),
    ]

    # карьера: список + страница каждой вакансии
    open_v = [v for v in VACANCIES if v['published']]
    lst = '\n'.join(vacancy_card(v) for v in open_v) if open_v else '      <p class="lead">Сейчас открытых вакансий нет.</p>'
    pages.append((dict(file='kariera.html', nav='kariera', title='Карьера — Робофрейм',
                       desc='Открытые вакансии Робофрейма: работа с роботами на строительных объектах Москвы и области.'),
                  f'''  <section class="band night hero"><div class="wrap">
    <h1 style="max-width:52rem">Карьера</h1>
    <p class="lead">Работа с настоящей техникой на настоящих объектах.</p>
  </div></section>

  <section class="band light"><div class="wrap">
    <h2>Открытые вакансии</h2>
    <!-- ВАКАНСИЯ: карточка в списке, у каждой своя страница -->
    <div class="grid">
{lst}
    </div>
  </div></section>
'''))
    for v in open_v:
        pages.append((dict(file='vakansiya-%s.html' % v['slug'], nav='kariera', form='vacancy', vacancy=v['title'],
                           title='%s — вакансия в Робофрейм' % v['title'], desc=v['short']), vacancy_page(v)))

    # проекты: список и страницы; неопубликованные собираются как шаблон без ссылок на них
    if HAS_PROJECTS:
        cards = '\n'.join(project_card(p) for p in PROJECTS if p['published'])
        pages.append((dict(file='proekty.html', nav='proekty', title='Проекты — Робофрейм',
                           desc='Выполненные пилоты и подряды Робофрейма: задача, условия, объём и фактический результат.'),
                      f'''  <section class="band night hero"><div class="wrap">
    <h1 style="max-width:52rem">Проекты</h1>
    <p class="lead">Пилоты и подряды: задача, условия на объекте и фактический результат.</p>
  </div></section>

  <section class="band light"><div class="wrap">
    <div class="grid">
{cards}
    </div>
  </div></section>
'''))
    for p in PROJECTS:
        pages.append((dict(file='proekt-%s.html' % p['slug'], nav='proekty', noindex=not p['published'],
                           title='%s — проект Робофрейм' % p['title'], desc='%s: %s' % (p['kind'], p['task'])), project_page(p)))

    for meta, body in pages:
        open(os.path.join(ROOT, meta['file']), 'w', encoding='utf-8').write(page_html(meta, body))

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
