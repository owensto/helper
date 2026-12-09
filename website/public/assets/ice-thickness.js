(function () {
  var root = document.querySelector('[data-ice-tool]');
  if (!root) return;
  var thickEl = root.querySelector('[data-ice-thick]');
  var unitEl = root.querySelector('[data-ice-unit]');
  var qualEl = root.querySelector('[data-ice-quality]');
  var outEl = root.querySelector('[data-ice-output]');
  var unitSpan = root.querySelector('[data-ice-unit-label]');
  var printBtn = root.querySelector('[data-ice-print]');

  var TIERS = [
    { min: 20, label: 'Heavy-duty truck with wheelhouse shelter', color: '#1b4d3e' },
    { min: 16, label: 'Heavy-duty truck', color: '#1b4d3e' },
    { min: 13, label: 'Medium truck', color: '#1b4d3e' },
    { min: 11, label: 'Medium SUV or small truck', color: '#245c44' },
    { min: 9,  label: 'Small car or SUV', color: '#245c44' },
    { min: 7,  label: 'Side-by-side ATV', color: '#3b6a30' },
    { min: 5,  label: 'Snowmobile or small ATV', color: '#3b6a30' },
    { min: 4,  label: 'Ice fishing or activities on foot', color: '#4d6f2a' }
  ];

  function fmt(n) { return (Math.round(n * 10) / 10).toFixed(1).replace(/\.0$/, ''); }

  function render() {
    var raw = parseFloat(thickEl.value);
    var unit = unitEl.value;
    var qual = qualEl.value;
    if (unitSpan) unitSpan.textContent = unit === 'cm' ? 'cm' : 'in';

    if (!(raw >= 0)) {
      outEl.innerHTML = '<p class="small">Enter a measured ice thickness above 0 to check Minnesota DNR guidelines.</p>';
      return;
    }

    var inches = unit === 'cm' ? raw / 2.54 : raw;
    var cm = inches * 2.54;

    if (qual === 'slush') {
      outEl.innerHTML =
        '<div class="fw-res-main" style="color:#8b1e1e"><strong>Stay off — unsafe ice conditions</strong></div>' +
        '<p class="small">Michigan DNR advises staying off ice with slush on top (indicating ice is not freezing from the bottom), and Wisconsin DNR warns that moving water, inlets, outlets, springs, and currents can thin ice unpredictably regardless of nearby thickness.</p>';
      return;
    }

    var effectiveIn = qual === 'white' ? inches / 2 : inches;
    var match = null;
    for (var i = 0; i < TIERS.length; i++) {
      if (effectiveIn >= TIERS[i].min) { match = TIERS[i]; break; }
    }

    var qualNote = qual === 'white'
      ? 'White (snow) ice is only about half as strong as new, clear ice — Minnesota DNR says to double all thickness guidelines. Your ' + fmt(inches) + ' in (' + fmt(cm) + ' cm) of white ice equals roughly ' + fmt(effectiveIn) + ' in of new, clear ice.'
      : 'Measured as new, clear blue ice: ' + fmt(inches) + ' in (' + fmt(cm) + ' cm).';

    if (!match) {
      var needWalk = qual === 'white' ? '8 in (20.3 cm) of white ice' : '4 in (10.2 cm) of new, clear ice';
      outEl.innerHTML =
        '<div class="fw-res-main" style="color:#8b1e1e"><strong>Stay off (below the 4-inch clear-ice foot minimum)</strong></div>' +
        '<p class="small">' + qualNote + ' You need at least ' + needWalk + ' before walking onto lake ice.</p>' +
        '<p class="small">Source: Minnesota DNR General Ice Thickness Guidelines. No ice is ever 100% safe.</p>';
      return;
    }

    var nextTier = null;
    for (var j = TIERS.length - 1; j >= 0; j--) {
      if (TIERS[j].min > effectiveIn) { nextTier = TIERS[j]; break; }
    }
    var nextMsg = nextTier
      ? 'Next threshold: ' + (qual === 'white' ? (nextTier.min * 2) + ' in white ice' : nextTier.min + ' in clear ice') + ' for ' + nextTier.label.toLowerCase() + '.'
      : 'Meets the top Minnesota DNR guideline tier (20"+ clear ice / 40"+ white ice). Always re-measure every 150 feet and avoid pressure ridges, inlets, and outlets.';

    outEl.innerHTML =
      '<div class="fw-res-main" style="color:' + match.color + '"><strong>Highest MN DNR tier reached: ' + match.label + '</strong></div>' +
      '<p class="small">' + qualNote + '</p>' +
      '<p class="small">' + nextMsg + ' Carry ice picks, a spud bar or auger, a lifejacket, rope, and a waterproof phone.</p>';
  }

  ['input', 'change'].forEach(function (ev) {
    thickEl.addEventListener(ev, render);
    unitEl.addEventListener(ev, render);
    qualEl.addEventListener(ev, render);
  });
  if (printBtn) {
    printBtn.addEventListener('click', function () { window.print(); });
  }
  render();
})();
