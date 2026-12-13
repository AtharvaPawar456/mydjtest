/* LED resistor calculator: live results (Task 22, CT-04). The form also works without JS. */
(function () {
  var f = document.getElementById('calc-form'); if (!f) return;
  var E12 = [1, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2];
  function $(id) { return document.getElementById(id); }
  function num(n) { var v = f.elements[n].value.trim(); return v === '' ? NaN : +v; }
  function t(x) { return String(parseFloat(x.toFixed(3))); }
  function r(x, d) { var p = Math.pow(10, d); return Math.round(x * p) / p; }
  function ohm(v) {
    if (v >= 1e9) return t(v / 1e9) + ' GΩ';
    if (v >= 1e6) return t(v / 1e6) + ' MΩ';
    if (v >= 1e3) return t(v / 1e3) + ' kΩ';
    return t(v) + ' Ω';
  }
  function e12(v) {
    for (var d = 0; d < 8; d++) for (var i = 0; i < 12; i++) {
      var s = r(E12[i] * Math.pow(10, d), 6); if (s >= v - 1e-9) return s;
    }
    return v;
  }
  function rating(w) {
    var R = [[0.125, '1/8 W'], [0.25, '1/4 W'], [0.5, '1/2 W'], [1, '1 W'], [2, '2 W'], [5, '5 W']];
    for (var i = 0; i < R.length; i++) if (w * 2 <= R[i][0]) return R[i][1];
    return 'more than 5 W — reduce the current or use several LEDs per resistor';
  }
  function show(err) {
    $('out-error').hidden = !err; $('out-error').textContent = err || ''; $('out-ok').hidden = !!err;
  }
  function calc() {
    var vs = num('vs'), vf = num('vf'), ma = num('ma'), n = Math.floor(num('n'));
    if ([vs, vf, ma, n].some(isNaN)) return show('Enter a number in every box.');
    if (n < 1) return show('Number of LEDs must be at least 1.');
    if (ma <= 0) return show('Current must be more than 0 mA.');
    var drop = vs - vf * n;
    if (drop <= 0) return show('The supply voltage must be higher than the total LED forward voltage.');
    var a = ma / 1000, R = drop / a, s = e12(R);
    $('out-r').textContent = ohm(R);
    $('out-std').textContent = ohm(s);
    $('out-ma').textContent = r(drop / s * 1000, 2);
    $('out-w').textContent = r(drop * a, 4);
    $('out-rating').textContent = rating(drop * a);
    show('');
    history.replaceState(null, '', '?' + new URLSearchParams(new FormData(f)));
  }
  f.addEventListener('input', calc);
})();
