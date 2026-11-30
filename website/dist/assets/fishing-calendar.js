(() => {
  const root = document.querySelector('[data-fishing-calendar]');
  const raw = document.querySelector('[data-cal-data]');
  if (!root || !raw) return;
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
  function show(date) {
    picked = key(date);
    grid.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.key === picked)));
    const noon = new Date(date.getFullYear(), date.getMonth(), date.getDate(), 12), f = cycle(noon), exact = byDay.get(picked);
    const next = phases.find(p => p.at > noon), days = next ? Math.round((next.at - noon) / 86400000) : null;
    panel.innerHTML = moon(f, 96) + '<h3>' + date.toLocaleDateString([], {weekday: 'long', month: 'long', day: 'numeric'}) + '</h3>'
      + (f === null ? '<p>No moon data for this date.</p>' : '<p><strong>' + (exact ? LABEL[exact.phase] + ' at ' + time(exact.at) : name(f)) + '</strong> · about ' + Math.round((1 - Math.cos(2 * Math.PI * f)) / 2 * 100) + '% lit at noon (estimate)</p>')
      + (exact ? '<p>' + (exact.phase === 'new' || exact.phase === 'full' ? 'Spring tides: the tidal range is slightly larger near this date.' : 'Neap tides: the tidal range is moderate near this date.') + '</p>' : next ? '<p>Next: ' + LABEL[next.phase] + ' on ' + next.at.toLocaleDateString([], {weekday: 'long', month: 'long', day: 'numeric'}) + '.</p>' : '')
      + '<a class="btn" href="/tides/">Tide charts</a><a class="btn" href="/tools/weather/">Weather</a>';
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
