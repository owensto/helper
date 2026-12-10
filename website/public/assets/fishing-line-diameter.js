(function () {
  var box = document.querySelector('[data-diam-tool]');
  if (!box) return;
  var typeSel = box.querySelector('[data-diam-type]');
  var lbSel = box.querySelector('[data-diam-lb]');
  var customIn = box.querySelector('[data-diam-custom]');
  var unitSel = box.querySelector('[data-diam-unit]');
  var out = box.querySelector('[data-diam-output]');
  var printBtn = box.querySelector('[data-diam-print]');

  var TABLE = {
    4:  { mono: 0.20, fluoro: 0.18, braid: null, eq: 'Not standard in braid', igfa: '2 kg (4 lb) — ceiling 4.41 lb' },
    6:  { mono: 0.23, fluoro: 0.21, braid: 0.12, eq: '1–2 lb monofilament', igfa: '3 kg (6 lb) — ceiling 6.61 lb' },
    8:  { mono: 0.28, fluoro: 0.25, braid: 0.13, eq: '2 lb monofilament', igfa: '4 kg (8 lb) — ceiling 8.82 lb' },
    10: { mono: 0.30, fluoro: 0.28, braid: 0.15, eq: '2–4 lb monofilament', igfa: '6 kg (12 lb class is next above 10 lb)' },
    12: { mono: 0.33, fluoro: 0.31, braid: 0.17, eq: '4 lb monofilament', igfa: '6 kg (12 lb) — ceiling 13.23 lb' },
    15: { mono: 0.38, fluoro: 0.35, braid: 0.19, eq: '4 lb monofilament', igfa: '8 kg (16 lb) — ceiling 17.64 lb' },
    20: { mono: 0.46, fluoro: 0.41, braid: 0.23, eq: '6 lb monofilament', igfa: '10 kg (20 lb) — ceiling 22.05 lb' },
    30: { mono: 0.56, fluoro: 0.50, braid: 0.28, eq: '8 lb monofilament', igfa: '15 kg (30 lb) — ceiling 33.07 lb' },
    40: { mono: 0.61, fluoro: 0.56, braid: 0.32, eq: '10–12 lb monofilament', igfa: '24 kg (50 lb class is next above 40 lb)' },
    50: { mono: 0.70, fluoro: 0.65, braid: 0.36, eq: '12 lb monofilament', igfa: '24 kg (50 lb) — ceiling 52.91 lb' },
    65: { mono: 0.78, fluoro: 0.74, braid: 0.41, eq: '15–17 lb monofilament', igfa: '37 kg (80 lb class is next above 65 lb)' },
    80: { mono: 0.90, fluoro: 0.85, braid: 0.43, eq: '18–20 lb monofilament', igfa: '37 kg (80 lb) — ceiling 81.57 lb' }
  };

  var NAMES = { braid: 'Braided Line', mono: 'Monofilament', fluoro: 'Fluorocarbon' };

  function nearestMono(mm) {
    var bestLb = 4, bestDiff = 999;
    Object.keys(TABLE).forEach(function (k) {
      var d = Math.abs(TABLE[k].mono - mm);
      if (d < bestDiff) { bestDiff = d; bestLb = Number(k); }
    });
    return bestLb + ' lb mono (~' + TABLE[bestLb].mono.toFixed(2) + ' mm)';
  }

  function render() {
    var raw = parseFloat(customIn.value);
    if (!isNaN(raw) && raw > 0) {
      var mm = unitSel.value === 'in' ? raw * 25.4 : raw;
      var inches = mm / 25.4;
      out.innerHTML =
        '<p class="fw-res-main"><strong>Exact conversion:</strong> ' + mm.toFixed(3) + ' mm = ' + inches.toFixed(4) + ' in</p>' +
        '<p class="fw-res-sub"><strong>Closest typical monofilament thickness:</strong> ' + nearestMono(mm) + '.</p>' +
        '<p class="fw-res-sub">Use ' + mm.toFixed(2) + ' mm in the <a href="/tools/fishing-line-spool-calculator/">line spool calculator</a> to compute exact reel yardage and mono backing.</p>';
      return;
    }

    var t = typeSel.value;
    var lb = Number(lbSel.value);
    var row = TABLE[lb];
    if (!row) return;
    var mmVal = row[t];
    if (mmVal === null) {
      out.innerHTML =
        '<p class="fw-res-main"><strong>' + lb + ' lb ' + NAMES[t] + ':</strong> Not a standard braided line size.</p>' +
        '<p class="fw-res-sub">Most ultralight braided lines start at 6 lb (~0.12 mm) or 8 lb (~0.13 mm). Select 6 lb+ for braid or switch to Monofilament/Fluorocarbon.</p>';
      return;
    }
    var inVal = mmVal / 25.4;
    var extra = t === 'braid'
      ? 'Packs similarly to <strong>' + row.eq + '</strong> on a reel spool (check exact mm on your spool box).'
      : 'Equivalent typical braid at this diameter is substantially higher pound-test—verify your rod blank rating before stepping up.';
    out.innerHTML =
      '<p class="fw-res-main"><strong>' + lb + ' lb ' + NAMES[t] + ':</strong> typical diameter ~' + mmVal.toFixed(2) + ' mm (' + inVal.toFixed(4) + ' in)</p>' +
      '<p class="fw-res-sub">' + extra + '</p>' +
      '<p class="fw-res-sub"><strong>Nearest IGFA line class:</strong> ' + row.igfa + '.</p>';
  }

  typeSel.addEventListener('change', function () { customIn.value = ''; render(); });
  lbSel.addEventListener('change', function () { customIn.value = ''; render(); });
  customIn.addEventListener('input', render);
  unitSel.addEventListener('change', render);
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });
  render();
})();
