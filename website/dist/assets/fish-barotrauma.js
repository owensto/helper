(function () {
  var root = document.querySelector('[data-baro-tool]');
  if (!root) return;
  var depthEl = root.querySelector('[data-baro-depth]');
  var unitEl = root.querySelector('[data-baro-unit]');
  var regEl = root.querySelector('[data-baro-region]');
  var outEl = root.querySelector('[data-baro-output]');
  var printBtn = root.querySelector('[data-baro-print]');

  var RULES = {
    sa: 'South Atlantic Federal (50 CFR § 622.188): Descending device required on board and ready for use (min 16 oz / 454 g weight & min 60 ft / 18.3 m line), plus blunt dehooking tool.',
    fl: 'Florida State Waters (FWC): Descending device or venting tool rigged and ready for use (effective April 1, 2023), plus dehooking tool and non-stainless circle hooks for natural bait.',
    gulf: 'Gulf Federal Waters (50 CFR § 622.30): Non-stainless circle hooks (natural bait) and dehooking tool are permanent; § 622.30(c) DESCEND Act provision notes an effective end date of Jan 14, 2026—verify current NOAA Gulf bulletins and state rules.',
    or: 'Oregon Ocean (ODFW 2026 Regs): Functional descending device required on board all ocean groundfish/halibut vessels; mandatory use on any rockfish released seaward of 30 fathoms (180 ft).',
    ak: 'Alaska Saltwater (ADF&G): Carry and use a deepwater release mechanism for released rockfish (ADF&G reports 98% yelloweye survival at depth vs 22% at the surface).'
  };

  function render() {
    var raw = parseFloat(depthEl.value);
    if (!isFinite(raw) || raw <= 0) {
      outEl.innerHTML = '<p class="fw-res-main">Enter a positive capture depth.</p>';
      return;
    }
    var unit = unitEl.value;
    var ft = unit === 'ft' ? raw : (unit === 'fm' ? raw * 6.0 : raw / 0.3048);
    var fm = ft / 6.0;
    var m = ft * 0.3048;
    var atm = 1.0 + (ft / 33.0);

    var main = '<strong>' + Math.round(ft) + ' ft (' + fm.toFixed(1) + ' fathoms / ' + m.toFixed(1) + ' m):</strong> '
      + atm.toFixed(2) + ' atm ambient pressure — ' + atm.toFixed(2) + '&times; swim-bladder gas expansion at the surface.';
    var ruleTxt = RULES[regEl.value] || RULES.sa;
    if (regEl.value === 'or' && fm >= 30) {
      ruleTxt += ' At ' + fm.toFixed(1) + ' fathoms (&ge; 30 fathoms), Oregon requires using the descending device on every released rockfish.';
    }
    outEl.innerHTML = '<p class="fw-res-main">' + main + '</p><p class="fw-res-sub">' + ruleTxt + '</p>';
  }

  [depthEl, unitEl, regEl].forEach(function (el) {
    el.addEventListener('input', render);
    el.addEventListener('change', render);
  });
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });
  render();
})();
