/* Named logo carousel: ~32 px/s, paused on hover, focus, the toggle, offscreen ([data-demo] -> .run). */
(function () {
  var PXS = 32;
  function pace() {
    document.querySelectorAll('[data-marquee]').forEach(function (m) {
      var list = m.querySelector('.mq-list');
      if (list) m.style.setProperty('--dur', (list.getBoundingClientRect().width / PXS).toFixed(1) + 's');
    });
  }
  if (document.documentElement.classList.contains('motion')) {
    pace();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(pace);
    addEventListener('resize', pace);
  }
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest ? ev.target.closest('[data-mq-toggle]') : null;
    if (!b) return;
    var m = b.closest('[data-marquee]'), on = b.getAttribute('aria-pressed') !== 'true';
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
    m.classList.toggle('paused', on);
  });
})();
