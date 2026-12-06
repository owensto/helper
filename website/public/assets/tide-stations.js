(() => {
  const pad = n => String(n).padStart(2, '0');
  const hub = document.querySelector('[data-tide-hub]');
  if (hub) {
    const popular = hub.querySelector('[data-hub-popular]'), items = [...hub.querySelectorAll('[data-hub-group] li')], groups = [...hub.querySelectorAll('[data-hub-group]')];
    const status = hub.querySelector('[data-hub-status]'), empty = hub.querySelector('[data-hub-empty]');
    hub.querySelector('[data-hub-search]').addEventListener('input', e => {
      const q = e.target.value.trim().toLowerCase();
      let shown = 0;
      items.forEach(li => { const ok = !q || li.dataset.name.includes(q); li.hidden = !ok; if (ok) shown++; });
      groups.forEach(g => { g.hidden = !g.querySelector('li:not([hidden])'); });
      empty.hidden = shown > 0; if (popular) popular.hidden = !!q;
      status.textContent = q ? shown + (shown === 1 ? ' station' : ' stations') : '';
    });
    hub.querySelector('[data-hub-near]').addEventListener('click', () => {
      if (!navigator.geolocation) { status.textContent = 'Your browser does not give a location. Search by name.'; return; }
      status.textContent = 'Finding your location…';
      navigator.geolocation.getCurrentPosition(pos => {
        const rad = Math.PI / 180, lat = pos.coords.latitude, lon = pos.coords.longitude;
        const dist = li => { const a = Math.sin((li.dataset.lat - lat) * rad / 2) ** 2 + Math.cos(lat * rad) * Math.cos(li.dataset.lat * rad) * Math.sin((li.dataset.lon - lon) * rad / 2) ** 2; return 7918 * Math.asin(Math.sqrt(a)); };
        const near = items.map(li => [dist(li), li]).sort((a, b) => a[0] - b[0]).slice(0, 6);
        hub.querySelector('[data-hub-nearest-list]').innerHTML = near.map(([d, li]) => '<li>' + li.querySelector('a').outerHTML + '<small>' + Math.round(d) + ' mi from you · ' + li.querySelector('small').textContent + '</small></li>').join('');
        hub.querySelector('[data-hub-nearest]').hidden = false;
        status.textContent = 'Nearest station: ' + near[0][1].querySelector('a').textContent + ', ' + Math.round(near[0][0]) + ' mi.';
        hub.querySelector('[data-hub-nearest]').scrollIntoView({behavior: 'smooth', block: 'start'});
      }, () => { status.textContent = 'Location is off. Search by name.'; }, {timeout: 8000});
    });
  }
  const state = document.querySelector('[data-tide-state]');
  if (state) {
    const list = state.querySelector('[data-state-cards]'), cards = [...list.children], map = state.querySelector('.state-map');
    const p2 = s => Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10), +s.slice(11, 13), +s.slice(14, 16));
    const clk = ms => { const d = new Date(ms), h = d.getUTCHours(); return (h % 12 || 12) + ':' + pad(d.getUTCMinutes()) + (h < 12 ? ' AM' : ' PM'); };
    const forced = new URLSearchParams(location.search).get('now');
    const soonBox = state.querySelector('[data-state-soon]');
    function live() {
      const now = new Date(), y = now.getUTCFullYear();
      const soon = [];
      const nth = (month, n) => { const d = new Date(Date.UTC(y, month, 1)); return 1 + ((7 - d.getUTCDay()) % 7) + 7 * (n - 1); };
      cards.forEach(card => {
        const std = Number(card.dataset.tz) || 0, dst = card.dataset.dst === '1' && now.getTime() >= Date.UTC(y, 2, nth(2, 2), 2 - std) && now.getTime() < Date.UTC(y, 10, nth(10, 1), 1 - std) ? 1 : 0;
        const t = forced && /^\d{4}-\d\d-\d\d \d\d:\d\d$/.test(forced) ? p2(forced) : now.getTime() + (std + dst) * 3600000;
        const ev = JSON.parse(card.dataset.ev).map(e => ({ms: p2(e[0]), v: e[1], high: e[2] === 'H'})), i = ev.findIndex(e => e.ms > t), el = card.querySelector('[data-live]');
        if (i <= 0) return;
        const a = ev[i - 1], b = ev[i], f = (t - a.ms) / (b.ms - a.ms), v = a.v + (b.v - a.v) * (1 - Math.cos(Math.PI * f)) / 2, mins = Math.round((b.ms - t) / 60000);
        el.classList.toggle('falling', !b.high);
        soon.push({mins, high: b.high, at: clk(b.ms), v: b.v, name: card.querySelector('.state-name').textContent, href: card.querySelector('a').getAttribute('href'), n: card.dataset.n});
        el.innerHTML = '<b>' + (b.high ? '▲ Rising' : '▼ Falling') + '</b> · about ' + v.toFixed(1) + ' ft now · ' + (b.high ? 'high' : 'low') + ' at ' + clk(b.ms) + ' (' + (mins < 60 ? mins + ' min' : Math.floor(mins / 60) + ' h ' + pad(mins % 60) + ' min') + ')';
      });
      if (soonBox && soon.length > 1) {
        soonBox.hidden = false;
        const up = soon.filter(s => s.high).length;
        soonBox.querySelector('ol').innerHTML = soon.sort((a, b) => a.mins - b.mins).slice(0, 5).map(s => '<li><span class="state-num">' + s.n + '</span><a href="' + s.href + '">' + s.name.replace(/[<>&]/g, '') + '</a><span class="pill pill-' + (s.high ? 'H' : 'L') + '"><b>' + (s.high ? 'High' : 'Low') + '</b> ' + s.at + ' <i>' + s.v.toFixed(1) + ' ft</i></span><em>in ' + (s.mins < 60 ? s.mins + ' min' : Math.floor(s.mins / 60) + ' h ' + pad(s.mins % 60) + ' min') + '</em></li>').join('');
        soonBox.querySelector('h3').dataset.summary = up + ' rising · ' + (soon.length - up) + ' falling now';
      }
    }
    live(); setInterval(live, 60000);
    const filter = state.querySelector('[data-state-filter]');
    if (filter) filter.addEventListener('input', () => { const q = filter.value.trim().toLowerCase(); cards.forEach(c => { c.hidden = !!q && !c.dataset.name.includes(q); }); });
    state.querySelectorAll('[data-sort]').forEach(b => b.addEventListener('click', () => {
      state.querySelectorAll('[data-sort]').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      const key = b.dataset.sort, sorted = [...cards].sort((x, y) => key === 'name' ? x.dataset.name.localeCompare(y.dataset.name) : key === 'range' ? y.dataset.range - x.dataset.range : x.dataset.n - y.dataset.n);
      sorted.forEach(c => list.append(c));
    }));
    if (map) {
      const dot = n => map.querySelector('[data-map-n="' + n + '"]'), card = n => cards.find(c => c.dataset.n === n);
      cards.forEach(c => { c.addEventListener('pointerenter', () => dot(c.dataset.n)?.classList.add('on')); c.addEventListener('pointerleave', () => dot(c.dataset.n)?.classList.remove('on')); });
      map.querySelectorAll('[data-map-n]').forEach(a => { a.addEventListener('pointerenter', () => card(a.dataset.mapN)?.classList.add('on')); a.addEventListener('pointerleave', () => card(a.dataset.mapN)?.classList.remove('on')); });
    }
  }
  const page = document.querySelector('[data-tide-page]');
  if (!page) return;
  const parse = s => Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10), +s.slice(11, 13), +s.slice(14, 16));
  const stamp = ms => { const d = new Date(ms); return d.getUTCFullYear() + '-' + pad(d.getUTCMonth() + 1) + '-' + pad(d.getUTCDate()) + ' ' + pad(d.getUTCHours()) + ':' + pad(d.getUTCMinutes()); };
  const DAY = 86400000, WD = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'], MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const dayLabel = ms => { const d = new Date(ms); return WD[d.getUTCDay()] + ', ' + MO[d.getUTCMonth()] + ' ' + d.getUTCDate(); };
  const clock = ms => { const d = new Date(ms), h = d.getUTCHours(); return (h % 12 || 12) + ':' + pad(d.getUTCMinutes()) + (h < 12 ? ' AM' : ' PM'); };
  // Station clock: standard offset from NOAA, plus one hour inside United States daylight time. All times below are "station wall time as UTC".
  function stationNow() {
    const forced = new URLSearchParams(location.search).get('now');
    if (forced && /^\d{4}-\d\d-\d\d \d\d:\d\d$/.test(forced)) return parse(forced);
    const now = new Date(), y = now.getUTCFullYear(), std = Number(page.dataset.tz) || 0;
    const nth = (month, n) => { const d = new Date(Date.UTC(y, month, 1)); return 1 + ((7 - d.getUTCDay()) % 7) + 7 * (n - 1); };
    const dst = page.dataset.dst === '1' && now.getTime() >= Date.UTC(y, 2, nth(2, 2), 2 - std) && now.getTime() < Date.UTC(y, 10, nth(10, 1), 1 - std) ? 1 : 0;
    return now.getTime() + (std + dst) * 3600000;
  }
  const rows = [...page.querySelectorAll('tr[data-day]')];
  const events = [...page.querySelectorAll('.pill[data-t]')].map(el => ({el, ms: parse(el.dataset.t), v: Number(el.querySelector('[data-v]').dataset.v), high: el.classList.contains('pill-H')}));
  if (!events.length) return;
  const firstDay = parse(rows[0].dataset.day + ' 00:00'), lastDay = parse(rows[rows.length - 1].dataset.day + ' 00:00');
  const lo = Math.min(...events.map(e => e.v)), hi = Math.max(...events.map(e => e.v));
  let metric = false, win = innerWidth < 700 ? 1 : 7, start = firstDay, selected = null;
  const fmt = (v, digits = 1) => metric ? (v * 0.3048).toFixed(2) + ' m' : v.toFixed(digits) + ' ft';
  function level(ms) {  // cosine curve between the two NOAA turning points around ms
    const i = events.findIndex(e => e.ms > ms);
    if (i <= 0) return null;
    const a = events[i - 1], b = events[i], f = (ms - a.ms) / (b.ms - a.ms);
    return {v: a.v + (b.v - a.v) * (1 - Math.cos(Math.PI * f)) / 2, rising: b.high, next: b};
  }
  const now = () => stationNow();
  const inData = () => now() >= events[0].ms && now() < events[events.length - 1].ms;

  // Chart
  const live = page.querySelector('[data-chart-live]'), readout = page.querySelector('[data-chart-readout]'), controls = page.querySelector('[data-chart-controls]');
  const narrow = innerWidth < 700, W = narrow ? 460 : 1000, H = 300, L = narrow ? 34 : 46, R = W - 10, T = 34, B = 268, FS = narrow ? 14 : 11;
  function draw() {
    const end = start + win * DAY, vis = events.filter(e => e.ms >= start - DAY && e.ms <= end + DAY);
    const vlo = Math.min(...vis.map(e => e.v), 0), vhi = Math.max(...vis.map(e => e.v)), padv = (vhi - vlo) * 0.2 || 0.5;
    const X = ms => L + (R - L) * (ms - start) / (end - start), Y = v => T + (B - T) * (1 - (v - (vlo - padv)) / ((vhi + padv) - (vlo - padv)));
    let bands = '', pts = [];
    for (let d = 0; d < win; d++) {
      const x0 = X(start + d * DAY), x1 = X(start + (d + 1) * DAY);
      bands += (d % 2 ? '' : '<rect x="' + x0 + '" y="24" width="' + (x1 - x0) + '" height="' + (B - 24) + '" fill="#eef2e6"/>') + '<text x="' + (x0 + x1) / 2 + '" y="16" font-size="' + FS + '" font-weight="600" fill="#244536" text-anchor="middle">' + dayLabel(start + d * DAY) + '</text>';
      if (win <= 3) for (let h = 6; h < 24; h += 6) { const x = X(start + d * DAY + h * 3600000); bands += '<line x1="' + x + '" y1="24" x2="' + x + '" y2="' + B + '" stroke="#dfe5d7"/><text x="' + x + '" y="' + (B + 16) + '" font-size="' + (FS - 1) + '" fill="#5e7063" text-anchor="middle">' + (h === 12 ? 'Noon' : (h % 12) + (h < 12 ? ' AM' : ' PM')) + '</text>'; }
    }
    const step = (end - start) / 240;
    for (let ms = start; ms <= end; ms += step) { const l = level(ms); if (l) pts.push(X(ms).toFixed(1) + ',' + Y(l.v).toFixed(1)); }
    const dots = vis.filter(e => e.ms >= start && e.ms <= end).map(e => '<circle cx="' + X(e.ms) + '" cy="' + Y(e.v) + '" r="4" fill="' + (e.high ? '#1f6b62' : '#b0832f') + '" stroke="#fcfcf6" stroke-width="1.5"/><text x="' + X(e.ms) + '" y="' + (e.high ? Y(e.v) - 9 : Y(e.v) + 17) + '" font-size="' + FS + '" fill="#244536" text-anchor="middle">' + (win === 1 ? clock(e.ms) + ' · ' : '') + fmt(e.v).replace(/ (ft|m)$/, win === 1 ? ' $1' : '') + '</text>').join('');
    const zero = vlo < 0 ? '<line x1="' + L + '" y1="' + Y(0) + '" x2="' + R + '" y2="' + Y(0) + '" stroke="#9aa5b5" stroke-dasharray="4 4"/>' : '';
    const n = now(), nowLine = n >= start && n <= end ? '<line x1="' + X(n) + '" y1="24" x2="' + X(n) + '" y2="' + B + '" stroke="#aa3c2e" stroke-width="2"/><text x="' + (X(n) + 5) + '" y="' + (B - 6) + '" font-size="' + (FS - 1) + '" fill="#aa3c2e">Now</text>' : '';
    live.innerHTML = '<figure class="tide-figure tide-figure-live"><svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Tide chart from ' + dayLabel(start) + ' for ' + win + (win === 1 ? ' day' : ' days') + '"><defs><linearGradient id="tide-fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#26776d" stop-opacity=".4"/><stop offset="1" stop-color="#26776d" stop-opacity=".04"/></linearGradient></defs>' + bands
      + '<text x="' + (L - 6) + '" y="' + (Y(vhi) + 4) + '" font-size="' + FS + '" fill="#5e7063" text-anchor="end">' + fmt(vhi).replace(/ (ft|m)$/, '') + '</text><text x="' + (L - 6) + '" y="' + (Y(vlo) + 4) + '" font-size="' + FS + '" fill="#5e7063" text-anchor="end">' + fmt(vlo).replace(/ (ft|m)$/, '') + '</text>' + zero
      + (pts.length ? '<polygon class="tide-area" fill="url(#tide-fill)" points="' + pts[0].split(',')[0] + ',' + B + ' ' + pts.join(' ') + ' ' + pts[pts.length - 1].split(',')[0] + ',' + B + '"/><polyline class="tide-line" fill="none" stroke="#1f6b62" stroke-width="2.5" stroke-linejoin="round" points="' + pts.join(' ') + '"/>' : '') + dots + nowLine
      + '<g data-cross hidden><line y1="24" y2="' + B + '" stroke="#193e32" stroke-width="1"/><circle r="6" fill="#fcfcf6" stroke="#193e32" stroke-width="2"/></g><rect data-hit x="' + L + '" y="24" width="' + (R - L) + '" height="' + (B - 24) + '" fill="transparent"/></svg>'
      + '<figcaption><span class="dot dot-H"></span> High tide <span class="dot dot-L"></span> Low tide <span class="dot dot-now"></span> Now · Heights in ' + (metric ? 'meters' : 'feet') + ' above MLLW. The curve between the NOAA highs and lows is an estimate.</figcaption></figure>';
    const svg = live.querySelector('svg'), cross = svg.querySelector('[data-cross]');
    const move = ev => {
      const box = svg.getBoundingClientRect(), x = (ev.clientX - box.left) / box.width * W, ms = start + (Math.min(R, Math.max(L, x)) - L) / (R - L) * (end - start), l = level(ms);
      if (!l) return;
      cross.removeAttribute('hidden'); cross.querySelector('line').setAttribute('x1', X(ms)); cross.querySelector('line').setAttribute('x2', X(ms));
      cross.querySelector('circle').setAttribute('cx', X(ms)); cross.querySelector('circle').setAttribute('cy', Y(l.v));
      readout.innerHTML = '<b>' + dayLabel(ms) + ', ' + clock(ms) + '</b> · about <b>' + fmt(l.v) + '</b> · ' + (l.rising ? 'rising' : 'falling') + ' to ' + (l.next.high ? 'high' : 'low') + ' tide at ' + clock(l.next.ms);
    };
    svg.querySelector('[data-hit]').addEventListener('pointermove', move);
    svg.querySelector('[data-hit]').addEventListener('pointerdown', move);
    controls.querySelectorAll('[data-win]').forEach(b => b.setAttribute('aria-pressed', String(Number(b.dataset.win) === win)));
    controls.querySelector('[data-step="-1"]').disabled = start <= firstDay;
    controls.querySelector('[data-step="1"]').disabled = start + win * DAY > lastDay;
    controls.querySelector('[data-chart-date]').value = stamp(start).slice(0, 10);
  }
  function go(ms) { start = Math.max(firstDay, Math.min(lastDay - (win - 1) * DAY, ms)); draw(); }
  function select(day, scroll) {
    selected = day;
    rows.forEach(r => r.classList.toggle('selected', r.dataset.day === day));
    const row = rows.find(r => r.dataset.day === day), n = now(), isToday = stamp(n).slice(0, 10) === day;
    page.querySelector('[data-today-title]').textContent = (isToday ? 'Tide times today, ' : 'Tide times on ') + dayLabel(parse(day + ' 00:00'));
    page.querySelector('[data-today-chips]').innerHTML = events.filter(e => e.el.closest('tr') === row).map(e => '<div class="tide-chip tide-' + (e.high ? 'H' : 'L') + (e.ms < n ? ' past' : '') + '"><small>' + (e.high ? 'High tide' : 'Low tide') + '</small><strong>' + clock(e.ms) + '</strong><span>' + fmt(e.v) + '</span></div>').join('');
    go(parse(day + ' 00:00'));
    if (scroll) page.querySelector('#chart').scrollIntoView({behavior: 'smooth', block: 'start'});
  }
  controls.hidden = false; readout.hidden = false;
  controls.querySelectorAll('[data-win]').forEach(b => b.addEventListener('click', () => { win = Number(b.dataset.win); go(start); }));
  controls.querySelectorAll('[data-step]').forEach(b => b.addEventListener('click', () => go(start + Number(b.dataset.step) * win * DAY)));
  controls.querySelector('[data-goto-today]').addEventListener('click', () => select(stamp(Math.max(firstDay, Math.min(lastDay, now()))).slice(0, 10)));
  controls.querySelector('[data-chart-date]').addEventListener('change', e => { if (rows.some(r => r.dataset.day === e.target.value)) select(e.target.value); });
  rows.forEach(r => { r.addEventListener('click', () => select(r.dataset.day, true)); r.addEventListener('keydown', e => { if (e.key === 'Enter') select(r.dataset.day, true); }); });

  // Table filters
  const filter = page.querySelector('[data-table-filter]');
  filter.hidden = false;
  const big = [...rows].sort((a, b) => b.dataset.range - a.dataset.range).slice(0, 7);
  let mode = 'all';
  const table = page.querySelector('.tide-days'), more = document.createElement('p');
  more.className = 'tide-more'; more.innerHTML = '<button type="button" class="btn">Show all ' + rows.length + ' days</button>';
  table.closest('.field-table-scroll').after(more);
  more.querySelector('button').addEventListener('click', () => { table.classList.add('all'); more.hidden = true; });
  function applyFilter() {
    const today = stamp(now()).slice(0, 10);
    let shown = 0;
    rows.forEach(r => { r.hidden = r.dataset.day < today || (mode === 'weekend' && !r.classList.contains('weekend')) || (mode === 'moon' && !r.dataset.moon) || (mode === 'big' && !big.includes(r)); r.classList.toggle('more', !r.hidden && mode === 'all' && ++shown > 14); });
    more.hidden = mode !== 'all' || table.classList.contains('all');
    filter.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.filter === mode)));
  }
  filter.querySelectorAll('button').forEach(b => b.addEventListener('click', () => { mode = b.dataset.filter; applyFilter(); }));

  // Live readouts: next tide, water level gauge
  const gauge = page.querySelector('[data-gauge]'), nextEl = page.querySelector('[data-tide-next]');
  function tick() {
    const n = now(), today = stamp(n).slice(0, 10);
    rows.forEach(r => r.classList.toggle('today', r.dataset.day === today));
    events.forEach(e => e.el.classList.toggle('past', e.ms < n));
    if (!inData()) { gauge.hidden = true; return; }
    const l = level(n), mins = Math.round((l.next.ms - n) / 60000);
    nextEl.innerHTML = 'The tide is <b>' + (l.rising ? 'rising' : 'falling') + '</b>. Next: <b>' + (l.next.high ? 'high' : 'low') + ' tide at ' + clock(l.next.ms) + '</b>, in ' + (mins < 60 ? mins + ' min' : Math.floor(mins / 60) + ' h ' + pad(mins % 60) + ' min') + '.';
    gauge.hidden = false;
    gauge.querySelector('[data-gauge-value]').textContent = 'About ' + fmt(l.v);
    gauge.querySelector('[data-gauge-trend]').textContent = (l.rising ? '▲ Rising' : '▼ Falling') + ' · 45-day span ' + fmt(lo) + ' to ' + fmt(hi);
    gauge.querySelector('[data-gauge-water]').setAttribute('transform', 'translate(0 ' + (108 - 96 * (l.v - lo) / ((hi - lo) || 1)).toFixed(1) + ')');
  }
  const toggle = page.querySelector('[data-unit-toggle]');
  toggle.addEventListener('click', () => {
    metric = !metric;
    toggle.setAttribute('aria-pressed', String(metric));
    toggle.textContent = metric ? 'Show feet' : 'Show meters';
    page.querySelectorAll('[data-v]').forEach(el => { const v = Number(el.dataset.v), digits = (el.dataset.v.split('.')[1] || '').length > 1 ? 2 : 1; el.textContent = el.hasAttribute('data-bare') ? fmt(v, digits).replace(/ (ft|m)$/, '') : fmt(v, digits); });
    draw(); if (selected) select(selected); tick();
  });
  // First-screen week and fishing times: start at the station's today.
  const week = [...page.querySelectorAll('[data-wday]')], fish = [...page.querySelectorAll('[data-fday]')];
  function roll() {
    const today = stamp(now()).slice(0, 10);
    let n = 0;
    if (week.some(r => r.dataset.wday >= today)) week.forEach(r => { r.hidden = r.dataset.wday < today || ++n > 8; r.classList.toggle('today', r.dataset.wday === today); });
    if (fish.some(r => r.dataset.fday >= today)) fish.forEach(r => { r.hidden = r.dataset.fday < today; });
  }
  roll(); setInterval(roll, 60000);
  // Month calendar: switch month, print one sheet.
  const sheets = [...page.querySelectorAll('[data-sheet]')];
  page.querySelectorAll('[data-month]').forEach(b => b.addEventListener('click', () => {
    page.querySelectorAll('[data-month]').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    sheets.forEach(x => { x.hidden = x.dataset.sheet !== b.dataset.month; });
  }));
  const printMonth = page.querySelector('[data-print-month]');
  if (printMonth) printMonth.addEventListener('click', () => {
    const sheet = sheets.find(x => !x.hidden).cloneNode(true), style = document.createElement('style');
    sheet.classList.add('print-sheet'); style.textContent = '@page{size:landscape;margin:9mm}';
    document.body.append(sheet); document.head.append(style); document.body.classList.add('print-month');
    addEventListener('afterprint', () => { sheet.remove(); style.remove(); document.body.classList.remove('print-month'); }, {once: true});
    window.print();
  });
  page.querySelector('[data-print]').addEventListener('click', () => window.print());
  const startDay = stamp(Math.max(firstDay, Math.min(lastDay, now()))).slice(0, 10);
  select(rows.some(r => r.dataset.day === startDay) ? startDay : rows[0].dataset.day);
  applyFilter(); tick(); setInterval(() => { tick(); }, 30000);
})();
