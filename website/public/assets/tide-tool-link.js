(() => {
  const data = document.querySelector('[data-tool-stations]'), output = document.querySelector('[data-conditions-output]');
  if (!data || !output) return;
  const stations = JSON.parse(data.textContent), rad = Math.PI / 180;
  function update() {
    const q = new URLSearchParams(location.search || (location.hash.startsWith('#') ? location.hash.slice(1) : '')), lat = Number(q.get('lat')), lon = Number(q.get('lon'));
    const old = output.parentNode.querySelector('.tool-station-link');
    if (!q.get('lat') || !Number.isFinite(lat) || !Number.isFinite(lon)) { if (old) old.remove(); return; }
    let best = null;
    for (const [name, path, la, lo] of stations) {
      const a = Math.sin((la - lat) * rad / 2) ** 2 + Math.cos(lat * rad) * Math.cos(la * rad) * Math.sin((lo - lon) * rad / 2) ** 2, mi = 7918 * Math.asin(Math.sqrt(a));
      if (!best || mi < best.mi) best = {name, path, mi};
    }
    if (!best || best.mi > 60) { if (old) old.remove(); return; }
    if (old && old.dataset.path === best.path) return;
    if (old) old.remove();
    const p = document.createElement('p'), a = document.createElement('a');
    p.className = 'tool-station-link'; p.dataset.path = best.path;
    a.className = 'btn'; a.href = best.path; a.textContent = '45-day tide chart: ' + best.name + ' ↗';
    p.append(a, ' ' + Math.round(best.mi) + ' mi from this place');
    output.before(p);
  }
  new MutationObserver(update).observe(output, {childList: true});
  update();
})();
