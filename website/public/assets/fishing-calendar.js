(() => {
  const root = document.querySelector('[data-fishing-calendar]');
  const raw = document.querySelector('[data-cal-data]');
  if (!root || !raw) return;
  root.querySelector('[data-cal-print-zone]').textContent = Intl.DateTimeFormat().resolvedOptions().timeZone;
  root.querySelector('[data-cal-print]').addEventListener('click', () => window.print());
  const LABEL = {'new':'New moon','first-quarter':'First quarter','full':'Full moon','last-quarter':'Last quarter'}, ORDER = ['new', 'first-quarter', 'full', 'last-quarter'];
  const phases = JSON.parse(raw.textContent).map(([phase, utc]) => ({phase, at: new Date(utc.replace('Z', ':00Z'))}));
  const grid = root.querySelector('[data-cal-grid]'), title = root.querySelector('[data-cal-title]'), panel = root.querySelector('[data-cal-day]');
  const first = new Date(phases[0].at.getFullYear(), phases[0].at.getMonth(), 1);
  const lastPhase = phases[phases.length - 1].at, last = new Date(lastPhase.getFullYear(), lastPhase.getMonth(), 1);
  const now = new Date();
  const clamp = d => d < first ? first : d > last ? last : d;
  let view = clamp(new Date(now.getFullYear(), now.getMonth(), 1)), picked = null;
  const time = d => d.toLocaleTimeString([], {hour: 'numeric', minute: '2-digit'});
  const key = d => d.getFullYear() + '-' + d.getMonth() + '-' + d.getDate();
  const byDay = new Map(phases.map(p => [key(p.at), p]));
  // Position in the lunar cycle (0 new, .5 full), by a straight line between the two NASA phase times around the moment.
  function cycle(at) {
    const i = phases.findIndex(p => p.at > at);
    if (i <= 0) return null;
    const a = phases[i - 1], b = phases[i];
    return (ORDER.indexOf(a.phase) + (at - a.at) / (b.at - a.at)) / 4;
  }
  function moon(f, size) {
    if (f === null) return '';
    const k = Math.cos(2 * Math.PI * f), rx = (Math.abs(k) * 10).toFixed(2), waxing = f < 0.5;
    const lit = 'M0,-10 A10,10 0 0 1 0,10 A' + rx + ',10 0 0 ' + (k > 0 ? 0 : 1) + ' 0,-10';
    return '<svg viewBox="-12 -12 24 24" width="' + size + '" height="' + size + '" aria-hidden="true"><circle r="10" fill="#28483c"/><path d="' + lit + '" fill="#f1e7c4"' + (waxing ? '' : ' transform="scale(-1 1)"') + '/><circle r="10" fill="none" stroke="#193e32" stroke-width=".6"/></svg>';
  }
  const name = f => f === null ? '' : f < 0.25 ? 'Waxing crescent' : f < 0.5 ? 'Waxing gibbous' : f < 0.75 ? 'Waning gibbous' : 'Waning crescent';
  // Sunrise and sunset from the standard solar position formula (date + latitude + longitude). Accuracy: a few minutes.
  function sun(date, lat, lon) {
    const r = Math.PI / 180, n = Date.UTC(date.getFullYear(), date.getMonth(), date.getDate(), 12) / 86400000 + 2440587.5 - 2451545, J = n - lon / 360;
    const M = (357.5291 + 0.98560028 * J) % 360, C = 1.9148 * Math.sin(M * r) + 0.02 * Math.sin(2 * M * r) + 0.0003 * Math.sin(3 * M * r), L = (M + C + 180 + 102.9372) % 360;
    const T = 2451545 + J + 0.0053 * Math.sin(M * r) - 0.0069 * Math.sin(2 * L * r), dec = Math.asin(Math.sin(L * r) * Math.sin(23.44 * r));
    const c = (Math.sin(-0.833 * r) - Math.sin(lat * r) * Math.sin(dec)) / (Math.cos(lat * r) * Math.cos(dec));
    if (c > 1 || c < -1) return null;
    const w = Math.acos(c) / r / 360, ms = j => new Date((j - 2440587.5) * 86400000);
    return [ms(T - w), ms(T + w)];
  }
  let place = null;
  try { const p = JSON.parse(localStorage.getItem('castward.calendar-place') || 'null'); if (p && Number.isFinite(p.lat) && Number.isFinite(p.lon) && typeof p.name === 'string') place = p; } catch {}
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  function sunHTML(date) {
    if (!place) return '';
    const s = sun(date, place.lat, place.lon);
    if (!s) return '<p><strong>' + esc(place.name) + ':</strong> the sun does not rise or does not set on this date.</p>';
    let fmt; try { fmt = new Intl.DateTimeFormat([], {hour: 'numeric', minute: '2-digit', timeZone: place.tz || undefined}); } catch { fmt = new Intl.DateTimeFormat([], {hour: 'numeric', minute: '2-digit'}); }
    const mins = Math.round((s[1] - s[0]) / 60000);
    return '<p><strong>' + esc(place.name) + '</strong></p><div class="cal-sun"><div><small>Sunrise</small><strong>' + fmt.format(s[0]) + '</strong></div><div><small>Sunset</small><strong>' + fmt.format(s[1]) + '</strong></div></div><p class="small">Day length ' + Math.floor(mins / 60) + ' h ' + (mins % 60) + ' min. Calculated for this place, correct to a few minutes' + (place.tz ? ', local time there' : ', your device time') + '.</p>';
  }
  let shown = null;
  const form = root.querySelector('[data-cal-place]'), results = root.querySelector('[data-cal-results]'), pstatus = root.querySelector('[data-cal-place-status]');
  function setPlace(p) { place = p; try { localStorage.setItem('castward.calendar-place', JSON.stringify(p)); } catch {} results.replaceChildren(); pstatus.textContent = 'Sunrise and sunset show for ' + p.name + '.'; if (shown) show(shown); }
  if (place) pstatus.textContent = 'Sunrise and sunset show for ' + place.name + '.';
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const q = form.querySelector('input').value.trim();
    if (q.length < 2) return;
    pstatus.textContent = 'Searching…';
    try {
      const res = await fetch('https://geocoding-api.open-meteo.com/v1/search?' + new URLSearchParams({name: q, count: 5, language: 'en', format: 'json'}));
      const list = ((await res.json()).results || []).map(p => ({lat: p.latitude, lon: p.longitude, tz: p.timezone, name: [p.name, p.admin1, p.country].filter(Boolean).join(', ')}));
      if (!list.length) { pstatus.textContent = 'No place found. Try a town name.'; return; }
      if (list.length === 1) { setPlace(list[0]); return; }
      pstatus.textContent = 'Choose a place:';
      results.replaceChildren(...list.map(p => { const b = document.createElement('button'); b.type = 'button'; b.textContent = p.name; b.addEventListener('click', () => setPlace(p)); return b; }));
    } catch { pstatus.textContent = 'The search could not load. Try again.'; }
  });
  const PACK_KITS = {
    spring: {
      label: 'Spring-tide moving water kit',
      items: [
        ['1/2–2 oz Swimbait & Jighead Assortment (cuts heavier tidal current)', 'saltwater jig head paddle tail swimbait kit', 'spring-jigs'],
        ['20–30 lb Fluorocarbon Leader Spool (abrasion around bars & rips)', 'Seaguar Blue Label fluorocarbon leader 25 lb', 'spring-leader'],
        ['Polarized Copper/Green-Mirror Sunglasses (tracks tidal seams)', 'polarized copper green mirror saltwater fishing sunglasses', 'spring-optics']
      ]
    },
    neap: {
      label: 'Neap-tide moderate-flow finesse kit',
      items: [
        ['1/8–1/4 oz Finesse Ned & Hair Jigs (subtle moderate-current action)', 'finesse ned rig tungsten jig head assortment', 'neap-finesse'],
        ['8–15 lb Low-Vis Fluorocarbon Leader (clear slack-water stealth)', 'Seaguar fluorocarbon fishing leader 12 lb', 'neap-leader'],
        ['Waterproof Fishing Tackle Backpack / Dry Bag', 'waterproof fishing tackle dry bag 20l', 'neap-drybag']
      ]
    },
    transition: {
      label: 'All-water transition & dawn/dusk kit',
      items: [
        ['Polarized Amber/Copper Sunglasses (low-angle sunrise & sunset glare)', 'polarized amber fishing sunglasses uv protection', 'day-optics'],
        ['15–20 lb Braided Mainline + Fluorocarbon Leader', 'PowerPro braided fishing line 15 lb 300 yard', 'day-braid'],
        ['Stainless Pliers, Braid Cutters & Digital Scale', 'stainless fishing pliers braid cutter digital scale', 'day-pliers']
      ]
    }
  };
  function packCardHTML(date, exact, f) {
    const mode = exact ? (exact.phase === 'new' || exact.phase === 'full' ? 'spring' : 'neap')
      : (f !== null && (f < 0.08 || f > 0.92 || Math.abs(f - 0.5) < 0.08)) ? 'spring'
      : (f !== null && (Math.abs(f - 0.25) < 0.08 || Math.abs(f - 0.75) < 0.08)) ? 'neap' : 'transition';
    const kit = PACK_KITS[mode];
    const stageText = mode === 'spring' ? 'Spring-tide moving water' : mode === 'neap' ? 'Neap-tide moderate flow' : 'Mid-cycle tide & weather window';
    const listHtml = kit.items.map(([label, query, slug], idx) => {
      const href = 'https://www.amazon.com/s?k=' + encodeURIComponent(query) + '&tag=mediaatlas08-20&ascsubtag=' + encodeURIComponent('castward_fishing-calendar_' + slug);
      return '<li><label><input type="checkbox" id="cal-pack-' + mode + '-' + idx + '"> <span>' + esc(label) + '</span></label>'
        + ' <a href="' + href + '" target="_blank" rel="sponsored nofollow noopener noreferrer" data-outbound="shopping" data-amz-product="' + slug + '" data-track-src="cal-selected-day">Gear ↗</a></li>';
    }).join('');
    return '<div class="cal-pack-card">'
      + '<h4>Plan &amp; Pack This Day</h4>'
      + '<p class="small"><strong>' + esc(stageText) + ':</strong> ' + esc(kit.label) + '</p>'
      + '<div class="cal-pack-actions">'
      + '<a class="btn" href="/tools/tide-moon-bite-predictor/">Score bite window (0–100)</a>'
      + '<a class="btn btn-ghost" href="/tools/free-fishing-days-2027/">2027 Free Fishing Days</a>'
      + '<a class="btn btn-ghost" href="/play/">Practice this tide stage in Cast &amp; Catch</a>'
      + '</div>'
      + '<ul class="cal-pack-list" aria-label="Water-matched 3-item gear checklist">' + listHtml + '</ul>'
      + '<div class="cal-pack-util"><a class="link" href="/tides/">NOAA Tide charts ↗</a> · <a class="link" href="/tools/weather/">7-day weather ↗</a></div>'
      + '</div>';
  }
  function show(date) {
    shown = date;
    picked = key(date);
    grid.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.key === picked)));
    const noon = new Date(date.getFullYear(), date.getMonth(), date.getDate(), 12), f = cycle(noon), exact = byDay.get(picked);
    const next = phases.find(p => p.at > noon);
    panel.innerHTML = moon(f, 96) + '<h3>' + date.toLocaleDateString([], {weekday: 'long', month: 'long', day: 'numeric'}) + '</h3>'
      + (f === null ? '<p>No moon data for this date.</p>' : '<p><strong>' + (exact ? LABEL[exact.phase] + ' at ' + time(exact.at) : name(f)) + '</strong> · about ' + Math.round((1 - Math.cos(2 * Math.PI * f)) / 2 * 100) + '% lit at noon (estimate)</p>')
      + (exact ? '<p>' + (exact.phase === 'new' || exact.phase === 'full' ? 'Spring tides: the tidal range is slightly larger near this date.' : 'Neap tides: the tidal range is moderate near this date.') + '</p>' : next ? '<p>Next: ' + LABEL[next.phase] + ' on ' + next.at.toLocaleDateString([], {weekday: 'long', month: 'long', day: 'numeric'}) + '.</p>' : '')
      + sunHTML(date)
      + packCardHTML(date, exact, f);
  }
  function draw() {
    title.textContent = view.toLocaleDateString([], {month: 'long', year: 'numeric'});
    const days = new Date(view.getFullYear(), view.getMonth() + 1, 0).getDate();
    let html = '';
    for (let i = 0; i < 7; i++) html += '<span>' + new Date(2026, 1, 1 + i).toLocaleDateString([], {weekday: 'short'}) + '</span>';
    for (let i = 0; i < view.getDay(); i++) html += '<div class="cal-empty"></div>';
    for (let d = 1; d <= days; d++) {
      const date = new Date(view.getFullYear(), view.getMonth(), d), p = byDay.get(key(date)), f = cycle(new Date(view.getFullYear(), view.getMonth(), d, 12));
      const cls = [p ? (p.phase === 'new' || p.phase === 'full' ? 'cal-spring' : 'cal-neap') : '', key(date) === key(now) ? 'cal-today' : ''].join(' ').trim();
      html += '<button type="button" data-key="' + key(date) + '" data-d="' + d + '"' + (cls ? ' class="' + cls + '"' : '') + ' aria-label="' + date.toLocaleDateString([], {month: 'long', day: 'numeric'}) + (p ? ', ' + LABEL[p.phase] : '') + '"><b>' + d + '</b>' + moon(f, 30) + (p ? '<small>' + LABEL[p.phase] + '<br>' + time(p.at) + '</small>' : '') + '</button>';
    }
    grid.innerHTML = html;
    grid.querySelectorAll('button').forEach(b => b.addEventListener('click', () => show(new Date(view.getFullYear(), view.getMonth(), Number(b.dataset.d)))));
    root.querySelector('[data-cal-prev]').disabled = view <= first;
    root.querySelector('[data-cal-next-month]').disabled = view >= last;
    const inView = now.getFullYear() === view.getFullYear() && now.getMonth() === view.getMonth();
    show(inView ? new Date(now.getFullYear(), now.getMonth(), now.getDate()) : new Date(view.getFullYear(), view.getMonth(), 1));
  }
  root.querySelector('[data-cal-prev]').addEventListener('click', () => { view = new Date(view.getFullYear(), view.getMonth() - 1, 1); draw(); });
  root.querySelector('[data-cal-next-month]').addEventListener('click', () => { view = new Date(view.getFullYear(), view.getMonth() + 1, 1); draw(); });
  root.querySelector('[data-cal-today]').addEventListener('click', () => { view = clamp(new Date(now.getFullYear(), now.getMonth(), 1)); draw(); });
  const next = phases.filter(p => p.at > now).slice(0, 2), line = document.querySelector('[data-cal-next]');
  if (next.length && line) line.innerHTML = 'Next: ' + next.map(p => '<b>' + LABEL[p.phase] + '</b> on ' + p.at.toLocaleDateString([], {weekday: 'long', month: 'long', day: 'numeric'}) + ' at ' + time(p.at)).join('. Then: ') + ' (your local time).';
  // Year tables: Universal Time in the source; show the visitor's time by default.
  const zone = document.querySelector('[data-cal-zone]'), stamps = [...document.querySelectorAll('time[data-utc]')], captions = [...document.querySelectorAll('.cal-table caption')];
  if (zone) {
    stamps.forEach(el => { el.dataset.ut = el.textContent; });
    captions.forEach(el => { el.dataset.ut = el.textContent; });
    let local = false;
    const apply = () => {
      local = !local;
      stamps.forEach(el => { const d = new Date(el.getAttribute('datetime').replace('Z', ':00Z')); el.textContent = local ? d.toLocaleDateString([], {day: 'numeric', month: 'short'}) + ', ' + time(d) : el.dataset.ut; });
      captions.forEach(el => { el.textContent = local ? el.dataset.ut.replace('Dates and times are in Universal Time (UT).', 'Dates and times are in the time zone of your device. A phase near midnight can fall in the next or the previous month row.') : el.dataset.ut; });
      zone.textContent = local ? 'Show Universal Time' : 'Show my time';
    };
    zone.hidden = false; zone.addEventListener('click', apply); apply();
  }
  draw();
})();
