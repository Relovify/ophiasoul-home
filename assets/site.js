/* Ophiasoul site script. Three small jobs, all bound with addEventListener (no inline handlers):
   1. the header shows from the second screen on (the progress is drawn per screen, from the memory graph);
   2. printing opens every collapsed section, then closes them again;
   3. the returned-hours calculator, a dashboard that works in the browser and sends nothing. */
(function () {
  'use strict';

  /* 1. the header shows from the second screen on (D-20261202-01): after one screen of scrolling, or once the first
        section's bottom passes mid-screen, whichever comes first (a tall first section on a phone must not hide it
        for long) */
  var first = document.querySelector('[data-slide]');
  var root = document.documentElement;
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
      put('r-horas', num.format(Math.round(horas)) + ' h');
      put('d-horas', ofWord ? ofWord + ' ' + num.format(Math.round(team)) + ' h' : '');
      put('r-valor', fmtMoney.format(round100(valor)));
      put('r-errores', fmtMoney.format(round100(errores)));
      put('r-errores2', fmtMoney.format(round100(errores)));
      put('d-errores', ofWord ? num.format(Math.round(val('f-errores') * pct('f-evitados'))) + ' ' + ofWord + ' ' + num.format(val('f-errores')) : '');
      put('r-horasanio', num.format(Math.round(horasAnio)) + ' h');
      put('r-semanas', (calcBox.getAttribute('data-weeks') || '').replace('{n}', num.format(Math.round(horasAnio / 40))));
      put('r-mes', fmtMoney.format(round100(mes)));
      put('r-anio', fmtMoney.format(round100(mes * 12)));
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
