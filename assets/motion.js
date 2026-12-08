/* Движение сайта: лёгкие анимации при прокрутке (GSAP). Прокрутка обычная, без инерции.
   Библиотеки лежат в assets/vendor, со сторонних серверов ничего не грузится.
   Если человек просит «уменьшить движение» в настройках системы, анимаций нет, всё видно сразу. */
(function () {
  'use strict';
  if (!window.gsap || !window.ScrollTrigger) return;
  gsap.registerPlugin(ScrollTrigger);
  var root = document.documentElement;
  var header = document.querySelector('header');
  var headH = function () { return header ? header.offsetHeight : 0; };

  var mm = gsap.matchMedia();
  mm.add('(prefers-reduced-motion: no-preference)', function () {
    var ease = 'expo.out';

    /* первый экран показывается сразу, без анимации появления */
    root.classList.remove('mo');

    /* ---------- план этажа: помещения закрашиваются полосами снизу вверх по мере прокрутки,
                  как робот проходит стену; строки отчёта получают статус в том же порядке ---------- */
    gsap.utils.toArray('.plan').forEach(function (plan) {
      var box = plan.closest('.docbody') || plan;
      var rooms = ['a', 'b', 'c'].map(function (id) { return plan.querySelector('g[data-room="' + id + '"] .rm'); }).filter(Boolean);
      var marks = ['a', 'b', 'c'].map(function (id) { return box.querySelector('tr[data-room="' + id + '"] .st'); }).filter(Boolean);
      if (!rooms.length) return;
      var tl = gsap.timeline({
        defaults: { ease: 'none' },
        scrollTrigger: { trigger: plan, start: 'top 80%', end: 'bottom 50%', scrub: 0.8 }
      });
      rooms.forEach(function (r, i) {
        tl.fromTo(r, { scaleY: 0, transformOrigin: '50% 100%' }, { scaleY: 1, duration: 1 }, i);
        if (marks[i]) tl.fromTo(marks[i], { autoAlpha: 0.15 }, { autoAlpha: 1, duration: 0.3 }, i + 0.7);
      });
    });

    /* ---------- шкала этапов: номера загораются по очереди вслед за прокруткой ---------- */
    gsap.utils.toArray('.tl:not(.v)').forEach(function (tlist) {
      var items = tlist.querySelectorAll('li');
      gsap.fromTo(items, { '--on': 0 }, {
        '--on': 1, stagger: 0.5, ease: 'none',
        scrollTrigger: { trigger: tlist, start: 'top 75%', end: 'bottom 60%', scrub: 0.6 }
      });
    });

  });

  /* шрифт догрузился: пересчитать точки срабатывания */
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { ScrollTrigger.refresh(); });
})();
