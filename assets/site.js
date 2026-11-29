/* Ophiasoul site script. Three small jobs, all bound with addEventListener (no inline handlers):
   1. the header counter and the segmented progress rule follow the section on screen;
   2. printing opens every collapsed section, then closes them again;
   3. the returned-hours calculator, which works in the browser and sends nothing. */
(function () {
  'use strict';

  /* 1. counter and progress */
  var slides = Array.prototype.slice.call(document.querySelectorAll('[data-slide]'));
  var segments = Array.prototype.slice.call(document.querySelectorAll('.progress i'));
  var counter = document.querySelector('.counter');
  var bar = document.querySelector('.bar');
  var current = -1;
  var queued = false;

  function two(n) { return (n < 10 ? '0' : '') + n; }

  function follow() {
    queued = false;
    if (!slides.length) { return; }
    var line = (bar ? bar.offsetHeight : 0) + window.innerHeight * 0.35;
    var index = 0;
    for (var i = 0; i < slides.length; i++) {
      if (slides[i].getBoundingClientRect().top <= line) { index = i; }
    }
    var doc = document.documentElement;
    if (window.innerHeight + window.scrollY >= doc.scrollHeight - 2) { index = slides.length - 1; }
    if (index === current) { return; }
    current = index;
    if (counter) { counter.textContent = two(index + 1) + ' / ' + two(slides.length); }
    for (var s = 0; s < segments.length; s++) {
      segments[s].classList.toggle('on', s <= index);
    }
    /* drawn as the memory path, the line runs in the accent up to the current node */
    var rule = segments.length ? segments[0].parentNode : null;
    if (rule && segments.length > 1) {
      rule.style.setProperty('--done-n', (index / (segments.length - 1)).toFixed(4));
    }
  }
  function queue() {
    if (queued) { return; }
    queued = true;
    window.requestAnimationFrame(follow);
  }
  window.addEventListener('scroll', queue, { passive: true });
  window.addEventListener('resize', queue);
  follow();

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

  /* 3. calculator */
  var calcBox = document.querySelector('.calc');
  if (calcBox) {
    var mxn = new Intl.NumberFormat('es-MX', { style: 'currency', currency: 'MXN', maximumFractionDigits: 0 });
    var num = new Intl.NumberFormat('es-MX', { maximumFractionDigits: 0 });
    var val = function (id) {
      var el = document.getElementById(id);
      var x = el ? parseFloat(el.value) : NaN;
      return isFinite(x) && x > 0 ? x : 0;
    };
    var pct = function (id) { return Math.min(val(id), 100) / 100; };
    var round100 = function (x) { return Math.round(x / 100) * 100; };
    var put = function (id, text) { var el = document.getElementById(id); if (el) { el.textContent = text; } };
    var calc = function () {
      var horasAnio = val('f-personas') * val('f-horas') * 48 * pct('f-parte');
      var horas = horasAnio / 12;
      var valor = horas * val('f-costo');
      var errores = val('f-errores') * val('f-costoerror') * pct('f-evitados');
      var mes = valor + errores;
      put('r-horas', num.format(Math.round(horas)) + ' h');
      put('r-valor', mxn.format(round100(valor)));
      put('r-errores', mxn.format(round100(errores)));
      put('r-horasanio', num.format(Math.round(horasAnio)) + ' h');
      put('r-semanas', (calcBox.getAttribute('data-weeks') || '').replace('{n}', num.format(Math.round(horasAnio / 40))));
      put('r-mes', mxn.format(round100(mes)));
      put('r-anio', mxn.format(round100(mes * 12)));
    };
    calcBox.addEventListener('input', function (e) {
      if (e.target && e.target.matches('input')) { calc(); }
    });
    calc();
  }
})();
