(function () {
  var root = document.querySelector('[data-line-tool]');
  if (!root) return;

  var ratedYdEl = root.querySelector('[data-ls-rated-yd]');
  var ratedDiaEl = root.querySelector('[data-ls-rated-dia]');
  var targetPresetEl = root.querySelector('[data-ls-target-preset]');
  var targetDiaEl = root.querySelector('[data-ls-target-dia]');
  var desiredMainEl = root.querySelector('[data-ls-desired-main]');
  var backDiaEl = root.querySelector('[data-ls-back-dia]');
  var outEl = root.querySelector('[data-ls-output]');
  var printBtn = root.querySelector('[data-ls-print]');

  // Standard reference diameters (mm) for quick presets; anglers can override exact spool box mm.
  var PRESETS = {
    'mono-4': 0.20, 'mono-6': 0.23, 'mono-8': 0.28, 'mono-10': 0.31, 'mono-12': 0.34, 'mono-15': 0.38, 'mono-20': 0.46, 'mono-30': 0.56,
    'braid-10': 0.15, 'braid-15': 0.19, 'braid-20': 0.23, 'braid-30': 0.28, 'braid-40': 0.32, 'braid-50': 0.36, 'braid-65': 0.41, 'braid-80': 0.43,
    'fluoro-8': 0.25, 'fluoro-10': 0.28, 'fluoro-12': 0.31, 'fluoro-15': 0.35, 'fluoro-20': 0.41
  };

  if (targetPresetEl) {
    targetPresetEl.addEventListener('change', function () {
      var d = PRESETS[targetPresetEl.value];
      if (d) { targetDiaEl.value = d.toFixed(2); render(); }
    });
  }

  function render() {
    var L1 = parseFloat(ratedYdEl.value);
    var d1 = parseFloat(ratedDiaEl.value);
    var d2 = parseFloat(targetDiaEl.value);
    var desired = parseFloat(desiredMainEl.value);
    var dBack = parseFloat(backDiaEl.value);

    if (!(L1 > 0 && d1 > 0 && d2 > 0)) {
      outEl.innerHTML = '<p class="small">Enter positive numbers for rated spool capacity and line diameters (mm).</p>';
      return;
    }

    // Pure spool volume scaling: L2 = L1 * (d1 / d2)^2
    var fullCapYd = L1 * Math.pow(d1 / d2, 2);
    var fullCapM = fullCapYd * 0.9144;

    var html =
      '<div class="fw-res-main"><strong>Estimated full-spool capacity: ' + Math.round(fullCapYd) + ' yd</strong> <span>(' + Math.round(fullCapM) + ' m)</span></div>' +
      '<p class="small">Formula: L₂ = ' + Math.round(L1) + ' × (' + d1.toFixed(2) + ' ÷ ' + d2.toFixed(2) + ')² = ' + Math.round(fullCapYd) + ' yd (keeps the spool filled to the standard 1/8-inch rim clearance).</p>';

    if (desired > 0 && dBack > 0) {
      var fracUsed = desired / fullCapYd;
      if (fracUsed >= 1) {
        html += '<p class="small"><strong>Backing check:</strong> Your desired ' + Math.round(desired) + ' yd exceeds the spool’s estimated ' + Math.round(fullCapYd) + ' yd capacity — use a shorter topshot, thinner line, or a larger reel spool.</p>';
      } else {
        var remainFrac = 1 - fracUsed;
        var backFullCap = L1 * Math.pow(d1 / dBack, 2);
        var backNeededYd = remainFrac * backFullCap;
        var backNeededM = backNeededYd * 0.9144;
        html +=
          '<p class="small"><strong>Mono backing needed before spooling ' + Math.round(desired) + ' yd mainline:</strong> <strong>' +
          Math.round(backNeededYd) + ' yd (' + Math.round(backNeededM) + ' m)</strong> of ' + dBack.toFixed(2) + ' mm backing. ' +
          'Join backing to braid with a <a href="/tools/fishing-knots/#knot-double-uni">Double Uni knot</a>.</p>';
      }
    }
    html +=
      '<div class="cw-calc-cta-inline">' +
      '<div class="cw-calc-cta-inline-copy">' +
      '<small>MATCHED SPOOLING GEAR</small>' +
      '<strong>Spool ' + Math.round(fullCapYd) + ' yd smoothly without line twist</strong>' +
      '<span>Keep steady tension while winding braid mainline and monofilament backing onto your reel arbor.</span>' +
      '</div>' +
      '<div class="cw-calc-cta-actions">' +
      '<a class="cw-calc-cta-btn" href="https://www.amazon.com/s?k=portable+fishing+line+spooler+winder+tension&tag=mediaatlas08-20&ascsubtag=castward_spool_winder" target="_blank" rel="sponsored nofollow noopener noreferrer" data-outbound="shopping">Shop Line Spooler ↗</a>' +
      '<a class="cw-calc-cta-btn secondary" href="https://www.amazon.com/s?k=braided+fishing+line+300+yard+spool&tag=mediaatlas08-20&ascsubtag=castward_spool_braid" target="_blank" rel="sponsored nofollow noopener noreferrer" data-outbound="shopping">Shop 300 yd Braid ↗</a>' +
      '</div></div>';
    outEl.innerHTML = html;
  }

  ['input', 'change'].forEach(function (ev) {
    [ratedYdEl, ratedDiaEl, targetDiaEl, desiredMainEl, backDiaEl].forEach(function (el) {
      if (el) el.addEventListener(ev, render);
    });
  });
  if (printBtn) {
    printBtn.addEventListener('click', function () { window.print(); });
  }
  render();
})();
