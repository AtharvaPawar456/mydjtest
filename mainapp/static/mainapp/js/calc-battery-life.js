/* Battery life calculator: live results (Task 22, CT-04). The form also works without JS. */
(function () {
  var f = document.getElementById('calc-form'); if (!f) return;
  function $(id) { return document.getElementById(id); }
  function num(n) { var v = f.elements[n].value.trim(); return v === '' ? NaN : +v; }
  function r(x, d) { var p = Math.pow(10, d); return Math.round(x * p) / p; }
  function show(err) {
    $('out-error').hidden = !err; $('out-error').textContent = err || ''; $('out-ok').hidden = !!err;
  }
  function calc() {
    var cap = num('cap'), load = num('load'), u = num('usable');
    if ([cap, load, u].some(isNaN)) return show('Enter a number in every box.');
    if (load <= 0) return show('Load current must be more than 0 mA.');
    if (!(u > 0 && u <= 100)) return show('Usable capacity must be between 1 and 100 %.');
    var h = cap * u / 100 / load;
    $('out-hours').textContent = r(h, 2);
    $('out-days').textContent = Math.floor(h / 24);
    $('out-rem').textContent = r(h % 24, 1);
    show('');
    history.replaceState(null, '', '?' + new URLSearchParams(new FormData(f)));
  }
  f.addEventListener('input', calc);
})();
