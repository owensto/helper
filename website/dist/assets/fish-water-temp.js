(function () {
  var box = document.querySelector('[data-wt-tool]');
  if (!box) return;
  var dataEl = box.querySelector('[data-wt-data]');
  var tempIn = box.querySelector('[data-wt-temp]');
  var unitSel = box.querySelector('[data-wt-unit]');
  var groupSel = box.querySelector('[data-wt-group]');
  var out = box.querySelector('[data-wt-output]');
  var printBtn = box.querySelector('[data-wt-print]');
  var rows = Array.prototype.slice.call(document.querySelectorAll('[data-wt-row]'));
  var species = [];
  try { species = JSON.parse(dataEl.textContent); } catch (e) { return; }

  function esc(s) {
    return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function render() {
    var val = parseFloat(tempIn.value);
    if (isNaN(val)) return;
    var tempF = unitSel.value === 'C' ? (val * 9 / 5) + 32 : val;
    var tempC = (tempF - 32) * 5 / 9;
    var grp = groupSel.value;

    var spawning = [];
    var feeding = [];
    species.forEach(function (sp) {
      if (grp !== 'all' && sp.group !== grp) return;
      if (tempF >= sp.spawnMin && tempF <= sp.spawnMax) spawning.push(sp.name);
      if (tempF >= sp.feedMin && tempF <= sp.feedMax) feeding.push(sp.name);
    });

    rows.forEach(function (tr) {
      var rg = tr.getAttribute('data-group');
      var show = (grp === 'all' || rg === grp);
      tr.style.display = show ? '' : 'none';
    });

    var alertHtml = '';
    if (tempF >= 70) {
      alertHtml = '<div class="fw-alert"><strong>Coldwater caution (&ge;70°F / 21.1°C):</strong> Rainbow trout need water constantly below 70°F (MDC), brown trout waters generally stay below 70°F (MDC), and burbot typically need water below 70°F in summer (MN DNR). Check state river restrictions such as Montana FWP Hoot Owl hours (2:00 p.m.–midnight) and consider targeting warmwater fish instead.</div>';
    }

    out.innerHTML =
      '<p class="fw-res-main"><strong>Water temperature:</strong> ' + tempF.toFixed(1) + '°F (' + tempC.toFixed(1) + '°C)</p>' +
      '<p class="fw-res-sub"><strong>In spawning window (' + spawning.length + '):</strong> ' + (spawning.length ? esc(spawning.join(', ')) : 'None in this filter at ' + tempF.toFixed(0) + '°F') + '.</p>' +
      '<p class="fw-res-sub"><strong>In preferred / active range (' + feeding.length + '):</strong> ' + (feeding.length ? esc(feeding.join(', ')) : 'Few active species in this filter at ' + tempF.toFixed(0) + '°F') + '.</p>' +
      alertHtml;
  }

  tempIn.addEventListener('input', render);
  unitSel.addEventListener('change', function () {
    var v = parseFloat(tempIn.value);
    if (!isNaN(v)) {
      if (unitSel.value === 'C') {
        tempIn.min = '0'; tempIn.max = '35'; tempIn.value = ((v - 32) * 5 / 9).toFixed(1);
      } else {
        tempIn.min = '32'; tempIn.max = '95'; tempIn.value = Math.round((v * 9 / 5) + 32);
      }
    }
    render();
  });
  groupSel.addEventListener('change', render);
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });
  render();
})();
