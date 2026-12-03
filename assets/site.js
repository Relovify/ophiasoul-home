/* Ophiasoul site script. UI and optional motion, bound with addEventListener (no inline handlers):
   1. the header shows from the second screen on (the progress is drawn per screen, from the memory graph);
   2. printing opens every collapsed section, then closes them again;
   3. the returned-hours calculator, a dashboard that works in the browser and sends nothing;
   4. once-only reveals, divider drawing, button light and calculator counts. */
(function () {
  'use strict';

  /* 1. the header shows from the second screen on (D-20261202-01): after one screen of scrolling, or once the first
        section's bottom passes mid-screen, whichever comes first (a tall first section on a phone must not hide it
        for long) */
  var first = document.querySelector('[data-slide]');
  var root = document.documentElement;
  var motionQuery = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  var canMove = function () { return !!motionQuery && !motionQuery.matches; };
  var finishCounts = function () {};
  var queued = false;
  function follow() {
    queued = false;
    var on = !first || window.scrollY >= window.innerHeight || first.getBoundingClientRect().bottom < window.innerHeight * 0.5;
    root.classList.toggle('bar-on', on);
  }
  function queue() {
    if (queued) { return; }
    queued = true;
    window.requestAnimationFrame(follow);
  }
  window.addEventListener('scroll', queue, { passive: true });
  window.addEventListener('resize', queue);
  follow();
  root.classList.add('header-ready');

  var skip = document.querySelector('.skip-link');
  if (skip) {
    skip.addEventListener('click', function () {
      document.getElementById('main-content').focus({ preventScroll: true });
    });
  }

  /* the season's icons leave on their own after the last day (content/_site.txt season-until), even on a page that
     was built before that day; the end of the day in Mexico City */
  Array.prototype.forEach.call(document.querySelectorAll('.cta-season[data-until]'), function (season) {
    var until = Date.parse(season.getAttribute('data-until') + 'T23:59:59-06:00');
    if (isFinite(until) && Date.now() > until) { season.parentNode.removeChild(season); }
  });

  /* 2. print with every collapsed section open */
  var reopened = [];
  window.addEventListener('beforeprint', function () {
    reopened = Array.prototype.slice.call(document.querySelectorAll('details.fold:not([open])'));
    reopened.forEach(function (d) { d.open = true; });
  });
  window.addEventListener('afterprint', function () {
    reopened.forEach(function (d) { d.open = false; });
    reopened = [];
  });

  /* Only below-view content opts in. Missing APIs or a reduced-motion preference leave it visible.
     The cover, its approved animation and the seasonal decoration are never motion targets. */
  var revealObserver;
  function startMotion() {
    if (!canMove() || !window.IntersectionObserver) { return; }
    try {
      revealObserver = new window.IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting && entry.intersectionRatio >= 0.15) {
            entry.target.classList.add('motion-visible');
            revealObserver.unobserve(entry.target);
          }
        });
      }, { threshold: 0.15 });
      Array.prototype.forEach.call(document.querySelectorAll('.slide:not(.cover)'), function (section) {
        var stagger = 0;
        var stepStagger = 0;
        Array.prototype.forEach.call(section.querySelectorAll('h2, h3, .card, ol.steps > li'), function (el) {
          if (el.matches('.scroll-statement')) { return; }
          if (el.closest('.card') && !el.matches('.card')) { return; }
          if (el.getBoundingClientRect().top < window.innerHeight || el.classList.contains('motion-visible')) { return; }
          el.style.setProperty('--motion-delay', el.matches('.card, ol.steps > li') ? stepStagger++ * 180 + 'ms' : stagger++ * 75 + 'ms');
          el.classList.add('motion-reveal');
          revealObserver.observe(el);
        });
      });
      Array.prototype.forEach.call(document.querySelectorAll('.scroll-statement'), function (el) {
        if (el.getBoundingClientRect().top < window.innerHeight || el.classList.contains('motion-visible')) { return; }
        el.classList.add('statement-pending');
        revealObserver.observe(el);
      });
      Array.prototype.forEach.call(document.querySelectorAll('.tick, [data-layout="document"] .slide + .slide > .wrap, .foot'), function (el) {
        if (el.closest('.cover') || el.getBoundingClientRect().top < window.innerHeight || el.classList.contains('motion-visible')) { return; }
        el.classList.add(el.matches('.tick') ? 'motion-line' : 'motion-divider');
        revealObserver.observe(el);
      });
      root.classList.add('js-motion');
    } catch (error) {
      root.classList.remove('js-motion');
      if (revealObserver) { revealObserver.disconnect(); }
    }
  }
  startMotion();
  if (motionQuery) {
    var motionChanged = function () {
      if (!canMove()) {
        root.classList.remove('js-motion');
        if (revealObserver) { revealObserver.disconnect(); }
        Array.prototype.forEach.call(document.querySelectorAll('.motion-reveal, .motion-line, .motion-divider, .scroll-statement'), function (el) {
          el.classList.add('motion-visible');
        });
        Array.prototype.forEach.call(document.querySelectorAll('.motion-shining'), function (el) { el.classList.remove('motion-shining'); });
        finishCounts();
      } else { startMotion(); }
    };
    if (motionQuery.addEventListener) { motionQuery.addEventListener('change', motionChanged); }
    else if (motionQuery.addListener) { motionQuery.addListener(motionChanged); }
  }
  document.addEventListener('focusin', function (event) {
    var el = event.target.closest('.motion-reveal');
    if (el) {
      el.classList.add('motion-visible');
      if (revealObserver) { revealObserver.unobserve(el); }
    }
  });
  Array.prototype.forEach.call(document.querySelectorAll('.cta'), function (button) {
    var shine = document.createElement('span');
    shine.className = 'button-shine';
    shine.setAttribute('aria-hidden', 'true');
    button.appendChild(shine);
    function glint() {
      if (canMove() && root.classList.contains('js-motion')) { button.classList.add('motion-shining'); }
    }
    button.addEventListener('pointerenter', function (event) { if (event.pointerType !== 'touch') { glint(); } });
    button.addEventListener('pointerdown', glint);
    button.addEventListener('focus', function () { if (button.matches(':focus-visible')) { glint(); } });
    shine.addEventListener('animationend', function () { button.classList.remove('motion-shining'); });
  });

  /* Loops keep their approved timing. Visibility only changes their play state. */
  var loopTargets = Array.prototype.filter.call(document.querySelectorAll('.flow-diagram, .slide.cover .cover-mark'), function (el) {
    return el.matches('.flow-diagram') || Array.prototype.some.call(el.children, function (child) {
      return child.classList.contains('mark-sheen');
    });
  });
  if (loopTargets.length && window.IntersectionObserver) {
    var loopObserver = new window.IntersectionObserver(function (entries) {
      entries.forEach(function (entry) { entry.target.classList.toggle('loop-in-view', entry.isIntersecting); });
    }, { threshold: 0 });
    Array.prototype.forEach.call(loopTargets, function (el) {
      loopObserver.observe(el);
    });
  }

  /* The band fades within its empty 20vh edges. Text has at least 24vh clearance.
     CSS view timelines own supported browsers; threshold observers supply the fallback. */
  var viewTimeline = window.CSS && window.CSS.supports('animation-timeline', 'view(block 0px)') &&
    window.CSS.supports('animation-range', 'entry 0% exit 100%');
  var bandTargets = document.querySelectorAll('.scroll-band, .band-edge');
  if (bandTargets.length && !viewTimeline && window.IntersectionObserver) {
    var thresholds = [];
    for (var t = 0; t <= 50; t++) { thresholds.push(t / 50); }
    var bandObserver = new window.IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        var band = entry.target.closest('.scroll-band');
        var rect = band.getBoundingClientRect();
        var height = window.innerHeight;
        var opacity = Math.max(0, Math.min(1, (height - rect.top) / (height * 0.2), rect.bottom / (height * 0.2)));
        band.style.setProperty('--band-opacity', opacity);
      });
    }, { threshold: thresholds });
    Array.prototype.forEach.call(bandTargets, function (el) { bandObserver.observe(el); });
  }

  /* Links exist at first paint. A narrow reading line also works for very tall sections. */
  var tabs = document.querySelector('.section-tabs');
  if (tabs && window.IntersectionObserver) {
    var tabLinks = Array.prototype.slice.call(tabs.querySelectorAll('a'));
    var tabRow = tabs.querySelector('.section-tabs-row');
    var tabObserver;
    function watchTabs() {
      if (tabObserver) { tabObserver.disconnect(); }
      var bar = document.querySelector('.bar');
      var top = (bar ? bar.getBoundingClientRect().height : 0) + tabs.getBoundingClientRect().height;
      top = Math.min(top, window.innerHeight - 2);
      tabObserver = new window.IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) { return; }
          tabLinks.forEach(function (link) {
            if (link.getAttribute('href') === '#' + entry.target.id) {
              link.setAttribute('aria-current', 'location');
              if (tabRow) {
                var item = link.getBoundingClientRect(), row = tabRow.getBoundingClientRect();
                if (item.left < row.left) { tabRow.scrollLeft += item.left - row.left; }
                else if (item.right > row.right) { tabRow.scrollLeft += Math.min(item.left - row.left, item.right - row.right); }
              }
            }
            else { link.removeAttribute('aria-current'); }
          });
        });
      }, { rootMargin: '-' + top + 'px 0px -' + Math.max(0, window.innerHeight - top - 1) + 'px 0px', threshold: 0 });
      tabLinks.forEach(function (link) {
        var section = document.getElementById(link.getAttribute('href').slice(1));
        if (section) { tabObserver.observe(section); }
      });
    }
    watchTabs();
    window.addEventListener('resize', watchTabs);
  }

  /* 3. the calculator as a dashboard (D-20261202-12): each lever is a slider and a box for the exact number, kept
        in step; two dials, a colour bar and the totals follow. The arithmetic is the same as before:
        hours a year = people x hours a week x 48 weeks x share returned; a month is a twelfth of that. */
  var calcBox = document.querySelector('.calc');
  if (calcBox) {
    var locale = document.documentElement.lang === 'en' ? 'en-US' : 'es-MX';
    var currency = calcBox.getAttribute('data-cur') || 'MXN';
    // Illustrative planning rate, not a live quote. Keep the assumptions beside both content/caio.md calculators in sync.
    var mxnPerUsd = 20;
    var ofWord = calcBox.getAttribute('data-of') || '';
    var money = function () { return new Intl.NumberFormat(locale, { style: 'currency', currency: currency, maximumFractionDigits: 0 }); };
    var fmtMoney = money();
    var num = new Intl.NumberFormat(locale, { maximumFractionDigits: 0 });
    var val = function (id) {
      var el = document.getElementById(id);
      var x = el ? parseFloat(el.value) : NaN;
      return isFinite(x) && x > 0 ? x : 0;
    };
    var pct = function (id) { return val(id) / 100; };
    var round100 = function (x) { return Math.round(x / 100) * 100; };
    var put = function (id, text) { var el = document.getElementById(id); if (el) { el.textContent = text; } };
    var counts = {};
    var count = function (id, value, format) {
      var digits = document.getElementById(id);
      if (!digits) { return; }
      var finalValue = document.getElementById('final-' + id);
      var text = format(value);
      if (finalValue && finalValue.textContent !== text) { finalValue.textContent = text; }
      var state = counts[id];
      if (state && state.target === value && state.text === text) { return; }
      if (state && state.frame) { window.cancelAnimationFrame(state.frame); }
      var old = state ? state.value : value;
      state = counts[id] = { value: old, target: value, text: text, frame: 0 };
      function finish() { state.value = value; state.frame = 0; digits.textContent = text; }
      state.finish = finish;
      if (!canMove() || !finalValue || old === value) { finish(); return; }
      var start;
      function step(now) {
        if (start === undefined) { start = now; }
        var progress = Math.min(1, (now - start) / 600);
        state.value = old + (value - old) * (1 - Math.pow(1 - progress, 3));
        digits.textContent = format(state.value);
        if (progress < 1) { state.frame = window.requestAnimationFrame(step); }
        else { finish(); }
      }
      state.frame = window.requestAnimationFrame(step);
    };
    finishCounts = function () {
      Object.keys(counts).forEach(function (id) {
        if (counts[id].frame) { window.cancelAnimationFrame(counts[id].frame); }
        counts[id].finish();
      });
    };
    window.addEventListener('beforeprint', finishCounts);
    var hoursText = function (value) { return num.format(Math.round(value)) + ' h'; };
    var moneyText = function (value) { return fmtMoney.format(Math.round(value)); };
    var fill = function (slider) {
      var lo = parseFloat(slider.min) || 0, hi = parseFloat(slider.max) || 100, v = parseFloat(slider.value) || 0;
      slider.style.setProperty('--p', (hi > lo ? Math.max(0, Math.min(1, (v - lo) / (hi - lo))) * 100 : 0) + '%');
    };
    var dial = function (gid, share) {
      var arc = calcBox.querySelector('#g-' + gid + ' .arc');
      if (arc) { arc.setAttribute('stroke-dasharray', (Math.max(0, Math.min(1, share)) * 100).toFixed(2) + ' 100'); }
    };
    var validate = function (input) {
      var valid = input.validity.valid;
      input.setAttribute('aria-invalid', String(!valid));
      document.getElementById('e-' + input.id).textContent = valid ? '' : input.validationMessage;
      return valid;
    };
    var calc = function () {
      var valid = true;
      Array.prototype.forEach.call(calcBox.querySelectorAll('.num'), function (input) {
        if (!validate(input)) { valid = false; }
      });
      calcBox.querySelector('.dash-out').hidden = !valid;
      if (!valid) { return; }
      var team = val('f-personas') * val('f-horas') * 4;          // the process's hours a month (4 weeks)
      var horasAnio = val('f-personas') * val('f-horas') * 48 * pct('f-parte');
      var horas = horasAnio / 12;
      var valor = horas * val('f-costo');
      var errores = val('f-errores') * val('f-costoerror') * pct('f-evitados');
      var mes = valor + errores;
      count('r-horas', Math.round(horas), hoursText);
      put('d-horas', ofWord ? ofWord + ' ' + num.format(Math.round(team)) + ' h' : '');
      count('r-valor', round100(valor), moneyText);
      count('r-errores', round100(errores), moneyText);
      count('r-errores2', round100(errores), moneyText);
      put('d-errores', ofWord ? num.format(Math.round(val('f-errores') * pct('f-evitados'))) + ' ' + ofWord + ' ' + num.format(val('f-errores')) : '');
      count('r-horasanio', Math.round(horasAnio), hoursText);
      count('r-semanas', Math.round(horasAnio / 40), function (value) {
        return (calcBox.getAttribute('data-weeks') || '').replace('{n}', num.format(Math.round(value)));
      });
      count('r-mes', round100(mes), moneyText);
      count('r-anio', round100(mes * 12), moneyText);
      dial('horas', pct('f-parte'));
      dial('errores', pct('f-evitados'));
      var a = mes > 0 ? valor / mes * 100 : 0;
      calcBox.style.setProperty('--share-a', a.toFixed(2) + '%');
      calcBox.style.setProperty('--share-b', (mes > 0 ? 100 - a : 0).toFixed(2) + '%');
    };
    calcBox.addEventListener('input', function (e) {
      var t = e.target;
      if (!t || !t.matches('input')) { return; }
      if (t.classList.contains('slider')) {
        var box = document.getElementById('f-' + t.id.slice(2));
        if (box) { box.value = t.value; }
        fill(t);
      } else if (t.classList.contains('num')) {
        var slider = document.getElementById('s-' + t.id.slice(2));
        var x = parseFloat(t.value);
        if (slider && validate(t) && isFinite(x)) {
          if (!t.hasAttribute('max') && x > parseFloat(slider.max)) { slider.max = String(x); }
          if (x < parseFloat(slider.min)) { slider.min = String(x); }
          slider.value = String(x);
          fill(slider);
        }
      }
      if (t.type !== 'radio') { calc(); }
    });
    calcBox.addEventListener('change', function (e) {
      var t = e.target;
      if (t && t.type === 'radio' && t.checked) {
        if (t.value !== currency) {
          var factor = t.value === 'USD' ? 1 / mxnPerUsd : mxnPerUsd;
          ['costo', 'costoerror'].forEach(function (id) {
            ['f-', 's-'].forEach(function (prefix) {
              var input = document.getElementById(prefix + id);
              if (!input) { return; }
              var value = input.value;
              ['min', 'max', 'step'].forEach(function (attr) {
                if (input.hasAttribute(attr) && input.getAttribute(attr) !== 'any') {
                  input.setAttribute(attr, String(Number((parseFloat(input.getAttribute(attr)) * factor).toFixed(8))));
                }
              });
              input.value = value === '' ? '' : String(Number((parseFloat(value) * factor).toFixed(8)));
              if (prefix === 's-') { fill(input); }
            });
          });
        }
        currency = t.value;
        fmtMoney = money();
        calcBox.setAttribute('data-cur', currency);
        Array.prototype.forEach.call(calcBox.querySelectorAll('.cur'), function (c) { c.textContent = currency; });
        calc();
      }
    });
    Array.prototype.forEach.call(calcBox.querySelectorAll('.slider'), fill);
    calc();
    // The server-rendered example remains read-only if any initialization step above fails.
    Array.prototype.forEach.call(calcBox.querySelectorAll('input'), function (input) { input.disabled = false; });
    Array.prototype.forEach.call(calcBox.querySelectorAll('.calc-edit-hint'), function (hint) { hint.hidden = false; });
  }
})();
