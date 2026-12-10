(function () {
  var root = document.querySelector('[data-measure-tool]');
  if (!root) return;
  var methodEl = root.querySelector('[data-meas-method]');
  var valEl = root.querySelector('[data-meas-val]');
  var unitEl = root.querySelector('[data-meas-unit]');
  var ruleEl = root.querySelector('[data-meas-rule]');
  var aEl = root.querySelector('[data-meas-a]');
  var bEl = root.querySelector('[data-meas-b]');
  var outEl = root.querySelector('[data-meas-output]');
  var printBtn = root.querySelector('[data-meas-print]');

  var METHODS = {
    tl: {
      name: 'Total Length (TL)',
      how: 'Lay the fish flat on a rigid board with mouth closed, squeeze tail lobes together, and read straight-line distance from snout tip to farthest tail tip.'
    },
    fl: {
      name: 'Fork Length (FL)',
      how: 'Lay the fish flat with mouth closed and read the straight-line distance from the tip of the snout/jaw to the inside center of the tail fork.'
    },
    ljfl: {
      name: 'Lower Jaw Fork Length (LJFL)',
      how: 'Measure in a straight line (never along body curve) from the anterior tip of the lower jaw to the center fork of the tail (50 CFR § 635.2).'
    },
    cfl: {
      name: 'Curved Fork Length (CFL)',
      how: 'Use a flexible tape from the tip of the upper jaw along the body contour over the top of the pectoral fin and caudal keel to the tail fork (50 CFR § 635.2).'
    }
  };

  function render() {
    var m = METHODS[methodEl.value] || METHODS.tl;
    var val = parseFloat(valEl.value);
    if (!isFinite(val) || val <= 0) {
      outEl.innerHTML = '<p class="fw-res-main">Enter a valid fish length above 0.</p>';
      return;
    }
    var unit = unitEl.value;
    var inches = unit === 'in' ? val : (val / 2.54);
    var cm = unit === 'in' ? (val * 2.54) : val;
    var mm = cm * 10;

    var main = '<strong>' + inches.toFixed(2) + ' in = ' + cm.toFixed(2) + ' cm (' + Math.round(mm) + ' mm)</strong> — ' + m.name;
    var rule = ruleEl.value;
    var a = parseFloat(aEl.value);
    var b = parseFloat(bEl.value);
    var verdict = '';
    if (rule === 'min' && isFinite(a)) {
      verdict = val >= a
        ? ' <strong>Legal minimum met</strong> (' + val + ' ' + unit + ' &ge; ' + a + ' ' + unit + ').'
        : ' <strong>Under minimum — release immediately</strong> (' + val + ' ' + unit + ' &lt; ' + a + ' ' + unit + ').';
    } else if (rule === 'harvest-slot' && isFinite(a) && isFinite(b)) {
      var lo = Math.min(a, b), hi = Math.max(a, b);
      verdict = (val >= lo && val <= hi)
        ? ' <strong>Inside harvest slot (' + lo + '–' + hi + ' ' + unit + ')</strong> — legal to retain (check bag limit).'
        : ' <strong>Outside harvest slot (' + lo + '–' + hi + ' ' + unit + ')</strong> — release immediately.';
    } else if (rule === 'protect-slot' && isFinite(a) && isFinite(b)) {
      var plo = Math.min(a, b), phi = Math.max(a, b);
      verdict = (val >= plo && val <= phi)
        ? ' <strong>Inside protected slot (' + plo + '–' + phi + ' ' + unit + ')</strong> — release immediately.'
        : ' <strong>Outside protected slot (' + plo + '–' + phi + ' ' + unit + ')</strong> — check bag &amp; over-slot allowance.';
    }

    outEl.innerHTML = '<p class="fw-res-main">' + main + verdict + '</p><p class="fw-res-sub">' + m.how + '</p>';
  }

  [methodEl, valEl, unitEl, ruleEl, aEl, bEl].forEach(function (el) {
    el.addEventListener('input', render);
    el.addEventListener('change', render);
  });
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });
  render();
})();
