/* Voltage divider calculator: live results (Task 22, CT-04). The form also works without JS. */
(function () {
  var f = document.getElementById('calc-form'); if (!f) return;
  function $(id) { return document.getElementById(id); }
  function num(n) { var v = f.elements[n].value.trim(); return v === '' ? NaN : +v; }
  function r(x) { return Math.round(x * 1e4) / 1e4; }
  function show(err) {
    $('out-error').hidden = !err; $('out-error').textContent = err || ''; $('out-ok').hidden = !!err;
  }
  function calc() {
    var vin = num('vin'), r1 = num('r1'), r2 = num('r2');
    if ([vin, r1, r2].some(isNaN)) return show('Enter a number in every box.');
    if (r1 <= 0 || r2 <= 0) return show('Both resistors must be more than 0.');
    var tot = r1 + r2, ma = vin / tot;
    $('out-vout').textContent = r(vin * r2 / tot);
    $('out-ratio').textContent = r(r2 / tot);
    $('out-ma').textContent = r(ma);
    $('out-mw').textContent = r(vin * ma);
    show('');
    history.replaceState(null, '', '?' + new URLSearchParams(new FormData(f)));
  }
  f.addEventListener('input', calc);
})();
