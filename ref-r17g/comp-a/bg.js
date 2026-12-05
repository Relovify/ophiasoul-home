/* Hero background, behind the content. data-variant="rays" (rayos en profundidad) or "lattice" (retícula).
   Starts after load, at idle; never on the critical path. Paused offscreen and when the tab is hidden.
   Reduced motion: one still frame. Text areas ([data-clear]) are erased with a feathered mask. */
(function () {
  var cv = document.querySelector('canvas.hero-bg');
  if (!cv || !cv.getContext) return;
  var hero = cv.parentNode, mode = cv.getAttribute('data-variant');
  var mq = window.matchMedia ? matchMedia('(prefers-reduced-motion: reduce)') : null;
  var still = !!(mq && mq.matches);
  var ctx, mask, W, H, dpr, cx, cy, mr, small, items = [], vis = true, raf = 0, last = 0, T = 0, rz = 0;
  var GOLD = '183,154,86', KEY = '212,201,143';

  function hash(i) { var x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function rel(el) { // layout box relative to the hero, ignoring the entrance transform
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
    var m = rel(hero.querySelector('.hero-mark'));
    cx = m[0] + m[2] / 2; cy = m[1] + m[3] / 2; mr = m[2] / 2;
    var n = small ? 44 : 72; items = [];
    for (var i = 0; i < n; i++) items.push({ a: (i + hash(i) * .6) / n * 6.2832, z: .35 + .65 * hash(i + 50), p: hash(i + 99) });
    buildMask();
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
    // feathered holes under every text block: blurred shadow of an offscreen rect, drawn twice
    var off = w + 2000;
    m.shadowColor = '#000'; m.shadowBlur = 48 * d; m.shadowOffsetX = off; m.fillStyle = '#000';
    hero.querySelectorAll('[data-clear]').forEach(function (el) {
      var b = rel(el), p = 40;
      for (var k = 0; k < 2; k++) m.fillRect((b[0] - p) * d - off, (b[1] - p) * d, (b[2] + 2 * p) * d, (b[3] + 2 * p) * d);
    });
  }

  function rays(t) {
    var R = Math.hypot(Math.max(cx, W - cx), Math.max(cy, H - cy)) + 60, r0 = mr * 1.02;
    var ox = 9 * Math.sin(t * .07), oy = 6 * Math.cos(t * .053), i, it, a, c, s;
    for (var L = 0; L < 3; L++) { // three depth layers; nearer layers turn a little faster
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
    // light packets travelling out along the rays, toward the viewer (perspective: slow far, fast near)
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

  function lattice(t) {
    var cols = small ? 12 : 22, rows = small ? 16 : 22, zN = .9, zF = 14, dz = (zF - zN) / rows;
    var F = W / (small ? 8 : 14), cs = .55, off = (t * .3) % dz, rot = t * .045, beams = 7, i;
    var planes = [[1, (H - cy + 30) * zN / F], [-1, (cy + 30) * zN / F]];
    var buckets = [], rowsL = []; for (i = 0; i < 10; i++) buckets.push([]);
    // the rays themselves, barely there
    ctx.beginPath();
    var R = Math.hypot(Math.max(cx, W - cx), Math.max(cy, H - cy)) + 40;
    for (i = 0; i < beams; i++) {
      var a = rot + i * 6.2832 / beams;
      ctx.moveTo(cx + Math.cos(a) * mr, cy + Math.sin(a) * mr); ctx.lineTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R);
    }
    ctx.strokeStyle = 'rgba(' + GOLD + ',.05)'; ctx.lineWidth = 1; ctx.stroke();
    for (var p = 0; p < 2; p++) {
      var sg = planes[p][0], hh = planes[p][1];
      for (var r = 0; r <= rows; r++) {
        var z = zN + r * dz - off; if (z < zN * .7) continue;
        var depth = Math.min(1, (zF - z) / (zF * .45)) * Math.min(1, (z - zN * .7) / .5);
        var sy = cy + sg * hh * F / z;
        if (depth > .05) rowsL.push(sy, depth);
        for (var c = -cols; c <= cols; c++) {
          var sx = cx + (c + .5) * cs * F / z;
          if (sx < -4 || sx > W + 4) continue;
          var ph = Math.atan2(sy - cy, sx - cx), bm = Math.cos(beams * (ph - rot)), lit = bm > .86 ? (bm - .86) / .14 : 0;
          var al = depth * (.24 + .7 * lit * lit);
          if (al < .02) continue;
          var sz = Math.min(2.6, Math.max(1.1, 1.6 / z));
          buckets[Math.min(9, al * 13 | 0)].push(sx - sz / 2, sy - sz / 2, sz);
        }
      }
    }
    // the lattice rails, converging on the core (every other column)
    ctx.beginPath();
    for (var q = 0; q < 2; q++) for (var c2 = -cols; c2 <= cols; c2 += 2) {
      var k = (c2 + .5) * cs * F, h2 = planes[q][1] * F * planes[q][0];
      ctx.moveTo(cx + k / zF, cy + h2 / zF); ctx.lineTo(cx + k / (zN * .7), cy + h2 / (zN * .7));
    }
    ctx.strokeStyle = 'rgba(' + GOLD + ',.045)'; ctx.lineWidth = .6; ctx.stroke();
    // the lattice rows, hairline
    ctx.lineWidth = .6;
    for (i = 0; i < rowsL.length; i += 2) {
      ctx.strokeStyle = 'rgba(' + GOLD + ',' + (.07 * rowsL[i + 1]).toFixed(3) + ')';
      ctx.beginPath(); ctx.moveTo(0, rowsL[i]); ctx.lineTo(W, rowsL[i]); ctx.stroke();
    }
    for (var b = 0; b < 10; b++) {
      if (!buckets[b].length) continue;
      ctx.fillStyle = 'rgba(' + (b > 3 ? KEY : GOLD) + ',' + ((b + .5) / 13).toFixed(3) + ')';
      for (i = 0; i < buckets[b].length; i += 3) ctx.fillRect(buckets[b][i], buckets[b][i + 1], buckets[b][i + 2], buckets[b][i + 2]);
    }
  }

  function draw(t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'source-over';
    ctx.clearRect(0, 0, cv.width, cv.height);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    (mode === 'lattice' ? lattice : rays)(t);
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'destination-in';
    ctx.drawImage(mask, 0, 0);
    ctx.globalCompositeOperation = 'source-over';
  }

  function tick(now) {
    raf = 0;
    if (!vis || document.hidden) return;
    if (now - last >= 33) { T += Math.min(now - last, 100) / 1000; last = now; draw(T); }
    raf = requestAnimationFrame(tick);
  }
  function play() { if (still || raf || !vis || document.hidden) return; last = performance.now(); raf = requestAnimationFrame(tick); }
  function stop() { if (raf) cancelAnimationFrame(raf); raf = 0; }

  function init() {
    measure(); draw(still ? 41 : 0); cv.classList.add('on'); cv.setAttribute('data-ready', '');
    if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { vis = e[0].isIntersecting; vis ? play() : stop(); }).observe(hero);
    document.addEventListener('visibilitychange', function () { document.hidden ? stop() : play(); });
    var redo = function () { cancelAnimationFrame(rz); rz = requestAnimationFrame(function () { if (hero.clientWidth !== W || hero.clientHeight !== H) { measure(); draw(T || 41); } }); };
    if ('ResizeObserver' in window) new ResizeObserver(redo).observe(hero); else addEventListener('resize', redo);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { measure(); draw(still ? 41 : T); });
    play();
  }
  var later = function () { (window.requestIdleCallback || function (f) { return setTimeout(f, 1); })(init, { timeout: 1500 }); };
  if (document.readyState === 'complete') later(); else addEventListener('load', later);
})();
