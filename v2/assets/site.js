/* ============================================================
   НАСТРОЙКИ САЙТА. Менять только здесь.
   ============================================================ */
var SITE = {
  // Адрес, на который сайт отправляет обе формы (POST, multipart/form-data, с файлом).
  // Пока пусто: форма проверяет поля, но честно пишет, что приём не подключён.
  FORM_ENDPOINT: '',

  // Номер счётчика Яндекс Метрики. 0 = счётчик выключен и запрос про cookie не показывается.
  METRIKA_ID: 0,

  // Цели Метрики: по одной на каждую успешную отправку.
  GOALS: { raschet: 'zayavka_raschet', pilot: 'zayavka_pilot', vakansiya: 'otklik_vakansiya' },

  // Наибольший размер вложения, МБ.
  MAX_FILE_MB: 10
};
/* ============================================================ */

(function () {
  'use strict';
  var reduce = window.matchMedia('(prefers-reduced-motion:reduce)').matches;

  /* меню на телефоне */
  var hd = document.querySelector('header'), bg = document.getElementById('burger'), nav = document.getElementById('mainnav');
  function menu(on) { hd.classList.toggle('open', on); bg.setAttribute('aria-expanded', String(on)); }
  if (bg && nav) {
    bg.addEventListener('click', function () { menu(!hd.classList.contains('open')); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) menu(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') menu(false); });
  }

  /* первый экран: схема стены закрашивается полосами по кругу. Без скрипта и при «уменьшении движения» стена просто закрашена */
  var pass = document.querySelector('.pass');
  if (pass && !reduce) {
    var lanes = pass.querySelector('.lanes'), head = pass.querySelector('.pfront');
    var nEl = document.getElementById('pass-n'), pEl = document.getElementById('pass-p'), bEl = document.getElementById('pass-b');
    var T = 7500, HOLD = 2600, FADE = 500, el0 = 0, last = null, live = false, shown = true, raf = 0;
    var draw = function (p, fade) {
      lanes.style.strokeDashoffset = 1 - p; lanes.style.opacity = fade;
      head.style.strokeDashoffset = -p; head.style.opacity = p > 0 && p < 1 ? 1 : 0;
      var n = String(Math.min(10, Math.floor(p * 10) + 1)), pc = String(Math.round(p * 100));
      if (nEl.textContent !== n) nEl.textContent = n;
      if (pEl.textContent !== pc) pEl.textContent = pc;
      bEl.style.setProperty('--p', (p * fade).toFixed(3));
    };
    var tick = function (ts) {
      if (last !== null) el0 += ts - last;
      last = ts;
      var c = el0 % (T + HOLD + FADE);
      if (c < T) draw(c / T, 1); else if (c < T + HOLD) draw(1, 1); else draw(1, 1 - (c - T - HOLD) / FADE);
      raf = requestAnimationFrame(tick);
    };
    var run = function () {
      var on = shown && !document.hidden;
      if (on && !live) { live = true; last = null; raf = requestAnimationFrame(tick); }
      if (!on && live) { live = false; cancelAnimationFrame(raf); }
    };
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { shown = es[0].isIntersecting; run(); }).observe(pass);
    document.addEventListener('visibilitychange', run);
    el0 = 350; run();
  }

  /* сетка первого экрана подсвечивается под курсором */
  var hero = document.querySelector('.hero');
  if (hero && !reduce && window.matchMedia('(hover:hover) and (pointer:fine)').matches) {
    hero.addEventListener('pointermove', function (e) {
      var r = hero.getBoundingClientRect();
      hero.style.setProperty('--mx', (e.clientX - r.left) + 'px'); hero.style.setProperty('--my', (e.clientY - r.top) + 'px');
    });
    hero.addEventListener('pointerleave', function () { hero.style.removeProperty('--mx'); hero.style.removeProperty('--my'); });
  }

  /* образец отчёта: помещение на плане и строка таблицы подсвечивают друг друга */
  [].forEach.call(document.querySelectorAll('.doc'), function (doc) {
    var hot = function (id) { [].forEach.call(doc.querySelectorAll('[data-room]'), function (n) { n.classList.toggle('hot', !!id && n.dataset.room === id); }); };
    doc.addEventListener('pointerover', function (e) { var n = e.target.closest('[data-room]'); hot(n ? n.dataset.room : ''); });
    doc.addEventListener('pointerleave', function () { hot(''); });
  });

  /* появление блоков при прокрутке. Скрываем только то, что ниже экрана: без скрипта всё видно сразу */
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('rv-in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    [].forEach.call(document.querySelectorAll('.tl li, .plate, .cols3 > div, .doc, .rowlink, .strike li'), function (el) {
      if (el.getBoundingClientRect().top < window.innerHeight * 0.92) return;
      var i = [].indexOf.call(el.parentNode.children, el);
      el.style.transitionDelay = (el.matches('.tl li, .cols3 > div') ? i * 90 : 0) + 'ms';
      el.classList.add('rv-wait'); io.observe(el);
    });
  }

  var form = document.getElementById('lead');

  /* тема заявки: «Расчёт работ» или «Пилот». Меняется кнопкой «Обсудить пилот», адресом ?tema=pilot и вручную */
  function setTopic(t) {
    if (!form) return;
    var r = form.querySelector('input[type=radio][name=topic][value="' + t + '"]');
    if (r) r.checked = true;
  }
  if (/[?&]tema=pilot\b/.test(location.search)) setTopic('pilot');

  /* кнопки, которые прокручивают к блоку на этой же странице */
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-scroll]'); if (!b) return;
    var el = document.getElementById(b.dataset.scroll); if (!el) return;
    if (b.dataset.topic) setTopic(b.dataset.topic);
    el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth' });
    var first = el.querySelector('input[type=text]:not([tabindex="-1"])');
    if (first) setTimeout(function () { first.focus({ preventScroll: true }); }, reduce ? 0 : 500);
  });

  /* ---------- формы: заявка заказчика и отклик на вакансию ---------- */
  if (form) {
    var kind = form.dataset.form;                       // lead | vacancy
    var note = document.getElementById('fnote'), sent = document.getElementById('sent'), btn = form.querySelector('button[type=submit]');
    var el = function (n) { return form.elements[n]; };
    var hint = document.getElementById('e-contact'), hintText = hint.textContent;
    var counted = false;

    var show = function (name, msg) {
      var box = document.getElementById('e-' + name), f = el(name);
      if (box) { box.textContent = msg; box.hidden = !msg; }
      if (f && f.setAttribute) { if (msg) f.setAttribute('aria-invalid', 'true'); else f.removeAttribute('aria-invalid'); }
      return !msg;
    };
    var phoneOk = function (v) { var d = v.replace(/\D/g, ''); return d.length >= 10 && d.length <= 15; };
    var emailOk = function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()); };

    var checks = {
      company: function () { return kind !== 'lead' || show('company', el('company').value.trim().length >= 2 ? '' : 'Укажите название компании.'); },
      name: function () { return kind !== 'vacancy' || show('name', el('name').value.trim().length >= 2 ? '' : 'Укажите имя.'); },
      contact: function () {
        var p = el('phone').value.trim(), m = el('email').value.trim(), ok = true;
        ok = show('phone', p && !phoneOk(p) ? 'Проверьте телефон: нужно не меньше 10 цифр.' : '') && ok;
        ok = show('email', m && !emailOk(m) ? 'Проверьте адрес почты.' : '') && ok;
        var none = !p && !m;
        hint.textContent = none ? 'Укажите телефон или почту: нужен хотя бы один контакт.' : hintText;
        hint.classList.toggle('bad', none);
        if (none) { el('phone').setAttribute('aria-invalid', 'true'); el('email').setAttribute('aria-invalid', 'true'); }
        return ok && !none;
      },
      file: function () {
        var f = el('file'), file = f.files && f.files[0];
        if (!file) return show('file', '');
        var ext = (file.name.split('.').pop() || '').toLowerCase(), allowed = f.dataset.ext.split(',');
        if (allowed.indexOf(ext) < 0) return show('file', 'Этот тип файла не подходит. Можно: ' + allowed.join(', ').toUpperCase().replace('JPG, JPEG', 'JPG') + '.');
        if (file.size > SITE.MAX_FILE_MB * 1024 * 1024) return show('file', 'Файл больше ' + SITE.MAX_FILE_MB + ' МБ. Выберите файл поменьше.');
        return show('file', '');
      },
      consent: function () { return show('consent', el('consent').checked ? '' : 'Отметьте согласие: без него мы не можем принять обращение.'); }
    };
    var focusOf = { company: 'company', name: 'name', contact: 'phone', file: 'file', consent: 'consent' };

    /* подсказываем об ошибке сразу, как человек ушёл с поля; сами значения не трогаем никогда */
    ['company', 'name'].forEach(function (n) { if (el(n)) el(n).addEventListener('blur', function () { if (el(n).value || el(n).hasAttribute('aria-invalid')) checks[n](); }); });
    ['phone', 'email'].forEach(function (n) { el(n).addEventListener('blur', function () { if (el('phone').value || el('email').value || hint.classList.contains('bad')) checks.contact(); }); });
    /* своя кнопка выбора файла: имя файла рядом и крестик, чтобы убрать */
    var fname = document.getElementById('n-file'), fclear = document.getElementById('x-file');
    var fileUi = function () {
      var file = el('file').files && el('file').files[0];
      fname.textContent = file ? file.name : 'Файл не выбран';
      fclear.hidden = !file;
    };
    el('file').addEventListener('change', function () { fileUi(); checks.file(); });
    fclear.addEventListener('click', function () { el('file').value = ''; fileUi(); checks.file(); el('file').focus(); });
    el('consent').addEventListener('change', checks.consent);

    var say = function (text, bad) { note.textContent = text; note.hidden = !text; note.classList.toggle('bad', !!bad); };
    var topic = function () { return kind === 'vacancy' ? 'vakansiya' : (form.querySelector('input[name=topic]:checked') || {}).value || 'raschet'; };

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      say('');
      var firstBad = null;
      Object.keys(checks).forEach(function (k) { if (!checks[k]() && !firstBad) firstBad = focusOf[k]; });
      if (firstBad) { el(firstBad).focus(); return; }

      var done = function () {
        form.hidden = true; sent.hidden = false; sent.focus();
        if (!counted && window.ym && SITE.METRIKA_ID) { counted = true; window.ym(SITE.METRIKA_ID, 'reachGoal', SITE.GOALS[topic()]); }
      };
      if (el('website').value) { done(); return; }                       // ловушка для ботов
      if (!SITE.FORM_ENDPOINT) { say('Приём обращений пока не подключён, форма не отправлена. Введённые данные сохранены в полях.', true); return; }

      var data = new FormData(form);
      data.delete('website');
      data.set('topic', topic());
      data.set('topic_title', { raschet: 'Расчёт работ', pilot: 'Пилот', vakansiya: 'Отклик на вакансию' }[topic()]);
      data.set('page', location.pathname);
      data.set('consent_at', new Date().toISOString());

      btn.disabled = true; btn.textContent = 'Отправляем…';
      fetch(SITE.FORM_ENDPOINT, { method: 'POST', body: data })
        .then(function (r) { if (!r.ok) throw new Error(String(r.status)); done(); })
        .catch(function () {
          say('Не получилось отправить. Проверьте интернет и попробуйте ещё раз: всё, что вы ввели, осталось в полях.', true);
          btn.disabled = false; btn.textContent = 'Отправить';
        });
    });
  }

  /* ---------- Яндекс Метрика: включается только номером в настройках и после согласия на cookie ---------- */
  function metrika() {
    var id = SITE.METRIKA_ID; if (!id || window.ym) return;
    (function (m, e, t, r, i, k, a) {
      m[i] = m[i] || function () { (m[i].a = m[i].a || []).push(arguments); }; m[i].l = 1 * new Date();
      k = e.createElement(t); a = e.getElementsByTagName(t)[0]; k.async = 1; k.src = r; a.parentNode.insertBefore(k, a);
    })(window, document, 'script', 'https://mc.yandex.ru/metrika/tag.js', 'ym');
    window.ym(id, 'init', { clickmap: true, trackLinks: true, accurateTrackBounce: true });
  }
  if (SITE.METRIKA_ID) {
    var bar = document.getElementById('cookie'), ans = null;
    try { ans = localStorage.getItem('rf-cookie'); } catch (e) {}
    if (ans === 'yes') metrika();
    else if (ans !== 'no' && bar) {
      bar.hidden = false;
      bar.addEventListener('click', function (e) {
        var b = e.target.closest('[data-cookie]'); if (!b) return;
        try { localStorage.setItem('rf-cookie', b.dataset.cookie); } catch (err) {}
        bar.hidden = true;
        if (b.dataset.cookie === 'yes') metrika();
      });
    }
  }
})();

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
