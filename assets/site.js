 




(function () {
  'use strict';

   



  var root = document.documentElement;
  function header() {
    var bar = document.querySelector('header.bar');
    var menu = bar && bar.querySelector('details.menu');
    if (!menu) { return; }
    var row = bar.querySelector('.bar-row');
    var summary = menu.querySelector('summary');
    var firstLink = menu.querySelector('.menu-nav a');
    var hero = bar.getAttribute('data-tone') === 'dark' ? document.querySelector('[data-home] .slide.cover') : null;
    var wide = false, need = 0, queued = false;

    function compact() { return !wide && menu.open; }
    function close(focusSummary) {
      menu.open = false;
      if (focusSummary) { summary.focus(); }
    }
     
    function measure() {
      var was = wide, open = menu.open;
      if (!was) { menu.open = true; bar.setAttribute('data-wide', ''); }
      try {
        var total = 0, shown = 0;
        Array.prototype.forEach.call(row.children, function (child) {
          var width = child.getBoundingClientRect().width;
          if (width > 0) { total += width; shown++; }
        });
        var gap = parseFloat(window.getComputedStyle(row).columnGap) || 0;
        need = Math.ceil(total + gap * Math.max(shown - 1, 0));
      } finally {
        if (!was) { bar.removeAttribute('data-wide'); menu.open = open; }
      }
    }
    function setWide(on) {
      if (on === wide) { return; }
      var active = document.activeElement;
      wide = on;
      if (on) {
        menu.open = true;
        bar.setAttribute('data-wide', '');
        if (active === summary && firstLink) { firstLink.focus(); }    
      } else {
        bar.removeAttribute('data-wide');
        if (!menu.contains(active) || active === summary) { menu.open = false; }
      }
    }
    function fit() {
      queued = false;
      measure();
      setWide(need <= row.getBoundingClientRect().width);
      root.style.setProperty('--header-h', bar.getBoundingClientRect().height + 'px');
      tone();
    }
    function tone() {
      if (!hero) { return; }
      bar.setAttribute('data-tone', hero.getBoundingClientRect().bottom > bar.getBoundingClientRect().bottom ? 'dark' : 'light');
    }
    function queue() {
      if (queued) { return; }
      queued = true;
      window.requestAnimationFrame(fit);
    }
    var toneQueued = false;
    window.addEventListener('scroll', function () {
      if (!hero || toneQueued) { return; }
      toneQueued = true;
      window.requestAnimationFrame(function () { toneQueued = false; tone(); });
    }, { passive: true });
    window.addEventListener('resize', queue);
    window.addEventListener('load', queue);
    window.addEventListener('pageshow', queue);
    if (document.fonts && document.fonts.ready) { document.fonts.ready.then(queue); }
    if (window.ResizeObserver) {
      new window.ResizeObserver(function () {
        root.style.setProperty('--header-h', bar.getBoundingClientRect().height + 'px');
      }).observe(bar);
    }

    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && compact()) { close(true); }
    });
    menu.addEventListener('focusout', function (event) {
      if (compact() && event.relatedTarget && !menu.contains(event.relatedTarget)) { close(false); }
    });
    document.addEventListener('pointerdown', function (event) {
      if (compact() && !menu.contains(event.target)) { close(false); }
    });
    menu.querySelector('.menu-panel').addEventListener('click', function (event) {
      var link = event.target.closest ? event.target.closest('a[href]') : null;
      if (!link || event.defaultPrevented || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || link.target) { return; }
      if (wide) { return; }
      menu.open = false;
      var hash = link.getAttribute('href').charAt(0) === '#' ? link.getAttribute('href') : '';
      var target = hash && document.getElementById(hash.slice(1));
      if (!target) { return; }
       
      window.setTimeout(function () {
        var heading = /^H[1-6]$/.test(target.tagName) ? target : target.querySelector('h1, h2, h3');
        var focusable = heading || target;
        if (!focusable.hasAttribute('tabindex')) {
          focusable.setAttribute('tabindex', '-1');
          focusable.addEventListener('blur', function drop() {
            focusable.removeAttribute('tabindex');
            focusable.removeEventListener('blur', drop);
          });
        }
        focusable.focus({ preventScroll: true });
      }, 0);
    });
    fit();
  }
  header();
  root.classList.add('js');

  Array.prototype.forEach.call(document.querySelectorAll('.logo-strip'), function (strip) {
    var row = strip.querySelector('.logo-row');
    function measureLogos() {
      strip.classList.add('logo-ready');
      var width = row.getBoundingClientRect().width;
      if (width > 0) { strip.style.setProperty('--logo-duration', (width / 32) + 's'); strip.classList.add('logo-ready'); }
    }
    var toggle = strip.querySelector('.logo-toggle');
    if (toggle) {
      toggle.addEventListener('click', function () {
        var paused = toggle.getAttribute('aria-pressed') !== 'true';
        toggle.setAttribute('aria-pressed', String(paused));
        strip.classList.toggle('logo-paused', paused);
      });
    }
    var fontsReady = document.fonts ? document.fonts.ready : Promise.resolve();
    measureLogos();
    fontsReady.then(measureLogos);
    window.addEventListener('resize', measureLogos);
     
  });

  var skip = document.querySelector('.skip-link');
  if (skip) {
    skip.addEventListener('click', function () {
      document.getElementById('main-content').focus({ preventScroll: true });
    });
  }

   

  Array.prototype.forEach.call(document.querySelectorAll('.cta-season[data-until]'), function (season) {
    var until = Date.parse(season.getAttribute('data-until') + 'T23:59:59-06:00');
    if (isFinite(until) && Date.now() > until) { season.parentNode.removeChild(season); }
  });

   
  var reopened = [];
  window.addEventListener('beforeprint', function () {
    reopened = Array.prototype.slice.call(document.querySelectorAll('details.fold:not([open])'));
    reopened.forEach(function (d) { d.open = true; });
  });
  window.addEventListener('afterprint', function () {
    reopened.forEach(function (d) { d.open = false; });
    reopened = [];
  });

  var tagButtons = document.querySelectorAll('[data-tag]');
  var tagCopies = document.querySelectorAll('[data-tag-copy]');
  var selectedTag, tagPanel, tagHome, tagSlot;
  var phoneTags = window.matchMedia('(max-width: 619.98px)');
  function placeTagPanel() {
    if (!selectedTag) return;
    var phone = phoneTags.matches;
    if (phone) {
       
      tagSlot.appendChild(tagPanel);
      selectedTag.parentNode.after(tagSlot);
      tagPanel.setAttribute('tabindex', '0');
    } else {
      tagHome.appendChild(tagPanel);
      tagSlot.remove();
      tagPanel.removeAttribute('tabindex');
    }
  }
  function selectTag(button) {
    selectedTag = button;
    Array.prototype.forEach.call(tagButtons, function (tag) {
      var chosen = tag === button;
      tag.setAttribute('aria-pressed', String(chosen));
    });
    Array.prototype.forEach.call(tagCopies, function (copy) {
      copy.hidden = copy.getAttribute('data-tag-copy') !== button.getAttribute('data-tag');
    });
    placeTagPanel();
  }
  if (tagButtons.length) {
    tagPanel = document.getElementById('tagpanel');
    tagHome = tagPanel.parentNode;
    tagSlot = document.createElement('li');
    tagSlot.className = 'tagpanel-slot';
    selectTag(tagButtons[0]);
    phoneTags.addEventListener('change', placeTagPanel);
    Array.prototype.forEach.call(tagButtons, function (button) {
      button.addEventListener('click', function () { selectTag(button); });
    });
  }

  var iconSections = document.querySelectorAll('[data-home] #personas, [data-home] #nosotros, #recorrido, #paquetes, #partida, #direccion, #nombre, [data-home] #preguntas');
  if (iconSections.length && window.IntersectionObserver) {
    var iconObserver = new window.IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('icons-enter');
        iconObserver.unobserve(entry.target);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -32px 0px' });
    Array.prototype.forEach.call(iconSections, function (section) {
      section.classList.add('icons-ready');
      iconObserver.observe(section);
    });
  }
   
  var motionTargets = document.querySelectorAll('.home-phases, .travel-steps, .offer-flow, .technical, .department-shares');
  if (motionTargets.length && window.IntersectionObserver) {
    var motionObserver = new window.IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        entry.target.classList.toggle('motion-active', entry.isIntersecting && !document.hidden);
        if (entry.isIntersecting) entry.target.classList.add('has-entered');
      });
    }, { threshold: 0.15 });
    Array.prototype.forEach.call(motionTargets, function (target) {
      target.classList.add('fill-ready');
      motionObserver.observe(target);
    });
    document.addEventListener('visibilitychange', function () {
      Array.prototype.forEach.call(motionTargets, function (target) {
        var box = target.getBoundingClientRect();
        target.classList.toggle('motion-active', !document.hidden && box.bottom > 0 && box.top < window.innerHeight);
      });
    });
  }
  var deferredGears = document.querySelectorAll('.slide:not(.cover) > .art-gears');
  if (deferredGears.length && window.IntersectionObserver) {
    var gearsObserver = new window.IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.setAttribute('data-gears-ready', '');
        gearsObserver.unobserve(entry.target);
      });
    }, { rootMargin: '300px' });
    Array.prototype.forEach.call(deferredGears, function (gears) { gearsObserver.observe(gears); });
  } else {
    Array.prototype.forEach.call(deferredGears, function (gears) { gears.setAttribute('data-gears-ready', ''); });
  }

   




  var motionKey = 'ophiasoul-motion';
  var motionPaused = false;
  try { motionPaused = window.sessionStorage.getItem(motionKey) === 'paused'; } catch (error) { motionPaused = false; }
  var ambient = [];
  function addAmbient(selector, rank, art) {
    Array.prototype.forEach.call(document.querySelectorAll(selector), function (el) {
      ambient.push({ el: el, rank: rank, art: art, seen: 0, fits: true, lead: rank === 0 });    
    });
  }
  addAmbient('.slide.cover.layered', 0, true);    
  addAmbient('.logo-strip', 1, false);
  addAmbient('.home-phases, .offer-flow, .travel-steps', 2, false);
  addAmbient('.slide.close.layered', 2, true);
  function pickAmbient() {
    var coordinated = !!window.IntersectionObserver;
    var chosen = null;
    if (!motionPaused && !document.hidden) {    
      ambient.forEach(function (item) {
        if (!item.fits) return;
        var order = item.rank === 0 ? (item.lead ? 0 : 3) : item.rank;
        var chosenOrder = chosen ? (chosen.rank === 0 ? (chosen.lead ? 0 : 3) : chosen.rank) : 4;
        if (order < chosenOrder || (order === chosenOrder && item.seen > chosen.seen)) chosen = item;
      });
    }
    ambient.forEach(function (item) {
      var hold = coordinated ? item !== chosen : motionPaused;
      item.el.classList.toggle('ambient-hold', hold);
      if (item.art) {
        item.el.classList.toggle('art-paused', hold);
        item.el.classList.toggle('rim-paused', hold);
      }
    });
  }
  if (window.IntersectionObserver && ambient.length) {
    var steps = [];
    for (var step = 0; step <= 20; step++) steps.push(step / 20);
    var ambientObserver = new window.IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        var item = ambient.filter(function (candidate) { return candidate.el === entry.target; })[0];
        if (!item) return;
        var shown = entry.intersectionRect ? entry.intersectionRect.height : (entry.isIntersecting ? 1 : 0);
        var whole = entry.boundingClientRect ? entry.boundingClientRect.height : 0;
        var screen = entry.rootBounds ? entry.rootBounds.height : (window.innerHeight || 0);
        item.seen = entry.isIntersecting ? shown : 0;
        if (item.rank === 1) item.el.classList.toggle('logo-strip-idle', !entry.isIntersecting);
        item.fits = entry.isIntersecting && (!entry.boundingClientRect || shown >= Math.min(whole * 0.5, screen * 0.3));
        item.lead = item.rank === 0 && entry.isIntersecting && (!entry.boundingClientRect || shown >= Math.min(whole, screen * 0.5));
      });
      pickAmbient();
    }, { threshold: steps });
    ambient.forEach(function (item) { ambientObserver.observe(item.el); });
    root.classList.add('ambient-ready');
  }
  document.addEventListener('visibilitychange', pickAmbient);
  if (!window.IntersectionObserver) pickAmbient();

   
  Array.prototype.forEach.call(document.querySelectorAll('.intake-art'), function (section) {
    var visible = true;
    function pauseArt() {
      section.classList.toggle('art-paused', !visible || document.hidden || motionPaused);
      section.classList.toggle('rim-paused', !visible || document.hidden || motionPaused);
    }
    if (window.IntersectionObserver) {
      new window.IntersectionObserver(function (entries) { visible = entries[0].isIntersecting; pauseArt(); }).observe(section);
    }
    document.addEventListener('visibilitychange', pauseArt);
    pauseArt();
  });

   
  var english = /^en/.test(root.lang || (root.getAttribute ? root.getAttribute('lang') : '') || '');
  var motionWords = english ? ['Pause motion', 'Resume motion'] : ['Pausar movimiento', 'Reanudar movimiento'];
  var motionButtons = [];
  function showMotionState() {
    root.classList.toggle('motion-paused', motionPaused);
    motionButtons.forEach(function (button) { button.textContent = motionWords[motionPaused ? 1 : 0]; });
  }
   
  Array.prototype.forEach.call(document.querySelectorAll('[data-home] #recorrido .home-phases, .product-band#recorrido .travel-steps, .slide.close.layered .body'), function (anchor) {
    var row = document.createElement('p');
    row.className = 'motion-control';
    var button = document.createElement('button');
    button.type = 'button';
    button.className = 'motion-toggle';
    button.addEventListener('click', function () {
      motionPaused = !motionPaused;
      try { window.sessionStorage.setItem(motionKey, motionPaused ? 'paused' : 'running'); } catch (error) {   }
      showMotionState();
      pickAmbient();
      Array.prototype.forEach.call(document.querySelectorAll('.intake-art'), function (art) { art.classList.toggle('art-paused', motionPaused); });
    });
    row.appendChild(button);
    if (anchor.classList.contains('body')) anchor.appendChild(row);
    else anchor.after(row);
    motionButtons.push(button);
  });
  showMotionState();

   
