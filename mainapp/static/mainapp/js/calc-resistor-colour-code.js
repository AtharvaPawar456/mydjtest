/* Resistor colour code calculator: live results (Task 22, CT-04). The form also works without JS. */
(function () {
  var f = document.getElementById('calc-form'); if (!f) return;
  var C = ['black', 'brown', 'red', 'orange', 'yellow', 'green', 'blue', 'violet', 'grey', 'white'];
  var M = { gold: 0.1, silver: 0.01 };
  C.forEach(function (c, i) { M[c] = Math.pow(10, i); });
  var T = { brown: 1, red: 2, green: 0.5, blue: 0.25, violet: 0.1, grey: 0.05, gold: 5, silver: 10 };
  var S = { black: '#111827', brown: '#7c4a1e', red: '#dc2626', orange: '#f97316', yellow: '#facc15', green: '#16a34a',
    blue: '#2563eb', violet: '#7c3aed', grey: '#9ca3af', white: '#f8fafc', gold: '#c9a227', silver: '#c0c0c0' };
  function $(id) { return document.getElementById(id); }
  function t(x) { return String(parseFloat(x.toFixed(3))); }
  function r6(x) { return Math.round(x * 1e6) / 1e6; }
  function ohm(v) {
    if (v >= 1e9) return t(v / 1e9) + ' GΩ';
    if (v >= 1e6) return t(v / 1e6) + ' MΩ';
    if (v >= 1e3) return t(v / 1e3) + ' kΩ';
    return t(v) + ' Ω';
  }
  function val(n) { return f.elements[n].value; }
  function calc(e) {
    var five = val('bands') === '5';
    $('d3-wrap').style.display = five ? '' : 'none';
    var bands = [val('d1'), val('d2')].concat(five ? [val('d3')] : [], [val('m'), val('t')]);
    var digits = bands.slice(0, five ? 3 : 2).map(function (c) { return C.indexOf(c); }).join('');
    var ohms = r6(parseInt(digits, 10) * M[val('m')]), p = T[val('t')];
    $('out-value').textContent = ohm(ohms);
    $('out-tol').textContent = p;
    $('out-min').textContent = ohm(r6(ohms * (1 - p / 100)));
    $('out-max').textContent = ohm(r6(ohms * (1 + p / 100)));
    var box = document.querySelector('[data-band]').parentNode, html = '';
    bands.forEach(function (c) {
      html += '<span data-band class="mx-1.5 h-full w-3 ring-1 ring-black/10" style="background:' + S[c] + '"></span>';
    });
    box.innerHTML = html;
    if (e) history.replaceState(null, '', '?' + new URLSearchParams(new FormData(f)));
  }
  f.addEventListener('change', calc);
  calc();
})();
