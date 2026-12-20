/* Operator Network — motion for the Wrapped sections: cards rise in as they
   scroll into view, and numbers count up. Nothing moves for reduced motion,
   and nothing is hidden unless this script runs. */
(function () {
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (still || !('IntersectionObserver' in window)) return;
  document.documentElement.classList.add('w-ready');

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      e.target.classList.add('on');
      io.unobserve(e.target);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  [].slice.call(document.querySelectorAll('.w-in')).forEach(function (el) { io.observe(el); });

  function countUp(el) {
    var raw = el.getAttribute('data-count');
    var target = parseFloat(raw.replace(/[^0-9.]/g, ''));
    var suffix = raw.replace(/[0-9.,]/g, '');
    var comma = raw.indexOf(',') > -1;
    var t0 = null, dur = 1600;
    function fmt(n) { n = Math.round(n); return comma ? n.toLocaleString('en-US') : String(n); }
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 4);
      el.textContent = fmt(target * e) + suffix;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  var io2 = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      countUp(e.target);
      io2.unobserve(e.target);
    });
  }, { threshold: 0.5 });
  [].slice.call(document.querySelectorAll('[data-count]')).forEach(function (el) { io2.observe(el); });
})();
