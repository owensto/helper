(function () {
  var root = document.querySelector('[data-yield-tool]');
  if (!root) return;
  var spEl = root.querySelector('[data-fy-species]');
  var wtEl = root.querySelector('[data-fy-weight]');
  var unitEl = root.querySelector('[data-fy-unit]');
  var outEl = root.querySelector('[data-fy-output]');
  var printBtn = root.querySelector('[data-fy-print]');
  var LB_TO_KG = 0.45359237;

  function render() {
    var opt = spEl.options[spEl.selectedIndex];
    var sk = parseFloat(opt.getAttribute('data-skinless')) || 40;
    var ed = parseFloat(opt.getAttribute('data-edible')) || 55;
    var label = opt.textContent.split(' — ')[0];
    var val = parseFloat(wtEl.value);
    if (!isFinite(val) || val <= 0) {
      outEl.innerHTML = '<p class="fw-res-main">Enter a whole fish weight greater than 0.</p>';
      return;
    }
    var lb = unitEl.value === 'kg' ? (val / LB_TO_KG) : val;
    var kg = lb * LB_TO_KG;
    var skLb = lb * (sk / 100);
    var skKg = kg * (sk / 100);
    var skOz = skLb * 16;
    var edLb = lb * (ed / 100);
    var edKg = kg * (ed / 100);
    var servings4oz = skOz / 4;

    outEl.innerHTML =
      '<p class="fw-res-main"><strong>' + lb.toFixed(1) + ' lb (' + kg.toFixed(2) + ' kg) whole ' + label + ':</strong> ' +
      '~' + skLb.toFixed(2) + ' lb (' + skKg.toFixed(2) + ' kg / ' + Math.round(skOz) + ' oz) skinless fillets (' + sk + '% FAO yield) · ' +
      '~' + edLb.toFixed(2) + ' lb (' + edKg.toFixed(2) + ' kg) total edible flesh (' + ed + '%).</p>' +
      '<p class="fw-res-sub">Equals about <strong>' + servings4oz.toFixed(1) + ' adult 4-oz raw servings</strong> from skinless fillets. Keep catch at or below 40&deg;F (4&deg;C), never leave unchilled over 2 hours (1 hour above 90&deg;F), and cook to 145&deg;F (63&deg;C) internal temperature.</p>';
  }

  spEl.addEventListener('change', render);
  wtEl.addEventListener('input', render);
  unitEl.addEventListener('change', render);
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });
  render();
})();
