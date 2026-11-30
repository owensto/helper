(() => {
  const page = document.querySelector('[data-tide-page]');
  if (!page) return;
  const pad = n => String(n).padStart(2, '0');
  // Station clock: standard offset from NOAA, plus one hour inside United States daylight time.
  function stationNow() {
    const now = new Date(), y = now.getUTCFullYear(), std = Number(page.dataset.tz) || 0;
    const nth = (month, n) => { const d = new Date(Date.UTC(y, month, 1)); return 1 + ((7 - d.getUTCDay()) % 7) + 7 * (n - 1); };
    const start = Date.UTC(y, 2, nth(2, 2), 2 - std), end = Date.UTC(y, 10, nth(10, 1), 1 - std);
    const dst = page.dataset.dst === '1' && now.getTime() >= start && now.getTime() < end ? 1 : 0;
    return new Date(now.getTime() + (std + dst) * 3600000);
  }
  const stamp = d => d.getUTCFullYear() + '-' + pad(d.getUTCMonth() + 1) + '-' + pad(d.getUTCDate()) + ' ' + pad(d.getUTCHours()) + ':' + pad(d.getUTCMinutes());
  const parse = s => Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10), +s.slice(11, 13), +s.slice(14, 16));
  const now = stationNow(), nowStamp = stamp(now), today = nowStamp.slice(0, 10);
  const rows = [...page.querySelectorAll('tr[data-day]')];
  const todayRow = rows.find(r => r.dataset.day === today);
  if (todayRow) {
    rows.forEach(r => { if (r.dataset.day < today) r.hidden = true; });
    todayRow.classList.add('today');
    const pills = [...page.querySelectorAll('.pill[data-t]')];
    pills.forEach(p => { if (p.dataset.t < nowStamp) p.classList.add('past'); });
    const chips = page.querySelector('[data-today-chips]'), title = page.querySelector('[data-today-title]');
    const todays = [...todayRow.querySelectorAll('.pill')];
    title.textContent = 'Tide times today, ' + todayRow.querySelector('th').firstChild.textContent;
    chips.innerHTML = todays.map(p => { const high = p.classList.contains('pill-H'), v = p.querySelector('[data-v]');
      return '<div class="tide-chip tide-' + (high ? 'H' : 'L') + (p.dataset.t < nowStamp ? ' past' : '') + '"><small>' + (high ? 'High tide' : 'Low tide') + '</small><strong>' + p.childNodes[1].textContent.trim() + '</strong><span data-v="' + v.dataset.v + '">' + v.textContent + '</span></div>'; }).join('');
    const next = pills.find(p => p.dataset.t >= nowStamp), prev = [...pills].reverse().find(p => p.dataset.t < nowStamp);
    if (next) {
      const mins = Math.round((parse(next.dataset.t) - parse(nowStamp)) / 60000), high = next.classList.contains('pill-H');
      const wait = mins < 60 ? mins + ' min' : Math.floor(mins / 60) + ' h ' + pad(mins % 60) + ' min';
      page.querySelector('[data-tide-next]').innerHTML = (prev ? 'The tide is <b>' + (high ? 'rising' : 'falling') + '</b> now. ' : '') + 'Next: <b>' + (high ? 'high' : 'low') + ' tide at ' + next.childNodes[1].textContent.trim() + '</b>, in ' + wait + '.';
    }
  }
  const svg = page.querySelector('[data-tide-chart]');
  if (svg) {
    const f = (parse(nowStamp) - parse(svg.dataset.start)) / (Number(svg.dataset.days) * 86400000), line = svg.querySelector('[data-now-line]');
    if (f >= 0 && f <= 1) { const x = 46 + 944 * f; line.setAttribute('x1', x); line.setAttribute('x2', x); line.removeAttribute('hidden'); }
  }
  const toggle = page.querySelector('[data-unit-toggle]');
  toggle.addEventListener('click', () => {
    const metric = toggle.getAttribute('aria-pressed') !== 'true';
    toggle.setAttribute('aria-pressed', String(metric));
    toggle.textContent = metric ? 'Show feet' : 'Show meters';
    page.querySelectorAll('[data-v]').forEach(el => { const v = Number(el.dataset.v), bare = el.hasAttribute('data-bare');
      el.textContent = metric ? (v * 0.3048).toFixed(2) + (bare ? '' : ' m') : (el.dataset.v.includes('.') && el.dataset.v.split('.')[1].length > 1 ? v.toFixed(2) : v.toFixed(1)) + (bare ? '' : ' ft'); });
    page.querySelectorAll('[data-unit-name]').forEach(el => { el.textContent = metric ? 'meters' : 'feet'; });
  });
  page.querySelector('[data-print]').addEventListener('click', () => window.print());
})();
