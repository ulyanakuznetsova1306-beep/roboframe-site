/* ============================================================
   НАСТРОЙКИ САЙТА. Менять только здесь.
   ============================================================ */
var SITE = {
  // Адрес, на который сайт отправляет заявки (POST, JSON).
  // Пока пусто: форма проверяет поля, но честно пишет, что приём не подключён.
  FORM_ENDPOINT: '',

  // Номер счётчика Яндекс Метрики. 0 = счётчик выключен и запрос про cookie не показывается.
  METRIKA_ID: 0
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

  /* кнопки, которые прокручивают к блоку на этой же странице */
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-scroll]'); if (!b) return;
    var el = document.getElementById(b.dataset.scroll); if (!el) return;
    el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth' });
    var first = el.querySelector('input:not([type=hidden]):not(.hp)');
    if (first && b.dataset.scroll === 'zayavka') setTimeout(function () { first.focus({ preventScroll: true }); }, reduce ? 0 : 500);
  });

  /* ---------- форма заявки ---------- */
  var form = document.getElementById('lead');
  if (form) {
    var note = document.getElementById('fnote'), sent = document.getElementById('sent'), btn = form.querySelector('button[type=submit]');
    var rules = {
      name: function (v) { return v.trim().length >= 2 ? '' : 'Укажите имя.'; },
      phone: function (v) { var d = v.replace(/\D/g, ''); return d.length >= 10 && d.length <= 15 ? '' : 'Укажите телефон: не меньше 10 цифр.'; },
      email: function (v) { v = v.trim(); return !v || /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v) ? '' : 'Проверьте адрес почты.'; },
      consent: function (v, el) { return el.checked ? '' : 'Отметьте согласие: без него мы не можем принять заявку.'; }
    };
    var check = function (name) {
      var el = form.elements[name], msg = rules[name](el.value, el), box = document.getElementById('e-' + name);
      box.textContent = msg; box.hidden = !msg;
      if (msg) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid');
      return !msg;
    };
    Object.keys(rules).forEach(function (name) {
      var el = form.elements[name];
      el.addEventListener(name === 'consent' ? 'change' : 'blur', function () { if (el.value || name === 'consent' || el.hasAttribute('aria-invalid')) check(name); });
    });
    var say = function (text, bad) {
      note.textContent = text; note.hidden = !text; note.classList.toggle('bad', !!bad);
    };
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      say('');
      var firstBad = null;
      Object.keys(rules).forEach(function (name) { if (!check(name) && !firstBad) firstBad = form.elements[name]; });
      if (firstBad) { firstBad.focus(); return; }
      var done = function () {
        form.hidden = true; sent.hidden = false; sent.focus();
        if (window.ym && SITE.METRIKA_ID) window.ym(SITE.METRIKA_ID, 'reachGoal', form.elements.topic.value === 'vacancy' ? 'vacancy' : 'lead');
      };
      if (form.elements.website.value) { done(); return; }           // ловушка для ботов
      if (!SITE.FORM_ENDPOINT) { say('Приём заявок пока не подключён, заявка не отправлена.', true); return; }
      var data = {
        topic: form.elements.topic.value,
        name: form.elements.name.value.trim(),
        company: form.elements.company.value.trim(),
        phone: form.elements.phone.value.trim(),
        email: form.elements.email.value.trim(),
        message: form.elements.message.value.trim(),
        page: location.pathname,
        consent: true,
        consent_at: new Date().toISOString()
      };
      btn.disabled = true; btn.textContent = 'Отправляем…';
      fetch(SITE.FORM_ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
        .then(function (r) { if (!r.ok) throw new Error(String(r.status)); done(); })
        .catch(function () {
          say('Не получилось отправить заявку. Проверьте интернет и попробуйте ещё раз через минуту.', true);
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
