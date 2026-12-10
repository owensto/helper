(function () {
  var box = document.querySelector('[data-drag-tool]');
  if (!box) return;
  var lbIn = box.querySelector('[data-drag-lb]');
  var pctSel = box.querySelector('[data-drag-pct]');
  var radSel = box.querySelector('[data-drag-radius]');
  var out = box.querySelector('[data-drag-output]');
  var printBtn = box.querySelector('[data-drag-print]');

  function render() {
    var lb = parseFloat(lbIn.value);
    if (isNaN(lb) || lb <= 0) return;
    var pct = parseFloat(pctSel.value) / 100;
    var rad = parseFloat(radSel.value);
    var baseLb = lb * pct;
    var baseOz = baseLb * 16;
    var baseKg = baseLb / 2.20462;
    var effLb = baseLb / rad;
    var effPct = (effLb / lb) * 100;

    var warn = '';
    if (effPct >= 55) {
      warn = '<p class="fw-res-sub" style="color:#8b1e1e"><strong>Caution at this spool radius:</strong> effective tension reaches <strong>' + effPct.toFixed(0) + '%</strong> of rated line strength—back drag off smoothly during a long run to protect knots.</p>';
    }

    out.innerHTML =
      '<p class="fw-res-main"><strong>Strike drag (' + lb + ' lb line @ ' + Math.round(pct * 100) + '%):</strong> ' + baseLb.toFixed(2) + ' lb (' + baseOz.toFixed(1) + ' oz / ' + baseKg.toFixed(2) + ' kg)</p>' +
      '<p class="fw-res-sub"><strong>Effective drag at ' + Math.round(rad * 100) + '% spool radius:</strong> ' + effLb.toFixed(2) + ' lb (' + effPct.toFixed(0) + '% of line test).</p>' +
      '<p class="fw-res-sub"><strong>Recommended safe window (25%–33%):</strong> ' + (lb * 0.25).toFixed(2) + ' lb to ' + (lb / 3).toFixed(2) + ' lb measured through all rod guides with a scale.</p>' +
      warn;
  }

  lbIn.addEventListener('input', render);
  pctSel.addEventListener('change', render);
  radSel.addEventListener('change', render);
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });
  render();
})();