(function () {
  var cv = document.querySelector('canvas.hero-rays');
  if (!cv || !cv.getContext) return;
  if (!cv.getContext('2d')) return;
  var hero = cv.parentNode;
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  var still = !!(mq && mq.matches);
  var ctx, mask, W, H, dpr, cx, cy, mr, small, items = [], fields = [], vis = true, raf = 0, last = 0, T = 0;
  var GOLD = '183,154,86', KEY = '212,201,143';
  var BLUE = '#6B77FF';

  function hash(i) { var x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function rel(el) {  
    var x = 0, y = 0, e = el;
    while (e && e !== hero) { x += e.offsetLeft; y += e.offsetTop; e = e.offsetParent; }
    return [x, y, el.offsetWidth, el.offsetHeight];
  }

  function measure() {
    W = hero.clientWidth; H = hero.clientHeight;
    small = W < 640;
    dpr = Math.min(window.devicePixelRatio || 1, small ? 1.5 : 2);
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    ctx = cv.getContext('2d');
    var m = rel(hero.querySelector('.cover-mark .mark-sheen') || hero.querySelector('.cover-mark img.mark') || hero.querySelector('.art-gears'));
    cx = m[0] + m[2] / 2; cy = m[1] + m[3] / 2; mr = m[2] / 2;
    var n = small ? 44 : 72; items = [];
    for (var i = 0; i < n; i++) items.push({ a: (i + hash(i) * .6) / n * 6.2832, z: .35 + .65 * hash(i + 50), p: hash(i + 99) });
    buildFields();
    buildMask();
  }

   
  var matrix = {"crop":[464,0,1080,736],"image":[1200,1434],"arcs":[{"pts":[[1031.8,551.1],[1008.8,563.1],[980.0,574.8],[955.3,582.4],[925.1,588.8],[894.7,592.2],[869.3,592.7],[844.3,591.2],[814.7,586.6],[786.2,579.0],[758.9,568.5],[729.0,552.8],[709.2,539.4],[687.4,521.1],[671.0,504.1],[653.7,481.9],[641.3,462.0],[629.1,436.6],[621.2,414.5],[614.6,386.9],[611.1,358.6],[610.6,334.7],[613.0,305.8],[618.5,277.1],[625.5,253.4],[634.6,230.3],[648.2,203.4],[664.5,177.8],[680.2,157.6],[697.5,138.7],[724.3,114.5],[745.1,99.1],[771.7,82.7],[799.6,69.0],[828.7,58.0],[858.5,49.9],[878.7,46.1],[904.1,43.3],[934.5,42.6],[964.5,45.0],[993.8,50.4],[1022.1,58.7],[1044.6,67.8],[1070.2,81.3],[1090.2,94.5],[1108.6,109.4],[1128.7,129.4],[1146.2,151.5],[1161.1,175.4],[1171.2,196.5],[1180.7,223.1],[1186.3,246.1],[1190.0,274.3],[1190.6,303.0],[1188.0,331.9],[1182.2,360.6],[1175.0,384.2],[1163.6,411.8],[1149.3,438.4],[1135.3,459.6],[1116.1,483.5],[1098.3,502.0],[1079.0,519.2],[1058.3,534.8],[1031.8,551.1]],"closed":true},{"pts":[[859.9,-4.9],[825.3,-2.9],[805.7,0.0],[781.4,5.1],[738.9,18.6],[707.3,32.8],[673.0,52.7],[656.8,64.1],[637.5,79.6],[609.0,107.1],[583.7,137.7],[562.1,170.9],[544.4,206.3],[535.4,229.4],[529.4,248.3],[520.6,287.0],[516.3,326.3],[516.1,361.0],[518.1,385.7],[521.0,405.3],[530.0,443.9],[536.2,462.8],[545.3,485.8],[560.8,516.8],[573.7,538.0],[585.1,554.2],[610.5,584.6],[639.2,611.9],[670.8,635.8],[704.9,656.0],[741.1,672.2],[774.1,683.0],[793.3,687.6],[817.7,691.9],[852.3,695.0],[877.1,695.1],[896.9,693.9],[916.5,691.6],[940.9,687.1],[979.1,676.5],[1015.8,661.6],[1046.3,645.0]],"closed":true},{"pts":[[860.5,31.0],[825.1,33.4],[794.4,39.0],[773.0,44.8],[756.2,50.6],[719.7,66.9],[689.2,85.2],[657.6,109.8],[632.4,134.8],[612.7,159.0],[595.6,184.9],[577.4,220.6],[565.2,254.0],[556.9,288.5],[552.5,323.8],[552.1,359.4],[555.7,394.7],[563.3,429.5],[574.8,463.1],[590.0,495.3],[611.3,529.1],[630.8,553.4],[655.8,578.6],[683.6,600.9],[717.6,622.0],[749.8,637.0],[787.8,649.4],[818.3,655.6],[853.7,659.0],[889.3,658.4],[928.9,652.9],[959.0,645.2],[996.4,630.9],[1027.7,614.2]],"closed":true},{"pts":[[859.4,-30.9],[838.0,-30.2],[813.6,-27.6],[789.4,-23.4],[765.6,-17.6],[724.9,-3.8],[699.7,7.5],[675.4,20.6],[652.2,35.4],[632.4,50.0],[613.7,65.9],[593.9,85.1],[579.5,101.1],[560.6,125.2],[545.3,148.2],[534.6,166.8],[521.2,194.4],[512.1,217.2],[505.4,237.6],[498.5,264.3],[494.0,288.4],[491.1,312.8],[489.8,337.3],[490.1,361.9],[492.0,386.3],[495.5,410.6],[501.3,437.6],[507.2,458.2],[513.2,475.7],[523.7,501.2],[534.6,523.1],[547.1,544.2]],"closed":true}],"axes":[{"pts":[[883.5,7.8],[883.5,297.7]],"closed":false},{"pts":[[527.7,170.5],[543.7,170.5]],"closed":false},{"pts":[[535.7,178.5],[535.7,162.5]],"closed":false},{"pts":[[859.5,463.7],[824.5,687.8]],"closed":false},{"pts":[[1087.7,110.5],[1103.7,110.5]],"closed":false},{"pts":[[1095.7,118.5],[1095.7,102.5]],"closed":false}],"orbit_nodes":[{"name":"Orbit dot 0","xy":[883.7,47.5]},{"name":"Orbit dot 1","xy":[535.7,170.5]},{"name":"Orbit dot 2","xy":[840.7,591.5]},{"name":"Orbit dot 3","xy":[1095.7,110.5]}],"mechanism_nodes":[{"names":["r38 lower right bearing block"],"xy":[822.5,497.0]},{"names":["r38 lower bearing pin"],"xy":[728.0,482.0]},{"names":["r38 lower bearing small pin"],"xy":[715.0,500.0]},{"names":["r38 r16 top right notched bearing"],"xy":[899.8,170.2]},{"names":["r38 r16 SW pin"],"xy":[704.0,363.0]},{"names":["r38 r16 NW pin"],"xy":[675.0,171.0]},{"names":["r38 r16 NW inner pin"],"xy":[747.5,258.4]},{"names":["r38 r16 NE bearing","r38 r16 NE bearing rim","r38 r16 NE pin"],"xy":[840.0,207.0]},{"names":["r38 r16 lower arc pin"],"xy":[713.0,430.2]},{"names":["r38 r16 cross triangular NE bearing plate"],"xy":[836.1,187.7]},{"names":["r38 r16 cross northeast bearing arm","r38 r16 cross northeast bearing arm r21 straight face"],"xy":[807.0,250.5]},{"names":["r38 r16 cross axle cap","r38 r16 cross hub collar","r38 r16 cross hub disc"],"xy":[774.0,294.2]},{"names":["r47 satellite pinion axle","r47 satellite pinion hub","r47 satellite pinion complete web","r47 satellite pinion complete toothed rim"],"xy":[817.0,363.0]},{"names":["r47 buried lower pinion axle","r47 buried lower pinion hub","r47 buried lower pinion complete web","r47 buried lower pinion complete toothed rim"],"xy":[793.2,362.0]},{"names":["r38 r17 lower right wheel raised boss (spoked gear hub)"],"xy":[888,421]},{"names":["r38 small gear beside front wheel"],"xy":[868.0,475.0]}],"sequence":["Orbit dot 1","r38 r16 cross hub disc","r47 satellite pinion hub","r38 r17 lower right wheel raised boss (spoked gear hub)","r38 lower right bearing block","Orbit dot 2"]};
  var matrixBox, wireBox, chain = [], lights, lightCtx, wireMask;
  var wireImage = new window.Image();
  wireImage.onload = function () { if (ctx) { buildWireMask(); draw(still ? 41 : T); } };
  wireImage.src = new URL('hero-r71-wire.png', document.currentScript.src).href;
  function buildFields() {
    fields = []; chain = []; matrixBox = null;
    var art = hero.querySelector('.art-r71');
    if (!art || !matrix) return;
    var b = rel(art), crop = matrix.crop, image = matrix.image;
    if (!b[2] || !b[3]) return;
    matrixBox = b;
     
    var scale = Math.min(b[2] / image[0], b[3] / image[1]);
    var left = b[0] + b[2] - image[0] * scale, top = b[1];
    wireBox = [left - b[0], top - b[1], image[0] * scale, image[1] * scale];
    function point(p) {
      return [left - b[0] + (p[0] - crop[0]) / (crop[2] - crop[0]) * image[0] * scale,
        top - b[1] + (p[1] - crop[1]) / (crop[3] - crop[1]) * image[1] * scale];
    }
    function path(points, closed, index) {
      var mapped = points.map(point), lengths = [0];
      if (closed) mapped.push(mapped[0]);
      for (var i = 1; i < mapped.length; i++) {
        lengths.push(lengths[i - 1] + Math.hypot(mapped[i][0] - mapped[i - 1][0], mapped[i][1] - mapped[i - 1][1]));
      }
      return { points: mapped, lengths: lengths, length: lengths[lengths.length - 1],
        closed: closed, phase: index * .217, period: 6.8 + index * .9 };
    }
    matrix.arcs.concat(matrix.axes).forEach(function (a, i) { fields.push(path(a.pts, a.closed, i)); });
    var named = {};
    matrix.mechanism_nodes.forEach(function (n) {
      var p = point(n.xy);
      n.names.forEach(function (name) { named[name] = p; });
    });
    matrix.orbit_nodes.forEach(function (n) { var p = point(n.xy); named[n.name] = p; });
    chain = matrix.sequence.map(function (name) { return named[name]; });
    lights = document.createElement('canvas');
    wireMask = document.createElement('canvas');
    [lights, wireMask].forEach(function (canvas) {
      canvas.width = Math.round(b[2] * dpr); canvas.height = Math.round(b[3] * dpr);
    });
    lightCtx = lights.getContext('2d');
    buildWireMask();
  }

  function buildMask() {
    mask = document.createElement('canvas'); mask.width = cv.width; mask.height = cv.height;
    var m = mask.getContext('2d'), d = dpr, w = mask.width, h = mask.height;
    var R = Math.hypot(Math.max(cx, W - cx), Math.max(cy, H - cy));
    var g = m.createRadialGradient(cx * d, cy * d, 0, cx * d, cy * d, R * d);
    g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(.5, 'rgba(0,0,0,.75)'); g.addColorStop(1, 'rgba(0,0,0,.12)');
    m.fillStyle = g; m.fillRect(0, 0, w, h);
    m.globalCompositeOperation = 'destination-out';
    var lg = m.createLinearGradient(0, 0, 0, h), e1 = Math.min(.2, 90 / H), e2 = Math.min(.2, 70 / H);
    lg.addColorStop(0, 'rgba(0,0,0,1)'); lg.addColorStop(e1, 'rgba(0,0,0,0)');
    lg.addColorStop(1 - e2, 'rgba(0,0,0,0)'); lg.addColorStop(1, 'rgba(0,0,0,1)');
    m.fillStyle = lg; m.fillRect(0, 0, w, h);
     
    var off = w + 2000;
    m.shadowColor = '#000'; m.shadowBlur = 48 * d; m.shadowOffsetX = off; m.fillStyle = '#000';
    hero.querySelectorAll('[data-clear]').forEach(function (el) {
      var b = rel(el), p = 40;
      for (var k = 0; k < 2; k++) m.fillRect((b[0] - p) * d - off, (b[1] - p) * d, (b[2] + 2 * p) * d, (b[3] + 2 * p) * d);
      m.clearRect(b[0] * d, b[1] * d, b[2] * d, b[3] * d);
    });
  }

  function rays(t) {
    var R = Math.hypot(Math.max(cx, W - cx), Math.max(cy, H - cy)) + 60, r0 = mr * 1.02;
    var ox = 9 * Math.sin(t * .07), oy = 6 * Math.cos(t * .053), i, it, a, c, s;
    for (var L = 0; L < 3; L++) {  
      ctx.beginPath();
      for (i = 0; i < items.length; i++) {
        it = items[i]; if (Math.min(2, (it.z - .35) / .65 * 3 | 0) !== L) continue;
        a = it.a + t * .006 * (.6 + it.z); c = Math.cos(a); s = Math.sin(a);
        ctx.moveTo(cx + c * r0, cy + s * r0);
        ctx.lineTo(cx + c * R + ox * it.z * 3, cy + s * R + oy * it.z * 3);
      }
      ctx.strokeStyle = 'rgba(' + GOLD + ',' + [.06, .085, .11][L] + ')';
      ctx.lineWidth = [.6, .8, 1][L]; ctx.stroke();
    }
     
    var zf = 3, zn = .2, buckets = [[], [], [], []];
    for (i = 0; i < items.length; i++) {
      it = items[i]; a = it.a + t * .006 * (.6 + it.z); c = Math.cos(a); s = Math.sin(a);
      for (var k = 0; k < 2; k++) {
        var u = (t * .045 * (.7 + .5 * it.p) + it.p + k * .5) % 1, z = zf - u * (zf - zn), r = r0 / z;
        if (r < r0) continue;
        var sz = Math.min(2.4, Math.max(.8, .9 / z)), par = 1 / z - 1;
        buckets[Math.min(3, (it.z * 4) | 0)].push(cx + c * r + ox * par * .4 - sz / 2, cy + s * r + oy * par * .4 - sz / 2, sz);
      }
    }
    for (var b = 0; b < 4; b++) {
      ctx.fillStyle = 'rgba(' + KEY + ',' + (.18 + b * .1) + ')';
      for (i = 0; i < buckets[b].length; i += 3) ctx.fillRect(buckets[b][i], buckets[b][i + 1], buckets[b][i + 2], buckets[b][i + 2]);
    }
  }

  function buildWireMask() {
    if (!matrixBox || !wireImage.complete || !wireImage.naturalWidth) return;
    var m = wireMask.getContext('2d');
    m.setTransform(1, 0, 0, 1, 0, 0); m.clearRect(0, 0, wireMask.width, wireMask.height);
    m.setTransform(dpr, 0, 0, dpr, 0, 0);
    m.drawImage(wireImage, wireBox[0], wireBox[1], wireBox[2], wireBox[3]);
  }

  function glow(x, y, radius, alpha) {
    var g = lightCtx.createRadialGradient(x, y, 0, x, y, radius);
    g.addColorStop(0, BLUE); g.addColorStop(1, 'rgba(107,119,255,0)');
    lightCtx.globalAlpha = alpha; lightCtx.fillStyle = g;
    lightCtx.beginPath(); lightCtx.arc(x, y, radius, 0, Math.PI * 2); lightCtx.fill();
  }

  function pulse(it, progress, radius) {
     
    for (var tail = 0; tail < 5; tail++) {
      var u = progress - tail * .02;
      if (it.closed) u = (u + 1) % 1;
      if (u < 0) continue;
      var distance = u * it.length, index = 1;
      while (index < it.lengths.length - 1 && it.lengths[index] < distance) index++;
      var a = it.points[index - 1], b = it.points[index];
      var span = it.lengths[index] - it.lengths[index - 1];
      var f = span ? (distance - it.lengths[index - 1]) / span : 0;
      var fade = it.closed ? 1 : Math.sin(progress * Math.PI);
      glow(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f,
        radius, .42 * (1 - tail / 5) * fade);
    }
  }

  function fieldLines(t) {
     
    if (still || !matrixBox || !wireImage.complete || !wireImage.naturalWidth) return;
    t *= .45;
    var w = matrixBox[2], h = matrixBox[3], radius = Math.max(20, Math.min(40, w / 15));
    lightCtx.setTransform(1, 0, 0, 1, 0, 0);
    lightCtx.globalCompositeOperation = 'source-over'; lightCtx.globalAlpha = 1;
    lightCtx.clearRect(0, 0, lights.width, lights.height);
    lightCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
    fields.forEach(function (it) { pulse(it, (t / it.period + it.phase) % 1, radius); });
     
    var step = (t % 12) / 2, index = Math.floor(step), u = step - index;
    if (index < chain.length - 1) {
      var from = chain[index], to = chain[index + 1];
      glow(from[0] + (to[0] - from[0]) * u, from[1] + (to[1] - from[1]) * u,
        radius, .8 * Math.sin(u * Math.PI));
    }
     
    var broad = radius * 2.5, reach = w + h * .35;
    var x = ((t / 10.5 + .37) % 1) * (reach + broad * 2) - broad;
    var sweep = lightCtx.createLinearGradient(x - broad, 0, x + broad, broad * .7);
    sweep.addColorStop(0, 'rgba(107,119,255,0)'); sweep.addColorStop(.5, BLUE);
    sweep.addColorStop(1, 'rgba(107,119,255,0)');
    lightCtx.globalAlpha = .55; lightCtx.fillStyle = sweep; lightCtx.fillRect(0, 0, w, h);
    lightCtx.setTransform(1, 0, 0, 1, 0, 0); lightCtx.globalAlpha = 1;
    lightCtx.globalCompositeOperation = 'destination-in';
    lightCtx.drawImage(wireMask, 0, 0);
    ctx.globalAlpha = .35;
    ctx.drawImage(lights, matrixBox[0], matrixBox[1], w, h);
    ctx.globalAlpha = 1;
  }

  function draw(t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'source-over';
    ctx.clearRect(0, 0, cv.width, cv.height);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    rays(t);
    fieldLines(t);
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'destination-in';
    ctx.drawImage(mask, 0, 0);
    ctx.globalCompositeOperation = 'source-over';
  }

  function tick(now) {
    raf = 0;
    if (!vis || document.hidden || hero.classList.contains('art-paused')) return;
    if (now - last >= 1000 / 30) { T += Math.min(now - last, 100) / 1000; last = now; draw(T); }
    raf = window.requestAnimationFrame(tick);
  }
  function play() { if (still || raf || !vis || document.hidden) return; if (hero.classList.contains('art-paused')) return; last = window.performance.now(); raf = window.requestAnimationFrame(tick); }
  function stop() { if (raf) window.cancelAnimationFrame(raf); raf = 0; }

  function init() {
    if (!cv.getContext('2d')) return;
    measure(); draw(still ? 41 : 0); cv.classList.add('on'); cv.setAttribute('data-ready', '');
    if (window.IntersectionObserver) new window.IntersectionObserver(function (e) { vis = e[0].isIntersecting; vis ? play() : stop(); }).observe(hero);
    document.addEventListener('visibilitychange', function () { document.hidden ? stop() : play(); });
    if (window.MutationObserver) new window.MutationObserver(function () {
      hero.classList.contains('art-paused') ? stop() : play();
    }).observe(hero, { attributes: true, attributeFilter: ['class'] });
    var resizeTimer;
    function resizeArt() {
      window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(function () { measure(); draw(still ? 41 : T); }, 150);
    }
    window.addEventListener('resize', resizeArt);
    if (hero.classList.contains('intake-art') && window.ResizeObserver) new window.ResizeObserver(resizeArt).observe(hero);
    if (mq && mq.addEventListener) mq.addEventListener('change', function () {
      still = mq.matches; stop(); draw(still ? 41 : T); play();
    });
    play();
  }
  function idleRays() {
    if (window.requestIdleCallback) window.requestIdleCallback(init, { timeout: 1500 });
    else window.setTimeout(init, 1);
  }
  var later = idleRays;
  if (document.readyState === 'complete') later(); else window.addEventListener('load', later, { once: true });
})();


   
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
    var pathHorizon = 24, pathMonth = 12, pathTotals, latestEstimate;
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
      put('path-readout-month', String(pathMonth));
      putFigure('path-readout-hours', hours);
      putFigure('path-readout-value', value, true);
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
        put('summary-repetitive-' + i, hoursText(row.repetitive));
        put('summary-saved-' + i, hoursText(row.saved));
        put('summary-money-' + i, money.format(row.savedValue));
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
      var percentages = rows.map(function (row, i) {
        var share = totals.savedValue > 0 ? row.savedValue / totals.savedValue * 100 : 0;
        return { index: i, whole: Math.floor(share), fraction: share % 1 };
      });
      var remainder = totals.savedValue > 0 ? 100 - percentages.reduce(function (sum, row) { return sum + row.whole; }, 0) : 0;
      percentages.slice().sort(function (a, b) { return b.fraction - a.fraction; }).slice(0, remainder)
        .forEach(function (row) { percentages[row.index].whole += 1; });
      rows.forEach(function (row, i) {
        var share = totals.savedValue > 0 ? row.savedValue / totals.savedValue * 100 : 0;
        el('share-bar-' + i).style.width = String(share) + '%';
        put('share-percent-' + i, String(percentages[i].whole) + (english ? '%' : ' %'));
        el('share-' + i).setAttribute('data-value', String(row.savedValue));
      });
      rows.map(function (row, i) { return { value: row.savedValue, index: i }; })
        .sort(function (a, b) { return b.value - a.value; })
        .forEach(function (row) { el('department-shares').appendChild(el('share-' + row.index)); });
      el('technical-meter').max = team || 1;
      el('technical-meter').value = totals.technicalHours;
      var percentage = team ? Math.round(totals.technicalHours / team * 100) : 0;
      var meterText = percentage + (english ? "% of the team's office hours" : ' % de las horas de oficina del equipo');
      el('technical-meter').setAttribute('aria-valuemin', '0');
      el('technical-meter').setAttribute('aria-valuemax', String(team || 1));
      el('technical-meter').setAttribute('aria-valuenow', String(totals.technicalHours));
      el('technical-meter').setAttribute('aria-valuetext', meterText);
      el('technical-fill').style.width = String(team ? totals.technicalHours / team * 100 : 0) + '%';
      put('technical-percent', meterText);
      radios.forEach(function (radio) {
        var chosen = radio.checked, button = el('choose-' + radio.value);
        button.classList.toggle('is-chosen', chosen);
        button.setAttribute('aria-pressed', String(chosen));
      });
      latestEstimate = { totals: totals, rows: rows, team: team };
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
      var button = event.target.closest('button');
      if (!button) { return; }
      if (button.hasAttribute('data-segment')) { pick(button.getAttribute('data-segment')); return; }
      if (button.classList.contains('department-toggle')) {
        var body = el(button.getAttribute('aria-controls')), open = button.getAttribute('aria-expanded') !== 'true';
        button.setAttribute('aria-expanded', String(open));
        body.hidden = !open;
        el('department-summary-' + button.id.replace('toggle-', '')).hidden = open;
        return;
      }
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
      } else if ((input.name === 'company-segment' || input.hasAttribute('data-segment')) && ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Home', 'End'].indexOf(key) !== -1) {
        event.preventDefault();
        var current = input.getAttribute('data-segment');
        var index = current ? radios.findIndex(function (radio) { return radio.value === current; }) : radios.indexOf(input);
        var offset = key === 'ArrowLeft' || key === 'ArrowUp' ? -1 : 1;
        index = key === 'Home' ? 0 : key === 'End' ? radios.length - 1 : (index + offset + radios.length) % radios.length;
        pick(radios[index].value);
        (current ? el('choose-' + radios[index].value) : radios[index]).focus();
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
     
    readControls();
    Array.prototype.forEach.call(calcBox.querySelectorAll('input, button'), function (control) { control.disabled = false; });
    calc();
    var firstIncluded = included.indexOf(true);
    model.departments.forEach(function (department, i) {
      var open = i === firstIncluded;
      el('toggle-' + i).setAttribute('aria-expanded', String(open));
      el('department-body-' + i).hidden = !open;
      el('department-summary-' + i).hidden = open;
    });
    el('path-horizon').hidden = false;
     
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

    const LEAD_ENDPOINT = 'https://services.leadconnectorhq.com/hooks/ugiDnryvjiZWtsY54tRj/webhook-trigger/uY7PRGwPSGiR99fC5bLb';
    var pdfLibraries;
    var estimateTitle = english ? 'Estimate of the time and money AI can win back' : 'Estimación de tiempo y dinero recuperable con IA';
    function estimateSnapshot() {
      var totals = {};
      Object.keys(latestEstimate.totals).forEach(function (key) { totals[key] = exactWhole(latestEstimate.totals[key]); });
      var estimate = {
        totals: totals, segment: segment, horizon: pathHorizon,
        segmentLabel: model.segments.filter(function (item) { return item.key === segment; })[0].label,
        date: new Date(), rows: [], points: [],
        headlines: Array.from(document.querySelectorAll('.headline-results .headline-stat')).map(function (stat) {
          return { label: stat.querySelector('dt').textContent.trim(), value: stat.querySelector('dd').textContent.trim() };
        }),
        columns: ['people', 'cost', 'repetitive', 'saved', 'month-value'].map(function (key) {
          var label = el('department-body-0').querySelector(key === 'people' || key === 'cost' ? '.lever-label label[id="label-f-' + key + '-0"]' : '.department-readout dt');
          if (key === 'repetitive') { return model.pathCeilingLabel; }
          if (key === 'saved') { return english ? 'Saved' : 'Ahorradas'; }
          if (key === 'month-value') { return english ? '$ a month' : '$ al mes'; }
          return label.querySelector('.metric-label').textContent.trim();
        }),
      };
      ['email', 'first_name', 'last_name', 'company_name'].forEach(function (key) { estimate[key] = el('estimate-' + key).value.trim(); });
      estimate.consent = el('estimate-consent').checked;
      model.departments.forEach(function (department, i) {
        if (!included[i]) { return; }
        var row = latestEstimate.rows[i];
        estimate.rows.push({ name: el('dept-' + department.key).textContent.trim(), people: people[i], cost: costs[i],
          technical: Math.round(row.repetitive), saved: Math.round(row.saved), value: Math.round(row.savedValue) });
      });
      for (var month = 0; month <= estimate.horizon; month++) {
        estimate.points.push({ month: month, hours: pathValue(month, latestEstimate.totals.savedHours, latestEstimate.totals.technicalHours) });
      }
      return estimate;
    }
    function estimatePayload(estimate) {
      var t = estimate.totals;
      var answers = [
        (english ? 'Segment: ' : 'Segmento: ') + estimate.segmentLabel,
        (english ? 'Horizon: ' : 'Horizonte: ') + estimate.horizon + (english ? ' months' : ' meses'),
        model.pathRealisticLabel + ': ' + hoursText(t.savedHours) + ', ' + money.format(t.savedValue) + ' ' + currency,
        (english ? 'Annualized value at month 12: ' : 'Valor anualizado al mes 12: ') + money.format(t.annualValue) + ' ' + currency,
        model.pathCeilingLabel + ': ' + hoursText(t.technicalHours),
      ];
      estimate.rows.forEach(function (row) {
        answers.push(row.name + ': ' + estimate.columns[0] + ' ' + decimals.format(row.people) + ', ' +
          estimate.columns[1] + ' ' + hourlyMoney.format(row.cost) + ' ' + currency + ', ' +
          estimate.columns[2] + ' ' + hoursText(row.technical) + ', ' + estimate.columns[3] + ' ' + hoursText(row.saved) + ', ' +
          estimate.columns[4] + ' ' + money.format(row.value) + ' ' + currency);
      });
      var payload = {
        form_id: 'calculadora-c1', tags: 'calculadora', language: english ? 'en' : 'es',
        source_url: window.location.href.split('#')[0], submitted_at: estimate.date.toISOString(), email: estimate.email,
        first_name: estimate.first_name, last_name: estimate.last_name, company_name: estimate.company_name,
        consent_email: estimate.consent ? 'yes' : '', segment: estimate.segment, horizon_months: estimate.horizon,
        saved_hours_month: t.savedHours, saved_value_month: t.savedValue, annual_value: t.annualValue,
        technical_hours_month: t.technicalHours, currency: currency, answers_text: answers.join(' · ').replace(/\s*[\r\n]+\s*/g, ' '),
      };
      var body = new URLSearchParams();
      Object.keys(payload).forEach(function (key) {
        var value = String(payload[key]).trim();
        if (value) { body.set(key, value); }
      });
      return body;
    }
    function loadPdfLibraries(base) {
      if (!pdfLibraries) {
        pdfLibraries = Promise.all(['pdf-lib.min.js', 'fontkit.umd.min.js'].map(function (name) {
          return new Promise(function (resolve, reject) {
            var script = document.createElement('script');
            script.src = new URL('vendor/' + name, base).href;
            script.addEventListener('load', resolve, { once: true });
            script.addEventListener('error', function () { script.remove(); reject(new Error('PDF library unavailable')); }, { once: true });
            document.head.appendChild(script);
          });
        })).catch(function (error) { pdfLibraries = null; throw error; });
      }
      return pdfLibraries;
    }
    async function estimatePdf(estimate) {
      var base = new URL('.', document.querySelector('script[src$="site.js"]').src);
      await loadPdfLibraries(base);
      var lib = window.PDFLib, pdf = await lib.PDFDocument.create();
      pdf.registerFontkit(window.fontkit);
      pdf.setTitle(estimateTitle);
      pdf.setCreationDate(estimate.date);
      var bytes = await Promise.all(['font-b6bd8738ed.woff', 'font-1282c1723c.woff', '../glyph.png'].map(async function (path) {
        var response = await fetch(new URL(path, base));
        if (!response.ok) { throw new Error('PDF asset unavailable'); }
        return response.arrayBuffer();
      }));
      var textFont = await pdf.embedFont(bytes[0], { subset: true });
      var displayFont = await pdf.embedFont(bytes[1], { subset: true });
      var fallback = await pdf.embedFont(lib.StandardFonts.Helvetica);
      var mark = await pdf.embedPng(bytes[2]);
      var page = pdf.addPage([612, 792]), y = 746;
      var ink = lib.rgb(37 / 255, 41 / 255, 74 / 255), ground = lib.rgb(251 / 255, 249 / 255, 245 / 255);
      var gold = lib.rgb(183 / 255, 154 / 255, 86 / 255), teal = lib.rgb(31 / 255, 95 / 255, 91 / 255);
      page.drawRectangle({ x: 0, y: 0, width: 612, height: 792, color: ground });
      page.drawImage(mark, { x: 532, y: 728, width: 36, height: 36 });
      function supported(text, preferred) {
        var font = Array.from(text).every(function (char) { return preferred.getCharacterSet().includes(char.codePointAt(0)); }) ? preferred : fallback;
        var safe = Array.from(text).map(function (char) { return font.getCharacterSet().includes(char.codePointAt(0)) ? char : '?'; }).join('');
        return { text: safe, font: font };
      }
      function draw(text, x, at, size, preferred, color) {
        var face = supported(String(text), preferred || textFont);
        page.drawText(face.text, { x: x, y: at, size: size, font: face.font, color: color || ink });
      }
      function lines(text, size, width, preferred) {
        var output = [], line = '';
        String(text).split(/\s+/).forEach(function (word) {
          var next = line ? line + ' ' + word : word, face = supported(next, preferred || textFont);
          if (line && face.font.widthOfTextAtSize(face.text, size) > width) { output.push(line); line = word; }
          else { line = next; }
        });
        if (line) { output.push(line); }
        return output;
      }
      function paragraph(text, size, width, preferred, leading) {
        lines(text, size, width, preferred).forEach(function (line) { draw(line, 44, y, size, preferred); y -= leading || size * 1.35; });
      }
      function heading(text) { y -= 9; draw(text, 44, y, 12, displayFont); y -= 18; }
      var titleLines = lines(estimateTitle, 21, 468, displayFont);
      if (titleLines.length > 1) {
        var lastWords = titleLines.pop().split(' '), previousWords = titleLines.pop().split(' ');
        while (lastWords.length < 3 && previousWords.length > 1) { lastWords.unshift(previousWords.pop()); }
        titleLines.push(previousWords.join(' '), lastWords.join(' '));
      }
      titleLines.forEach(function (line) { draw(line, 44, y, 21, displayFont); y -= 24; });
      y -= 6;
      if (estimate.company_name) { paragraph((english ? 'Prepared for: ' : 'Preparada para: ') + estimate.company_name, 9, 524); }
      paragraph((english ? 'Date: ' : 'Fecha: ') + new Intl.DateTimeFormat(locale, { day: 'numeric', month: 'long', year: 'numeric' }).format(estimate.date), 9, 524);
      heading(english ? 'Your inputs' : 'Datos ingresados');
      paragraph((english ? 'Segment: ' : 'Segmento: ') + estimate.segmentLabel, 9, 524);
      y -= 5;
      var xs = [44, 220, 278, 357, 442, 503], widths = [168, 50, 72, 78, 54, 65];
      var headers = [english ? 'Area' : 'Área'].concat(estimate.columns);
      headers.forEach(function (label, i) { lines(label, 7, widths[i]).forEach(function (line, n) { draw(line, xs[i], y - n * 9, 7); }); });
      y -= 30;
      estimate.rows.forEach(function (row) {
        var cells = [row.name, decimals.format(row.people), hourlyMoney.format(row.cost), hoursText(row.technical), hoursText(row.saved), money.format(row.value)];
        cells.forEach(function (cell, i) { lines(cell, 8, widths[i]).forEach(function (line, n) { draw(line, xs[i], y - n * 9, 8); }); });
        page.drawLine({ start: { x: 44, y: y - 9 }, end: { x: 568, y: y - 9 }, thickness: 0.3, color: gold });
        y -= 24;
      });
      heading(english ? 'Results' : 'Resultados');
      estimate.headlines.forEach(function (stat, i) {
        var x = 44 + i * 178;
        lines(stat.label, 8, 165).forEach(function (line, n) { draw(line, x, y - n * 10, 8); });
        draw(stat.value, x, y - 35, 17, displayFont);
      });
      y -= 53;
      heading(english ? 'A possible path' : 'Un camino posible');
      var chartTop = y, chartBottom = y - 64;
      var maxHours = Math.max(1, estimate.points[estimate.points.length - 1].hours);
      var point = function (p) { return { x: 60 + p.month / estimate.horizon * 492, y: chartBottom + p.hours / maxHours * 60 }; };
      page.drawLine({ start: { x: 60, y: chartBottom }, end: { x: 552, y: chartBottom }, thickness: 0.5, color: gold });
      estimate.points.forEach(function (p, i) {
        var here = point(p);
        if (i) { page.drawLine({ start: point(estimate.points[i - 1]), end: here, thickness: 1.5, color: teal }); }
        if (p.month % 6 === 0) {
          page.drawCircle({ x: here.x, y: here.y, size: 2.5, color: teal });
          draw(String(p.month), here.x - 4, chartBottom - 12, 7);
          if (p.month) { draw(headline(p.hours), here.x - 24, here.y + 7, 7); }
        }
      });
      draw(english ? 'months' : 'meses', 510, chartBottom - 25, 7);
      y = chartTop - 96;
      heading(english ? 'Assumptions and sources' : 'Supuestos y fuentes');
      var assumptions = [model.hoursBasis, model.realisticNote, model.technicalNote, model['rateLine'], model.noteUnderCalculator].join(' ');
      paragraph(assumptions, 7, 524, textFont, 9);
      var sourceRoom = Math.max(1, Math.floor((y - 96) / 8));
      var sourceItems = [];
      for (var i = 0; i < model.sources.length; i++) {
        var candidate = sourceItems.concat(model.sources[i].title).join(' · ');
        if (lines(candidate + (i < model.sources.length - 1 ? ' …' : ''), 6, 524).length > sourceRoom) { break; }
        sourceItems.push(model.sources[i].title);
      }
      var sourceText = sourceItems.join(' · ') + (sourceItems.length < model.sources.length ? ' …' : '');
      lines(sourceText, 6, 524).forEach(function (line) { draw(line, 44, y, 6); y -= 8; });
      y = Math.min(y - 12, 87);
      var talk = english ? "Let's talk about this estimate" : 'Platiquemos sobre esta estimación';
      draw(talk, 44, y, 11, displayFont, teal);
      var booking = document.querySelector('.bar a.cta').href;
      page.node.addAnnot(pdf.context.register(pdf.context.obj({ Type: 'Annot', Subtype: 'Link', Rect: [44, y - 3, 350, y + 13],
        Border: [0, 0, 0], A: { Type: 'Action', S: 'URI', URI: lib.PDFString.of(booking) } })));
      y -= 18;
      paragraph(document.querySelector('.gross-value-note').firstChild.textContent.trim(), 6.5, 524, textFont, 8);
      paragraph(model.pathCaption, 6.5, 524, textFont, 8);
      return pdf.save();
    }
    el('estimate-open').hidden = false;
    el('estimate-open').addEventListener('click', function () {
      var open = el('estimate-form').hidden;
      el('estimate-form').hidden = !open;
      el('estimate-open').setAttribute('aria-expanded', String(open));
      if (open) { el('estimate-email').focus(); }
    });
    el('estimate-form').addEventListener('submit', async function (event) {
      event.preventDefault();
      var email = el('estimate-email');
      email.value = email.value.trim();
      if (!email.value || !email.validity.valid) {
        put('estimate-email-error', english ? 'Enter a valid email address.' : 'Escribe un correo válido.');
        el('estimate-email-error').hidden = false;
        email.setAttribute('aria-invalid', 'true');
        email.focus();
        return;
      }
      email.setAttribute('aria-invalid', 'false');
      el('estimate-email-error').hidden = true;
      put('estimate-status', '');
      var estimate = estimateSnapshot();
      if (LEAD_ENDPOINT) {
        try { fetch(LEAD_ENDPOINT, { method: 'POST', body: estimatePayload(estimate), keepalive: true }).catch(function () {}); }
        catch (error) {   }
      }
      el('estimate-submit').disabled = true;
      try {
        var pdfBytes = await estimatePdf(estimate);
        var url = URL.createObjectURL(new Blob([pdfBytes], { type: 'application/pdf' }));
        var link = document.createElement('a');
        link.href = url;
        link.download = english ? 'ophiasoul-estimate.pdf' : 'ophiasoul-estimacion.pdf';
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
        put('estimate-status', english ? 'Done. Your estimate is downloading.' : 'Listo. Tu estimación se está descargando.');
      } catch (error) {
        put('estimate-status', english ? 'Could not create the PDF. Please try again.' : 'No se pudo crear el PDF. Inténtalo de nuevo.');
      } finally { el('estimate-submit').disabled = false; }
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
