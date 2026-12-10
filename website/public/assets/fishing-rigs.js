(function () {
  var root = document.querySelector('[data-rigs-tool]');
  var dataEl = document.querySelector('[data-rigs-data]');
  if (!root || !dataEl) return;
  var rigs = [];
  try { rigs = JSON.parse(dataEl.textContent || '[]'); } catch (e) { return; }
  var sitEl = root.querySelector('[data-rig-sit]');
  var pickEl = root.querySelector('[data-rig-pick]');
  var outEl = root.querySelector('[data-rig-output]');
  var printBtn = root.querySelector('[data-rig-print]');

  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function populate() {
    var sit = sitEl.value;
    var filtered = sit === 'all' ? rigs : rigs.filter(function (r) { return r.situation === sit; });
    if (!filtered.length) filtered = rigs;
    var current = pickEl.value;
    pickEl.innerHTML = filtered.map(function (r) {
      return '<option value="' + esc(r.id) + '">' + esc(r.name) + ' (' + esc(r.water) + ')</option>';
    }).join('');
    if (filtered.some(function (r) { return r.id === current; })) {
      pickEl.value = current;
    }
    render();
  }

  function render() {
    var r = rigs.find(function (x) { return x.id === pickEl.value; }) || rigs[0];
    if (!r) return;
    var spLinks = r.species.map(function (p) {
      return '<a href="' + esc(p[1]) + '">' + esc(p[0]) + '</a>';
    }).join(', ');
    outEl.innerHTML =
      '<p class="fw-res-main"><strong>' + esc(r.name) + ' (' + esc(r.water) + ' — ' + esc(r.depth) + '):</strong> ' + esc(r.components) + '</p>' +
      '<p class="fw-res-sub"><strong>Knots:</strong> ' + esc(r.knots) + ' ' + esc(r.why) + '</p>' +
      '<p class="fw-res-sub"><strong>Common targets:</strong> ' + spLinks + ' · <a href="/tools/fishing-knots/">Knot steps</a> · <a href="/tools/fishing-sinker-weight-chart/">Sinker weights</a></p>';
  }

  sitEl.addEventListener('change', populate);
  pickEl.addEventListener('change', render);
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });
  render();
})();
