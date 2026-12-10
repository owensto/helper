(() => {
  const root = document.querySelector('[data-home-conditions]');
  if (!root) return;
  const card = root.querySelector('[data-home-card]'), status = root.querySelector('[data-home-status]'), results = root.querySelector('[data-home-results]');
  const stations = JSON.parse(root.querySelector('[data-home-stations]').textContent);
  const KEY = 'castward.places';
  const read = () => { try { const l = JSON.parse(localStorage.getItem(KEY) || '[]'); return Array.isArray(l) ? l.filter(p => Number.isFinite(p.lat) && Number.isFinite(p.lon) && typeof p.name === 'string') : []; } catch { return []; } };
  const save = p => { try { localStorage.setItem(KEY, JSON.stringify([p, ...read().filter(x => x.lat !== p.lat || x.lon !== p.lon)].slice(0, 6))); } catch {} };
  function conditions() {
    if (window.CastwardConditions) return Promise.resolve();
    const boot = document.querySelector('script[data-conditions-src]');
    return new Promise((resolve, reject) => { const s = document.createElement('script'); s.src = boot ? boot.dataset.conditionsSrc : '/assets/conditions.js'; s.onload = resolve; s.onerror = reject; document.head.append(s); });
  }
  function nearest(place) {
    const rad = Math.PI / 180;
    let best = null;
    for (const [name, path, lat, lon] of stations) {
      const a = Math.sin((lat - place.lat) * rad / 2) ** 2 + Math.cos(place.lat * rad) * Math.cos(lat * rad) * Math.sin((lon - place.lon) * rad / 2) ** 2, mi = 7918 * Math.asin(Math.sqrt(a));
      if (!best || mi < best.mi) best = {name, path, mi};
    }
    return best && best.mi <= 60 ? best : null;
  }
  async function show(place, remember = true) {
    results.replaceChildren();
    status.textContent = '';
    card.hidden = false;
    card.dataset.lat = place.lat; card.dataset.lon = place.lon; card.dataset.name = place.name;
    root.querySelector('[data-home-name]').textContent = place.name;
    const query = new URLSearchParams({lat: place.lat, lon: place.lon, name: place.name});
    root.querySelector('[data-home-weather]').href = '/tools/weather/#' + query;
    root.querySelector('[data-home-tides]').href = '/tools/tides/#' + query;
    const chart = root.querySelector('[data-home-chart]'), near = nearest(place);
    chart.hidden = !near;
    if (near) chart.innerHTML = '<a class="btn" href="' + near.path + '">45-day tide chart: ' + near.name.replace(/[<>&]/g, '') + '</a> · ' + Math.round(near.mi) + ' mi away';
    if (remember) save(place);
    const tides = card.querySelector('[data-card-tides]');
    try {
      await conditions();
      await window.CastwardConditions.loadCard(card);
      if (/unavailable/i.test(tides.textContent)) tides.textContent = 'No tide data for this place. Tides apply on the coast.';
      else {  // turn "Next high: <when> (<height>) · Next low: …" into two cards
        const line = tides.querySelector('p'), parts = line ? line.textContent.split(' · ').map(s => s.match(/^Next (high|low): (.+) \((.+)\)$/)) : [];
        if (parts.length === 2 && parts.every(Boolean)) {
          const box = document.createElement('div'); box.className = 'home-tide-chips';
          for (const m of parts) { const d = document.createElement('div'); d.className = 'home-tide-chip home-tide-' + m[1]; const s = document.createElement('small'); s.textContent = 'Next ' + m[1] + ' tide'; const b = document.createElement('strong'); b.textContent = m[2]; const h = document.createElement('span'); h.textContent = m[3]; d.append(s, b, h); box.append(d); }
          line.replaceWith(box);
        }
      }
    } catch { card.querySelector('[data-card-weather]').textContent = 'The forecast could not load. Use the full tool links below.'; }
  }
  root.querySelectorAll('[data-home-chips] button').forEach(b => b.addEventListener('click', () => show({lat: Number(b.dataset.lat), lon: Number(b.dataset.lon), name: b.dataset.name})));
  root.querySelector('[data-home-form]').addEventListener('submit', async e => {
    e.preventDefault();
    const q = root.querySelector('#home-place').value.trim();
    if (q.length < 2) return;
    status.textContent = 'Searching…';
    try {
      const r = await fetch('https://geocoding-api.open-meteo.com/v1/search?' + new URLSearchParams({name: q, count: 5, language: 'en', format: 'json'}));
      const list = ((await r.json()).results || []).map(p => ({lat: p.latitude, lon: p.longitude, name: [p.name, p.admin1, p.country].filter(Boolean).join(', ')}));
      if (!list.length) { status.textContent = 'No place found. Try a town name.'; return; }
      if (list.length === 1) { show(list[0]); return; }
      status.textContent = 'Choose a place:';
      results.replaceChildren(...list.map(p => { const b = document.createElement('button'); b.type = 'button'; b.textContent = p.name; b.addEventListener('click', () => show(p)); return b; }));
    } catch { status.textContent = 'The search could not load. Try again.'; }
  });
  root.querySelector('[data-home-locate]').addEventListener('click', () => {
    if (!navigator.geolocation) { status.textContent = 'Your browser does not give a location. Type a town.'; return; }
    status.textContent = 'Finding your location…';
    navigator.geolocation.getCurrentPosition(pos => show({lat: Math.round(pos.coords.latitude * 1000) / 1000, lon: Math.round(pos.coords.longitude * 1000) / 1000, name: 'Your location'}), () => { status.textContent = 'Location is off. Type a town.'; }, {timeout: 8000});
  });
  const last = read()[0];
  if (last) {  // a returning visitor sees their last place when the card scrolls into view
    if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); show(last, false); } }); io.observe(root); } else show(last, false);
  }
})();
