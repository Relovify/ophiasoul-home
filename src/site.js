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

  Array.prototype.forEach.call(document.querySelectorAll('.section-tabs-row'), function (row) {
    function fadeEdges() {
      row.style.setProperty('--fade-left', row.scrollLeft > 1 ? '24px' : '0px');
      row.style.setProperty('--fade-right', row.scrollLeft + row.clientWidth < row.scrollWidth - 1 ? '24px' : '0px');
    }
    row.addEventListener('scroll', fadeEdges, { passive: true });
    window.addEventListener('resize', fadeEdges);
    fadeEdges();
  });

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
    var english = document.documentElement.lang === 'en';
    var model = JSON.parse(calcBox.getAttribute('data-model'));
    var locale = model.locale;
    var currency = model.currency;
    var radios = Array.prototype.slice.call(calcBox.querySelectorAll('input[name="company-segment"]'));
    var segment = 'mid', people = [], costs = [], included = [];
    var num = new Intl.NumberFormat(locale, { maximumFractionDigits: 0 });
    var decimals = new Intl.NumberFormat(locale, { maximumFractionDigits: 2 });
    var money = new Intl.NumberFormat(locale, { style: 'currency', currency: currency, currencyDisplay: 'narrowSymbol', maximumFractionDigits: 0 });
    var hourlyMoney = new Intl.NumberFormat(locale, { style: 'currency', currency: currency, currencyDisplay: 'narrowSymbol', minimumFractionDigits: 0, maximumFractionDigits: 0 });
    var el = function (id) { return document.getElementById(id); };
    var put = function (id, text) { if (el(id).textContent !== text) { el(id).textContent = text; } };
    var hoursText = function (value) { return num.format(value) + ' h'; };
    var exactWhole = function (value) { return Math.round(Number(value.toFixed(2))); };
    var headline = function (value, monetary) {
      var exact = exactWhole(value);
      var unit = Math.pow(10, Math.max(0, String(Math.abs(exact)).length - 2));
      var rounded = Math.round(exact / unit) * unit;
      if (!monetary) { return num.format(rounded) + ' h'; }
      var scale = rounded >= 1000000 ? 1000000 : rounded >= 1000 ? 1000 : 1;
      var suffix = english ? (scale === 1000000 ? 'M' : scale === 1000 ? 'K' : '') :
        (scale === 1000000 ? (rounded === 1000000 ? ' millón' : ' millones') : scale === 1000 ? ' mil' : '');
      return currency + ' ' + String(rounded / scale) + suffix;
    };
    var figureAttrs = function (value, monetary) {
      var exact = exactWhole(value), display = headline(value, monetary);
      var label = (english ? 'about ' : 'aproximadamente ') + display + (english ? '; exact: ' : '; exacto: ') +
        num.format(exact) + (monetary ? ' ' + currency : ' h');
      return { 'data-exact': String(exact), 'aria-label': label };
    };
    var putFigure = function (id, value, monetary) {
      put(id, headline(value, monetary));
      var attrs = figureAttrs(value, monetary);
      Object.keys(attrs).forEach(function (key) { el(id).setAttribute(key, attrs[key]); });
    };
    var figure = function (value, monetary) {
      var attrs = figureAttrs(value, monetary);
      return '<span data-exact="' + attrs['data-exact'] + '" aria-label="' + attrs['aria-label'] + '">' + headline(value, monetary) + '</span>';
    };
    var pathHorizon = 24, pathMonth = 12, pathTotals;
    var pathValue = function (month, realistic, ceiling) {
      if (month <= 12) {
        var t = month / 12;
        return realistic * (1 - (1 - t) * (1 - t));
      }
      var u = (month - 12) / (pathHorizon - 12);
      return realistic + (ceiling - realistic) * (3 * u * u - 2 * u * u * u);
    };
    var pathX = function (month) { return 10 + 220 * month / pathHorizon; };
    var pathY = function (value) { return 140 - 120 * value / Math.max(pathTotals.technicalHours, 1); };
    var pathTemplate = function (template, values) {
      return template.replace(/\{(\w+)\}/g, function (match, key) { return values[key]; });
    };
    var pathReadout = function (month) {
      pathMonth = Math.max(0, Math.min(pathHorizon, Math.round(month)));
      var hours = pathValue(pathMonth, pathTotals.savedHours, pathTotals.technicalHours);
      var value = pathValue(pathMonth, pathTotals.savedValue, pathTotals.technicalValue);
      var template = model.pathReadout.replace('{hours} h', '{hours}').replace('{value} ' + currency, '{value}');
      el('path-readout').innerHTML = pathTemplate(template, { month: pathMonth, hours: figure(hours), value: figure(value, true) });
      el('path-marker').style.left = String(pathX(pathMonth) / 240 * 100) + '%';
      el('path-marker').style.top = String(pathY(hours) / 160 * 100) + '%';
    };
    var pathLabelSpacing = function () {
      if (!pathTotals) { return; }
      var distance = Math.abs(pathY(pathTotals.savedHours) - pathY(pathTotals.technicalHours));
      el('path-plot').classList.toggle('path-labels-close', distance / 160 * el('path-plot').getBoundingClientRect().height < 14);
    };
    var drawPath = function (totals) {
      pathTotals = totals;
      var savedY = pathY(totals.savedHours), ceilingY = pathY(totals.technicalHours);
      var curve = 'M10,140 Q' + pathX(6).toFixed(2) + ',' + savedY.toFixed(2) + ' ' + pathX(12).toFixed(2) + ',' + savedY.toFixed(2) +
        ' C' + pathX(12 + (pathHorizon - 12) / 3).toFixed(2) + ',' + savedY.toFixed(2) + ' ' +
        pathX(12 + 2 * (pathHorizon - 12) / 3).toFixed(2) + ',' + ceilingY.toFixed(2) + ' 230,' + ceilingY.toFixed(2);
      el('path-curve').setAttribute('d', curve);
      el('path-area').setAttribute('d', curve + ' L230,140 Z');
      [['realistic', savedY, totals.savedHours, model.pathRealisticLabel], ['ceiling', ceilingY, totals.technicalHours, model.pathCeilingLabel]].forEach(function (level) {
        el('path-' + level[0] + '-line').setAttribute('y1', level[1].toFixed(2));
        el('path-' + level[0] + '-line').setAttribute('y2', level[1].toFixed(2));
        el('path-' + level[0] + '-label').style.top = String(level[1] / 160 * 100) + '%';
        putFigure('path-' + level[0] + '-value', level[2]);
      });
      var description = pathTemplate(model.pathDescription, {
        savedHours: num.format(totals.savedHours), savedValue: money.format(totals.savedValue),
        technicalHours: num.format(totals.technicalHours), technicalValue: money.format(totals.technicalValue), horizon: pathHorizon,
      });
      var ticks = '', rows = '', markers = '', milestones = '';
      for (var month = 0; month <= pathHorizon; month += 6) {
        ticks += '<span style="left:' + (pathX(month) / 240 * 100).toFixed(2) + '%">' + month + '</span>';
        if (month) {
          var milestoneHours = pathValue(month, totals.savedHours, totals.technicalHours);
          var milestoneValue = pathValue(month, totals.savedValue, totals.technicalValue);
          markers += '<span class="path-marker path-milestone-marker" data-month="' + month + '" aria-hidden="true" style="left:' +
            (pathX(month) / 240 * 100).toFixed(2) + '%;top:' + (pathY(milestoneHours) / 160 * 100).toFixed(2) + '%"></span>';
          milestones += '<div class="path-milestone" data-month="' + month + '"><span>' + (english ? 'Month' : 'Mes') + ' ' + month + '</span>' +
            figure(milestoneHours) + figure(milestoneValue, true) + '</div>';
          description += ' ' + (english ? 'Month' : 'Mes') + ' ' + month + ': ' + num.format(exactWhole(milestoneHours)) + ' h; ' + num.format(exactWhole(milestoneValue)) + ' ' + currency + '.';
        }
        rows += '<tr data-month="' + month + '"><th scope="row">' + month + '</th><td>' +
          num.format(exactWhole(pathValue(month, totals.savedHours, totals.technicalHours))) + '</td><td>' +
          money.format(exactWhole(pathValue(month, totals.savedValue, totals.technicalValue))) + '</td></tr>';
      }
      if (el('path-ticks').innerHTML !== ticks) { el('path-ticks').innerHTML = ticks; }
      if (el('path-table-body').innerHTML !== rows) { el('path-table-body').innerHTML = rows; }
      el('path-milestone-markers').innerHTML = markers;
      el('path-milestones').innerHTML = milestones;
      put('path-description', description);
      pathLabelSpacing();
      pathReadout(pathMonth);
    };
    var pathPointer = function (event) {
      var rect = el('path-plot').getBoundingClientRect();
      if (rect.width) { pathReadout(((event.clientX - rect.left) / rect.width * 240 - 10) / 220 * pathHorizon); }
    };
    el('path-chart').addEventListener('pointermove', pathPointer);
    el('path-chart').addEventListener('pointerdown', pathPointer);
    window.addEventListener('resize', pathLabelSpacing);
    var sample = function () {
      var company = model.companies[segment];
      var selected = model.segments.filter(function (size) { return size.key === segment; })[0];
      put('selected-company-name', selected.label);
      selected.tokens.forEach(function (token) { put('selected-company-' + token.icon, token.text); });
      put('company-sample', model.sampleLine.replace('{staff}', num.format(company.staff))
        .replace('{sales}', company.salesText)
        .replace('{frontline}', num.format(company.frontline)));
      put('sample-staff', num.format(company.staff));
      put('sample-sales', company.salesText);
      put('sample-frontline', num.format(company.frontline) + (english ? ' front line, excluded from the calculation' : ' de primera línea, fuera del cálculo'));
      el('micro-limit').hidden = segment !== 'micro';
    };
    var bounds = function (i) {
      var company = model.companies[segment], cost = el('f-cost-' + i);
      el('f-people-' + i).max = Math.max.apply(null, company.people) * 3;
      cost.min = Math.min.apply(null, company.costPerHour) * 0.25;
      cost.max = Math.max.apply(null, company.costPerHour) * 3;
      ['people', 'cost'].forEach(function (name) {
        var range = el('f-' + name + '-' + i), field = el('value-f-' + name + '-' + i);
        field.min = name === 'cost' ? String(Math.ceil(Number(range.min))) : range.min;
        field.max = name === 'cost' ? String(Math.floor(Number(range.max))) : range.max;
      });
    };
    var readControls = function () {
      radios.forEach(function (radio) { if (radio.checked) { segment = radio.value; } });
      pathHorizon = el('path-horizon-18').checked ? 18 : 24;
      model.departments.forEach(function (department, i) {
        bounds(i);
        var cost = el('f-cost-' + i);
        people[i] = Number(el('f-people-' + i).value);
        // The range can start between steps. Keep its exact dataset default until the visitor moves it.
        costs[i] = Number(cost.value) === Number(cost.getAttribute('data-display'))
          ? Number(cost.getAttribute('data-cost')) : Number(cost.value);
        cost.setAttribute('data-cost', costs[i]);
        cost.setAttribute('data-display', cost.value);
        included[i] = el('include-' + i).checked;
      });
    };
    var bubble = function (name, i) {
      var input = el('f-' + name + '-' + i), isCost = name === 'cost';
      var text = isCost ? hourlyMoney.format(costs[i]) : decimals.format(people[i]);
      var field = el('value-f-' + name + '-' + i);
      if (document.activeElement !== field && field.getAttribute('data-draft') !== 'true') {
        var value = String(isCost ? Math.round(costs[i]) : people[i]);
        if (field.value !== value) { field.value = value; }
      }
      field.disabled = !included[i];
      input.setAttribute('aria-valuetext', text + ' ' + (isCost ? currency + ' ' + model.costUnit : model.peopleUnit));
      var progress = (Number(input.value) - Number(input.min)) / (Number(input.max) - Number(input.min));
      input.style.setProperty('--p', String(Math.max(0, Math.min(1, progress)) * 100) + '%');
      input.disabled = !included[i];
    };
    var statusTimer;
    var calc = function () {
      var team = 0, totals = { technicalHours: 0, technicalValue: 0, savedHours: 0, savedValue: 0, annualValue: 0 };
      var rows = [];
      model.departments.forEach(function (department, i) {
        var hours = included[i] ? people[i] * model.hoursPerMonth : 0;
        var row = { repetitive: hours * department.automationScore, saved: hours * department.firstYearRate };
        row.technicalValue = row.repetitive * costs[i];
        row.savedValue = row.saved * costs[i];
        rows.push(row);
        team += hours;
        totals.technicalHours += row.repetitive;
        totals.technicalValue += row.technicalValue;
        totals.savedHours += row.saved;
        totals.savedValue += row.savedValue;
        put('row-repetitive-' + i, hoursText(row.repetitive));
        put('row-saved-' + i, hoursText(row.saved));
        put('row-money-' + i, money.format(row.savedValue));
        put('share-money-' + i, money.format(row.savedValue));
        Object.keys(row).forEach(function (key) {
          put('exact-' + key + '-' + i, key === 'saved' || key === 'repetitive' ? hoursText(row[key]) : money.format(row[key]) + ' ' + currency);
        });
        el('department-' + i).classList.toggle('is-excluded', !included[i]);
        el('include-' + i).setAttribute('aria-checked', String(included[i]));
        el('share-' + i).hidden = !included[i];
        bubble('people', i);
        bubble('cost', i);
        [-0.5, 0.5].forEach(function (delta) {
          var button = calcBox.querySelector('button[data-index="' + i + '"][data-delta="' + delta + '"]');
          button.disabled = !included[i] || (delta < 0 ? people[i] <= 0 : people[i] >= Number(el('f-people-' + i).max));
        });
      });
      totals.annualValue = totals.savedValue * 12;
      Object.keys(totals).forEach(function (key) {
        var isHours = key === 'technicalHours' || key === 'savedHours';
        putFigure('r-' + key, totals[key], !isHours);
        put('exact-total-' + key, isHours ? hoursText(totals[key]) : money.format(totals[key]) + ' ' + currency);
      });
      putFigure('summary-money', totals.savedValue, true);
      putFigure('summary-hours', totals.savedHours);
      rows.forEach(function (row, i) {
        el('share-bar-' + i).style.width = String(totals.savedValue > 0 ? row.savedValue / totals.savedValue * 100 : 0) + '%';
      });
      el('technical-meter').max = team || 1;
      el('technical-meter').value = totals.technicalHours;
      put('team-hours', hoursText(team));
      el('calculator-empty').hidden = team > 0;
      el('calculator-path').hidden = team === 0;
      drawPath(totals);
      sample();
      window.clearTimeout(statusTimer);
      statusTimer = window.setTimeout(function () {
        var status = team === 0 ? el('calculator-empty').textContent :
          model.pathRealisticLabel + ': ' + money.format(totals.savedValue) + ' ' + currency + ', ' +
          hoursText(totals.savedHours) + '; ' + (english ? 'Annualized value at month 12, ' : 'Valor anualizado al mes 12, ') +
          currency + ': ' + money.format(totals.annualValue);
        put('calculator-status', status);
      }, 500);
    };
    var pick = function (value) {
      segment = value;
      var company = model.companies[segment];
      radios.forEach(function (radio) { radio.checked = radio.value === segment; });
      model.departments.forEach(function (department, i) {
        var cost = el('f-cost-' + i);
        cost.step = 'any';
        bounds(i);
        ['people', 'cost'].forEach(function (name) {
          el('value-f-' + name + '-' + i).setAttribute('data-draft', 'false');
          el('value-f-' + name + '-' + i).setAttribute('aria-invalid', 'false');
        });
        el('f-people-' + i).value = String(company.people[i]);
        cost.value = String(company.costPerHour[i]);
        cost.setAttribute('data-cost', company.costPerHour[i]);
        cost.setAttribute('data-display', cost.value);
        el('include-' + i).checked = true;
      });
      readControls();
      calc();
    };
    var moveCost = function (input, value) {
      var step = Number(input.getAttribute('data-step'));
      input.step = 'any';
      input.value = String(value <= Number(input.min) ? Number(input.min) : value >= Number(input.max) ? Number(input.max) :
        Math.max(Number(input.min), Math.min(Number(input.max), Math.round(value / step) * step)));
      // Invalidate the exact default even if an edit lands on its displayed number.
      input.setAttribute('data-cost', Number(input.value));
      input.setAttribute('data-display', input.value);
    };
    var coarsePointer = window.matchMedia('(pointer: coarse)');
    calcBox.querySelectorAll('.slider').forEach(function (slider) {
      var row = slider.parentElement, gesture = null;
      var touchValue = function (x) {
        var box = slider.getBoundingClientRect();
        var fraction = Math.max(0, Math.min(1, (x - box.left - 13) / Math.max(1, box.width - 26)));
        var min = Number(slider.min), max = Number(slider.max);
        var step = Number(slider.getAttribute('data-step') || slider.step);
        var value = min + fraction * (max - min);
        var base = slider.classList.contains('cost-input') ? 0 : min;
        if (step > 0) { value = base + Math.round((value - base) / step) * step; }
        var before = slider.value;
        slider.value = String(Math.max(min, Math.min(max, value)));
        if (slider.value !== before) {
          slider.dispatchEvent(new Event('input', { bubbles: true }));
          gesture.changed = true;
        }
      };
      row.addEventListener('touchstart', function (event) {
        gesture = null;
        if (!coarsePointer.matches || slider.disabled || event.touches.length !== 1 || event.target.closest('button')) { return; }
        var touch = event.touches[0];
        gesture = { id: touch.identifier, x: touch.clientX, y: touch.clientY, intent: '', moved: false, changed: false };
      }, { passive: true });
      row.addEventListener('touchmove', function (event) {
        if (!gesture || event.touches.length !== 1) { return; }
        var touch = event.touches[0];
        if (touch.identifier !== gesture.id) { return; }
        var dx = Math.abs(touch.clientX - gesture.x), dy = Math.abs(touch.clientY - gesture.y);
        if (!gesture.intent && Math.hypot(dx, dy) >= 8) {
          gesture.moved = true;
          gesture.intent = dx > dy ? 'horizontal' : 'vertical';
        }
        if (gesture.intent === 'horizontal') {
          event.preventDefault();
          touchValue(touch.clientX);
        }
      }, { passive: false });
      var finishTouch = function (event) {
        if (!gesture) { return; }
        var touch = Array.from(event.changedTouches).find(function (point) { return point.identifier === gesture.id; });
        if (!touch) { return; }
        if (event.type === 'touchend' && !gesture.moved && Math.hypot(touch.clientX - gesture.x, touch.clientY - gesture.y) < 8) {
          touchValue(touch.clientX);
        }
        if (gesture.changed) { slider.dispatchEvent(new Event('change', { bubbles: true })); }
        gesture = null;
      };
      row.addEventListener('touchend', finishTouch, { passive: true });
      row.addEventListener('touchcancel', finishTouch, { passive: true });
    });
    calcBox.addEventListener('input', function (event) {
      var input = event.target;
      if (input.type === 'number') {
        var range = el(input.getAttribute('data-range'));
        var value = Number(input.value), step = Number(input.getAttribute('data-step'));
        // Keep the last valid value when a field is empty, partial, outside bounds or off step.
        var valid = input.value.trim() !== '' && !input.validity.badInput && isFinite(value) &&
          value >= Number(input.min) && value <= Number(input.max) &&
          Math.abs(value / step - Math.round(value / step)) < 1e-7;
        input.setAttribute('data-draft', String(!valid));
        input.setAttribute('aria-invalid', String(!valid));
        if (!valid) { return; }
        range.step = 'any';
        range.value = String(value);
        if (range.classList.contains('cost-input')) {
          range.setAttribute('data-cost', value);
          range.setAttribute('data-display', range.value);
        }
        readControls();
        calc();
        return;
      }
      if (input.type !== 'range') { return; }
      var field = el('value-' + input.id);
      field.setAttribute('data-draft', 'false');
      field.setAttribute('aria-invalid', 'false');
      if (input.classList.contains('cost-input')) { moveCost(input, Number(input.value)); }
      readControls();
      calc();
    });
    calcBox.addEventListener('change', function (event) {
      var input = event.target;
      if (input.name === 'company-segment' && input.checked) { pick(input.value); }
      else if (input.name === 'path-horizon' && input.checked) { pathHorizon = Number(input.value); drawPath(pathTotals); }
      else if (input.getAttribute('role') === 'switch') { readControls(); calc(); }
    });
    calcBox.addEventListener('click', function (event) {
      var button = event.target;
      if (!button.classList.contains('people-step') || button.disabled) { return; }
      var input = el('f-people-' + button.getAttribute('data-index'));
      el('value-' + input.id).setAttribute('data-draft', 'false');
      el('value-' + input.id).setAttribute('aria-invalid', 'false');
      input.value = String(Math.max(0, Math.min(Number(input.max), Number(input.value) + Number(button.getAttribute('data-delta')))));
      readControls();
      calc();
    });
    calcBox.addEventListener('keydown', function (event) {
      var input = event.target, key = event.key;
      if (input === el('path-chart') && (key === 'ArrowLeft' || key === 'ArrowRight')) {
        event.preventDefault();
        pathReadout(pathMonth + (key === 'ArrowLeft' ? -1 : 1));
      } else if (input.name === 'company-segment' && ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Home', 'End'].indexOf(key) !== -1) {
        event.preventDefault();
        var index = radios.indexOf(input), offset = key === 'ArrowLeft' || key === 'ArrowUp' ? -1 : 1;
        index = key === 'Home' ? 0 : key === 'End' ? radios.length - 1 : (index + offset + radios.length) % radios.length;
        pick(radios[index].value);
        radios[index].focus();
      } else if (input.type === 'range' && input.classList.contains('cost-input') && !input.disabled) {
        var direction = { ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1, PageDown: -10, PageUp: 10 }[key];
        if (direction || key === 'Home' || key === 'End') {
          event.preventDefault();
          var value = key === 'Home' ? Number(input.min) : key === 'End' ? Number(input.max)
            : Number(input.value) + direction * Number(input.getAttribute('data-step'));
          moveCost(input, value);
          el('value-' + input.id).setAttribute('data-draft', 'false');
          el('value-' + input.id).setAttribute('aria-invalid', 'false');
          readControls();
          calc();
        }
      }
    });
    // Build-time results remain readable if initialization fails.
    readControls();
    Array.prototype.forEach.call(calcBox.querySelectorAll('input, button'), function (control) { control.disabled = false; });
    calc();
    el('path-horizon').hidden = false;
    // The fixed bar appears only when the calculator is visible and its results are not.
    if (window.IntersectionObserver) {
      var summaryBar = el('calc-summary'), calculatorVisible = false, resultsVisible = false;
      var narrow = window.matchMedia ? window.matchMedia('(max-width: 959px)') : null;
      var revealFocusedControl = function (control) {
        if (summaryBar.hidden || !control || !calcBox.contains(control) || !control.getBoundingClientRect) { return; }
        var rect = control.getBoundingClientRect(), barTop = summaryBar.getBoundingClientRect().top;
        if (rect.bottom > barTop) { window.scrollBy(0, rect.bottom - barTop + 12); }
      };
      var updateSummary = function () {
        var showing = calculatorVisible && !resultsVisible && !!narrow && narrow.matches;
        summaryBar.hidden = !showing;
        calcBox.classList.toggle('summary-showing', showing);
        if (showing) { revealFocusedControl(document.activeElement); }
      };
      try {
        var summaryObserver = new window.IntersectionObserver(function (entries) {
          entries.forEach(function (entry) {
            if (entry.target === calcBox) { calculatorVisible = entry.isIntersecting; }
            if (entry.target === el('calculator-results')) { resultsVisible = entry.isIntersecting; }
          });
          updateSummary();
        }, { threshold: 0 });
        summaryObserver.observe(calcBox);
        summaryObserver.observe(el('calculator-results'));
        window.addEventListener('resize', updateSummary);
        calcBox.addEventListener('focusin', function (event) {
          revealFocusedControl(event.target);
        });
      } catch (error) { summaryBar.hidden = true; }
    }
    window.addEventListener('pageshow', function (event) {
      if (event.persisted) { readControls(); calc(); }
    });

    var sourcesId = locale === 'en-US' ? 'sources' : 'fuentes';
    var sources = document.getElementById(sourcesId);
    if (sources) {
      var openSources = function () {
        var notes = sources.closest('details.calculator-notes-fold');
        if (notes) { notes.open = true; }
        sources.open = true;
        sources.querySelector('summary').focus({ preventScroll: true });
        sources.scrollIntoView();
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
