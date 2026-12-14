(() => {
  const root = document.querySelector('[data-home-conditions]');
  if (!root) return;
  const card = root.querySelector('[data-home-card]'),
    status = root.querySelector('[data-home-status]'),
    results = root.querySelector('[data-home-results]');
  const stations = JSON.parse(root.querySelector('[data-home-stations]').textContent);
  const KEY = 'castward.places';
  const read = () => {
    try {
      const l = JSON.parse(localStorage.getItem(KEY) || '[]');
      return Array.isArray(l) ? l.filter(p => Number.isFinite(p.lat) && Number.isFinite(p.lon) && typeof p.name === 'string') : [];
    } catch { return []; }
  };
  const save = p => {
    try {
      localStorage.setItem(KEY, JSON.stringify([p, ...read().filter(x => x.lat !== p.lat || x.lon !== p.lon)].slice(0, 6)));
    } catch {}
  };
  function conditions() {
    if (window.CastwardConditions) return Promise.resolve();
    const boot = document.querySelector('script[data-conditions-src]');
    return new Promise((resolve, reject) => {
      const s = document.createElement('script');
      s.src = boot ? boot.dataset.conditionsSrc : '/assets/conditions.js';
      s.onload = resolve;
      s.onerror = reject;
      document.head.append(s);
    });
  }
  function nearest(place) {
    const rad = Math.PI / 180;
    let best = null;
    for (const [name, path, lat, lon] of stations) {
      const a = Math.sin((lat - place.lat) * rad / 2) ** 2 + Math.cos(place.lat * rad) * Math.cos(lat * rad) * Math.sin((lon - place.lon) * rad / 2) ** 2;
      const mi = 7918 * Math.asin(Math.sqrt(Math.min(1, a)));
      if (!best || mi < best.mi) best = { name, path, mi };
    }
    return best && best.mi <= 150 ? best : null;
  }
  async function resolveZipOrPlace(q) {
    // Support any 5-digit U.S. ZIP code directly via Zippopotam.us
    const zipMatch = /^(\d{5})(?:-\d{4})?$/.exec(q.trim());
    if (zipMatch) {
      try {
        const zr = await fetch('https://api.zippopotam.us/us/' + zipMatch[1], { signal: AbortSignal.timeout(8000) });
        if (zr.ok) {
          const zd = await zr.json();
          const p = (zd.places || [])[0];
          if (p && p.latitude && p.longitude) {
            return [{
              lat: Number(p.latitude),
              lon: Number(p.longitude),
              name: `${p['place name']}, ${p['state abbreviation']} (${zipMatch[1]})`,
            }];
          }
        }
      } catch {}
    }
    const r = await fetch('https://geocoding-api.open-meteo.com/v1/search?' + new URLSearchParams({ name: q, count: 6, language: 'en', format: 'json' }));
    return ((await r.json()).results || []).map(p => ({
      lat: p.latitude,
      lon: p.longitude,
      name: [p.name, p.admin1, p.country].filter(Boolean).join(', '),
    }));
  }
  async function show(place, remember = true) {
    results.replaceChildren();
    status.textContent = '';
    card.hidden = false;
    card.dataset.lat = place.lat;
    card.dataset.lon = place.lon;
    card.dataset.name = place.name;
    root.querySelector('[data-home-name]').textContent = place.name;
    const query = new URLSearchParams({ lat: place.lat, lon: place.lon, name: place.name });
    root.querySelector('[data-home-weather]').href = '/tools/weather/#' + query;
    root.querySelector('[data-home-tides]').href = '/tools/tides/#' + query;
    const chart = root.querySelector('[data-home-chart]');
    const curveBox = root.querySelector('[data-card-curve]');
    const biteEl = root.querySelector('[data-home-bite]');
    if (curveBox) { curveBox.hidden = true; curveBox.replaceChildren(); }
    if (biteEl) { biteEl.hidden = true; biteEl.textContent = ''; }
    const near = nearest(place);
    chart.hidden = !near;
    if (near) {
      const distTxt = near.mi < 1 ? 'At this station' : Math.round(near.mi) + ' mi away';
      chart.innerHTML = '<a class="btn" href="' + near.path + '">45-day tide chart: ' + near.name.replace(/[<>&]/g, '') + '</a><span class="hc-dist-tag">' + distTxt + '</span>';
    }
    if (remember) save(place);
    const tidesEl = card.querySelector('[data-card-tides]');
    try {
      await conditions();
      await window.CastwardConditions.loadCard(card);
      // Compute transparent live Bite Activity Index from weather pressure trend, wind & coastal tide presence
      if (biteEl) {
        const wTxt = (card.querySelector('[data-card-weather]')?.textContent || '').toLowerCase();
        let score = 62;
        const reasons = [];
        if (/falling/.test(wTxt)) { score += 16; reasons.push('Falling pressure'); }
        else if (/steady/.test(wTxt)) { score += 9; reasons.push('Steady barometer'); }
        else if (/rising/.test(wTxt)) { score += 3; reasons.push('Rising pressure'); }
        const wm = /(\d+)\s*mph/.exec(wTxt);
        if (wm) {
          const mph = Number(wm[1]);
          if (mph >= 4 && mph <= 14) { score += 10; reasons.push('Light breeze'); }
          else if (mph > 22) { score -= 12; reasons.push('High wind'); }
        }
        if (near) { score += 6; reasons.push('Moving tide'); }
        score = Math.max(30, Math.min(96, score));
        const tier = score >= 78 ? 'Prime' : score >= 62 ? 'Good' : 'Fair';
        biteEl.textContent = `Bite Index ${score}/100 · ${tier}` + (reasons.length ? ` (${reasons.slice(0, 2).join(' + ')})` : '');
        biteEl.dataset.tier = tier.toLowerCase();
        biteEl.hidden = false;
      }
      if (/unavailable/i.test(tidesEl.textContent)) {
        tidesEl.textContent = near
          ? 'Inland spot — open the nearest coastal station chart below for tide times.'
          : 'Inland location — no coastal tide station nearby. Use 7-day weather & moon calendar below.';
      } else {
        const line = tidesEl.querySelector('p');
        const parts = line ? line.textContent.split(' · ').map(s => s.match(/^Next (high|low): (.+) \((.+)\)$/)) : [];
        if (parts.length === 2 && parts.every(Boolean)) {
          const box = document.createElement('div');
          box.className = 'home-tide-chips';
          for (const m of parts) {
            const d = document.createElement('div');
            d.className = 'home-tide-chip home-tide-' + m[1];
            const s = document.createElement('small');
            s.textContent = 'Next ' + m[1] + ' tide';
            const b = document.createElement('strong');
            b.textContent = m[2];
            const h = document.createElement('span');
            h.textContent = m[3];
            d.append(s, b, h);
            box.append(d);
          }
          line.replaceWith(box);
        }
        // Render today's visual 24-hour SVG tide curve right inside the homepage card
        if (curveBox && window.CastwardConditions.tides && window.CastwardConditions.curveHTML) {
          let unit = 'us';
          try { if (localStorage.getItem('castward.units') === 'metric') unit = 'metric'; } catch {}
          window.CastwardConditions.tides(place, unit).then(td => {
            if (td && td.curve && td.curve.length) {
              const firstDay = td.curve[0].t.slice(0, 10);
              const dayPts = td.curve.filter(pt => pt.t.startsWith(firstDay));
              const dayEvs = (td.curveEvents || td.events || []).filter(ev => ev.t.startsWith(firstDay));
              curveBox.innerHTML = window.CastwardConditions.curveHTML(dayPts, dayEvs, td.unit, window.CastwardConditions.wallNow(td.zone));
              curveBox.hidden = false;
            }
          }).catch(() => {});
        }
      }
    } catch {
      card.querySelector('[data-card-weather]').textContent = 'The forecast could not load. Use the full tool links below.';
    }
  }
  root.querySelectorAll('[data-home-chips] button').forEach(b => b.addEventListener('click', () => show({ lat: Number(b.dataset.lat), lon: Number(b.dataset.lon), name: b.dataset.name })));
  root.querySelector('[data-home-form]').addEventListener('submit', async e => {
    e.preventDefault();
    const q = root.querySelector('#home-place').value.trim();
    if (q.length < 2) {
      status.textContent = 'Enter a 5-digit ZIP code, town, or coast — or tap a quick spot below.';
      root.querySelector('#home-place').focus();
      return;
    }
    status.textContent = 'Finding weather & tides…';
    try {
      const list = await resolveZipOrPlace(q);
      if (!list.length) { status.textContent = 'No place found. Try a 5-digit ZIP code or nearby town.'; return; }
      if (list.length === 1) { show(list[0]); return; }
      status.textContent = 'Choose your location:';
      results.replaceChildren(...list.map(p => {
        const b = document.createElement('button');
        b.type = 'button';
        b.textContent = p.name;
        b.addEventListener('click', () => show(p));
        return b;
      }));
    } catch {
      status.textContent = 'Location search could not load. Try again.';
    }
  });
  root.querySelector('[data-home-locate]').addEventListener('click', () => {
    if (!navigator.geolocation) { status.textContent = 'Your browser does not support location. Enter a ZIP code or town.'; return; }
    status.textContent = 'Finding your location…';
    navigator.geolocation.getCurrentPosition(
      pos => show({ lat: Math.round(pos.coords.latitude * 1000) / 1000, lon: Math.round(pos.coords.longitude * 1000) / 1000, name: 'Your location' }),
      () => { status.textContent = 'Location access is off. Enter a 5-digit ZIP code or town.'; },
      { timeout: 8000 }
    );
  });
  const initialPlace = read()[0] || { lat: 24.5551, lon: -81.78, name: 'Key West, FL (33040)' };
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); show(initialPlace, false); } }, { rootMargin: '200px 0px' });
    io.observe(root);
  } else show(initialPlace, false);
})();
