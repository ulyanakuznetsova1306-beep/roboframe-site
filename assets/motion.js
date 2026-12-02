/* Движение сайта: плавная прокрутка (Lenis) и анимации при прокрутке (GSAP).
   Библиотеки лежат в assets/vendor, со сторонних серверов ничего не грузится.
   Если человек просит «уменьшить движение» в настройках системы, анимаций нет, всё видно сразу. */
(function () {
  'use strict';
  if (!window.gsap || !window.ScrollTrigger) return;
  gsap.registerPlugin(ScrollTrigger, SplitText);
  var root = document.documentElement;
  var header = document.querySelector('header');
  var headH = function () { return header ? header.offsetHeight : 0; };

  /* ---------- плавная прокрутка: Lenis едет на часах GSAP, чтобы анимации и прокрутка шли в один кадр ---------- */
  if (window.Lenis) {
    var lenis = new Lenis({ autoRaf: false, anchors: { offset: -headH() - 16 }, stopInertiaOnNavigate: true });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
    gsap.ticker.lagSmoothing(0);
    window.rfScrollTo = function (el) { lenis.scrollTo(el, { offset: -headH() - 16 }); };
    /* меню на телефоне открыто: страница под ним не прокручивается */
    if (header) new MutationObserver(function () { header.classList.contains('open') ? lenis.stop() : lenis.start(); })
      .observe(header, { attributes: true, attributeFilter: ['class'] });
  }

  var mm = gsap.matchMedia();
  mm.add('(prefers-reduced-motion: no-preference)', function () {
    var ease = 'expo.out';

    /* ---------- первый экран: заголовок поднимается строками, затем текст и кнопки ---------- */
    var h1 = document.querySelector('.hero h1');
    var ready = (document.fonts && document.fonts.ready) ? Promise.race([document.fonts.ready, new Promise(function (r) { setTimeout(r, 900); })]) : Promise.resolve();
    /* заголовок режем на строки, только когда шрифт уже загружен: иначе строки пересобираются на лету и анимация дёргается */
    if (h1) ready.then(function () {
      var hero = h1.closest('.htext') || h1.parentNode;
      var rest = [].slice.call(hero.children).filter(function (n) { return n !== h1; });
      SplitText.create(h1, {
        type: 'lines', mask: 'lines', linesClass: 'ln',
        onSplit: function (s) {
          var tl = gsap.timeline();
          tl.from(s.lines, { yPercent: 105, duration: 1.1, stagger: 0.09, ease: ease });
          if (rest.length) tl.from(rest, { y: 18, autoAlpha: 0, duration: 0.9, stagger: 0.08, ease: ease }, 0.35);
          tl.call(function () { s.revert(); });   // после появления заголовок снова обычный текст
          return tl;
        }
      });
      root.classList.remove('mo');
    });
    else root.classList.remove('mo');

    /* ---------- заголовки разделов: строки поднимаются, когда раздел доезжает до экрана ---------- */
    gsap.utils.toArray('main .band h2').forEach(function (h) {
      if (h.closest('.hero, form') || h.getBoundingClientRect().top < innerHeight * 0.9) return;
      SplitText.create(h, {
        type: 'lines', mask: 'lines', linesClass: 'ln', autoSplit: true,
        onSplit: function (s) {
          return gsap.from(s.lines, {
            yPercent: 105, duration: 1, stagger: 0.08, ease: ease,
            scrollTrigger: { trigger: h, start: 'top 88%', once: true }
          });
        }
      });
    });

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
