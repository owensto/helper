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

  var RIG_GEAR = {
    'texas-rig': { label: 'EWG Worm Hooks & Bullet Weights', q: 'ewg worm hooks tungsten bullet weights texas rig kit' },
    'carolina-rig': { label: 'Egg Sinkers, Glass Beads & Swivels', q: 'carolina rig fishing kit egg sinkers beads brass swivels' },
    'drop-shot': { label: 'Drop Shot Hooks & Cylinder Weights', q: 'drop shot fishing hooks finesse weights assortment kit' },
    'slip-bobber': { label: 'Slip Bobber Float & Stop Knot Kit', q: 'slip bobber fishing float kit bobber stops beads' },
    'bobber-split-shot': { label: 'Clip-On Floats & Split Shot Kit', q: 'fishing bobbers split shot sinkers bait hooks kit' },
    'fish-finder': { label: 'Pyramid / Egg Sinkers & Sinker Slides', q: 'fish finder rig sinker slides pyramid sinkers saltwater kit' },
    'hi-lo': { label: 'Saltwater Hi-Lo Rig & Circle Hooks', q: 'saltwater hi lo bottom fishing rig inline circle hooks' },
    'popping-cork': { label: 'Weighted Popping Cork & Jigheads', q: 'weighted popping cork inshore saltwater fishing jigheads' }
  };

  function render() {
    var r = rigs.find(function (x) { return x.id === pickEl.value; }) || rigs[0];
    if (!r) return;
    var spLinks = r.species.map(function (p) {
      return '<a href="' + esc(p[1]) + '">' + esc(p[0]) + '</a>';
    }).join(', ');
    var g = RIG_GEAR[r.id] || { label: r.name + ' Terminal Tackle Kit', q: r.name + ' fishing tackle kit' };
    var ctaHtml =
      '<div class="cw-calc-cta-inline">' +
      '<div class="cw-calc-cta-inline-copy">' +
      '<small>MATCHED TERMINAL TACKLE</small>' +
      '<strong>' + esc(g.label) + '</strong>' +
      '<span>Build this exact ' + esc(r.name) + ' setup with matched hooks, sinkers, and swivels.</span>' +
      '</div>' +
      '<div class="cw-calc-cta-actions">' +
      '<a class="cw-calc-cta-btn" href="https://www.amazon.com/s?k=' + encodeURIComponent(g.q) + '&tag=mediaatlas08-20&ascsubtag=castward_rigs_' + encodeURIComponent(r.id) + '" target="_blank" rel="sponsored nofollow noopener noreferrer" data-outbound="shopping">Check Kit on Amazon ↗</a>' +
      '</div></div>';
    outEl.innerHTML =
      '<p class="fw-res-main"><strong>' + esc(r.name) + ' (' + esc(r.water) + ' — ' + esc(r.depth) + '):</strong> ' + esc(r.components) + '</p>' +
      '<p class="fw-res-sub"><strong>Knots:</strong> ' + esc(r.knots) + ' ' + esc(r.why) + '</p>' +
      '<p class="fw-res-sub"><strong>Common targets:</strong> ' + spLinks + ' · <a href="/tools/fishing-knots/">Knot steps</a> · <a href="/tools/fishing-sinker-weight-chart/">Sinker weights</a></p>' +
      ctaHtml;
  }

  sitEl.addEventListener('change', populate);
  pickEl.addEventListener('change', render);
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });
  render();
})();
