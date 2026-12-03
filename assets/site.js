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

  /* 3. The sample-company dashboard. The build supplies all assumptions and the default totals. */
  var calcBox = document.querySelector('.calc');
  if (calcBox) {
    var locale = document.documentElement.lang === 'en' ? 'en-US' : 'es-MX';
    var currency = calcBox.getAttribute('data-cur') || 'MXN';
    var model = JSON.parse(calcBox.getAttribute('data-model'));
    var mxnPerUsd = model.rate; // Banxico FIX average, November 2026; no live quote.
    var segment = document.getElementById('company-segment');
    var people = [], costs = [];
    var num = new Intl.NumberFormat(locale, { maximumFractionDigits: 0 });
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
    var moneyText = function (value) { return currency + '\u00a0' + num.format(Math.round(value)); };
    var converted = function (mxn) { return currency === 'USD' ? mxn / mxnPerUsd : mxn; };
    var rememberCost = function (i) {
      document.getElementById('f-cost-mxn-' + i).value = String(costs[i]);
    };
    var showCost = function (input, i) {
      input.value = converted(costs[i]).toFixed(currency === 'USD' ? 2 : 0);
      rememberCost(i);
    };
    var dial = function (id, share) {
      var arc = calcBox.querySelector('#g-' + id + ' .arc');
      if (arc) { arc.setAttribute('stroke-dasharray', (Math.max(0, Math.min(1, share)) * 100).toFixed(2) + ' 100'); }
    };
    var validate = function (input) {
      var valid = input.validity.valid && input.value !== '' && isFinite(Number(input.value));
      input.setAttribute('aria-invalid', String(!valid));
      put('e-' + input.id, valid ? '' : input.validationMessage);
      return valid;
    };
    var sample = function () {
      var company = model.companies[segment.value];
      put('company-sample', model.sample.replace('{staff}', num.format(company.staff))
        .replace('{sales}', model.sales[segment.value])
        .replace('{frontline}', num.format(company.frontline)) + (segment.value === 'micro' ? ' ' + model.microLimit : ''));
      document.getElementById('mid-definition').hidden = segment.value !== 'mid';
    };
    var calc = function () {
      var valid = true, team = 0, technicalHours = 0, technicalValue = 0, savedHours = 0, savedValue = 0;
      model.departments.forEach(function (department, i) {
        var peopleInput = document.getElementById('f-people-' + i);
        var cost = document.getElementById('f-cost-' + i);
        var peopleValid = validate(peopleInput), costValid = validate(cost);
        if (!peopleValid || !costValid) {
          valid = false;
          put('row-repetitive-' + i, '—');
          put('row-saved-' + i, '—');
          return;
        }
        var hours = people[i] * model.hours;
        var repetitive = hours * department[1], saved = hours * department[2];
        var hourly = converted(costs[i]);
        team += hours;
        technicalHours += repetitive;
        technicalValue += repetitive * hourly;
        savedHours += saved;
        savedValue += saved * hourly;
        put('row-repetitive-' + i, hoursText(repetitive));
        put('row-saved-' + i, hoursText(saved));
      });
      calcBox.querySelector('.dash-out').hidden = !valid;
      if (!valid) { finishCounts(); return; }
      count('r-technicalHours', technicalHours, hoursText);
      count('r-technicalValue', technicalValue, moneyText);
      count('r-savedHours', savedHours, hoursText);
      count('r-savedValue', savedValue, moneyText);
      count('r-annualValue', savedValue * 12, moneyText);
      dial('technicalHours', team > 0 ? technicalHours / team : 0);
      dial('savedHours', team > 0 ? savedHours / team : 0);
    };
    calcBox.addEventListener('input', function (e) {
      var t = e.target;
      if (!t || !t.classList.contains('num')) { return; }
      if (t.classList.contains('cost-input') && validate(t)) {
        var index = Number(t.id.slice('f-cost-'.length));
        costs[index] = Number(t.value) * (currency === 'USD' ? mxnPerUsd : 1);
        rememberCost(index);
      } else if (t.classList.contains('people-input')) {
        people[Number(t.id.slice('f-people-'.length))] = Number(t.value);
      }
      calc();
    });
    calcBox.addEventListener('change', function (e) {
      var t = e.target;
      if (t === segment) {
        var company = model.companies[segment.value];
        people = company.people.slice();
        costs = company.costs.slice();
        model.departments.forEach(function (department, i) {
          document.getElementById('f-people-' + i).value = String(company.people[i]);
          showCost(document.getElementById('f-cost-' + i), i);
        });
        sample();
        calc();
      } else if (t && t.type === 'radio' && t.name === 'moneda' && t.checked) {
        finishCounts();
        currency = t.value;
        calcBox.setAttribute('data-cur', currency);
        model.departments.forEach(function (department, i) {
          var input = document.getElementById('f-cost-' + i);
          if (validate(input)) { showCost(input, i); }
        });
        Array.prototype.forEach.call(calcBox.querySelectorAll('.cur'), function (c) { c.textContent = currency; });
        sample();
        calc();
      }
    });
    var restore = function () {
      Array.prototype.forEach.call(calcBox.querySelectorAll('input[name="moneda"]'), function (radio) {
        if (radio.checked) { currency = radio.value; }
      });
      calcBox.setAttribute('data-cur', currency);
      model.departments.forEach(function (department, i) {
        people[i] = Number(document.getElementById('f-people-' + i).value);
        var input = document.getElementById('f-cost-' + i);
        if (!validate(input)) { return; }
        var canonical = document.getElementById('f-cost-mxn-' + i).value;
        var mxn = Number(canonical);
        // Restored controls preserve precision even in a fresh JavaScript context.
        if (canonical !== '' && isFinite(mxn) && mxn >= 0 &&
            Number(input.value) === Number(converted(mxn).toFixed(currency === 'USD' ? 2 : 0))) {
          costs[i] = mxn;
        } else {
          costs[i] = Number(input.value) * (currency === 'USD' ? mxnPerUsd : 1);
        }
        rememberCost(i);
      });
      Array.prototype.forEach.call(calcBox.querySelectorAll('.cur'), function (c) { c.textContent = currency; });
      sample();
      calc();
      finishCounts();
    };
    // Keep the built example read-only if initialization fails.
    Array.prototype.forEach.call(calcBox.querySelectorAll('input, select'), function (input) { input.disabled = false; });
    restore();
    window.addEventListener('load', restore);
    window.addEventListener('pageshow', restore);

    var sourcesId = locale === 'en-US' ? 'sources' : 'fuentes';
    var sources = document.getElementById(sourcesId);
    if (sources) {
      var openSources = function () {
        sources.open = true;
        sources.querySelector('summary').focus();
      };
      var followSourcesHash = function () {
        if (window.location.hash === '#' + sourcesId) { openSources(); }
      };
      Array.prototype.forEach.call(document.querySelectorAll('a[href="#' + sourcesId + '"]'), function (link) {
        link.addEventListener('click', function (event) {
          event.preventDefault();
          window.location.hash = '#' + sourcesId;
          openSources();
        });
      });
      window.addEventListener('hashchange', followSourcesHash);
      window.addEventListener('pageshow', followSourcesHash);
      followSourcesHash();
    }
  }
})();
