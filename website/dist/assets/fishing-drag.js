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

    var scaleQuery = encodeURIComponent(lb >= 40 ? 'digital hanging fishing drag scale 50 lb saltwater' : 'digital fishing drag scale spring scale 25 lb');
    var lineQuery = encodeURIComponent(Math.round(lb) + ' lb braided fishing line fluorocarbon leader');
    var ctaHtml =
      '<div class="cw-calc-cta-inline">' +
      '<div class="cw-calc-cta-inline-copy">' +
      '<small>MATCHED FOR ' + Math.round(lb) + ' LB SETUP</small>' +
      '<strong>Dial in ' + baseLb.toFixed(1) + ' lb strike drag accurately</strong>' +
      '<span>Test through your rigged rod guides with a hanging drag scale and fresh ' + Math.round(lb) + ' lb line or leader.</span>' +
      '</div>' +
      '<div class="cw-calc-cta-actions">' +
      '<a class="cw-calc-cta-btn" href="https://www.amazon.com/s?k=' + scaleQuery + '&tag=mediaatlas08-20&ascsubtag=castward_drag_scale" target="_blank" rel="sponsored nofollow noopener noreferrer" data-outbound="shopping">Shop Drag Scale ↗</a>' +
      '<a class="cw-calc-cta-btn secondary" href="https://www.amazon.com/s?k=' + lineQuery + '&tag=mediaatlas08-20&ascsubtag=castward_drag_line" target="_blank" rel="sponsored nofollow noopener noreferrer" data-outbound="shopping">Shop ' + Math.round(lb) + ' lb Line ↗</a>' +
      '</div></div>';

    out.innerHTML =
      '<p class="fw-res-main"><strong>Strike drag (' + lb + ' lb line @ ' + Math.round(pct * 100) + '%):</strong> ' + baseLb.toFixed(2) + ' lb (' + baseOz.toFixed(1) + ' oz / ' + baseKg.toFixed(2) + ' kg)</p>' +
      '<p class="fw-res-sub"><strong>Effective drag at ' + Math.round(rad * 100) + '% spool radius:</strong> ' + effLb.toFixed(2) + ' lb (' + effPct.toFixed(0) + '% of line test).</p>' +
      '<p class="fw-res-sub"><strong>Recommended safe window (25%–33%):</strong> ' + (lb * 0.25).toFixed(2) + ' lb to ' + (lb / 3).toFixed(2) + ' lb measured through all rod guides with a scale.</p>' +
      warn +
      ctaHtml;
  }

  lbIn.addEventListener('input', render);
  pctSel.addEventListener('change', render);
  radSel.addEventListener('change', render);
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });
  render();
})();
