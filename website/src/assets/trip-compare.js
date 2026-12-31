/* Date-only inputs stay in the device time zone; no URL state is generated. */
(function (host) {
  const order = ['new', 'first-quarter', 'full', 'last-quarter'];
  const labels = ['New moon', 'First quarter', 'Full moon', 'Last quarter'];
  function localDate(value) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) return null;
    const [y, m, d] = value.split('-').map(Number);
    const at = new Date(y, m - 1, d, 12);
    return at.getFullYear() === y && at.getMonth() === m - 1 && at.getDate() === d ? at : null;
  }
  function moon(value, rows) {
    const at = localDate(value);
    if (!at) return 'Moon data unavailable — select a valid date.';
    const phases = rows.map(([phase, utc]) => ({phase, at: new Date(utc)}));
    const i = phases.findIndex(p => p.at > at);
    if (i <= 0) return 'Moon data unavailable — outside the calendar data range.';
    const a = phases[i - 1], b = phases[i];
    const cycle = (order.indexOf(a.phase) + (at - a.at) / (b.at - a.at)) / 4;
    const illumination = Math.round((1 - Math.cos(2 * Math.PI * cycle)) * 50);
    const exact = phases.find(p => p.at.toDateString() === at.toDateString());
    const phase = exact ? labels[order.indexOf(exact.phase)] : cycle < .25 ? 'Waxing crescent' : cycle < .5 ? 'Waxing gibbous' : cycle < .75 ? 'Waning gibbous' : 'Waning crescent';
    return `${phase}; approximately ${illumination}% illuminated at device-local noon.`;
  }
  function mount(anchor) {
    const raw = document.querySelector('[data-cal-data]');
    if (!raw) return null;
    const rows = JSON.parse(raw.textContent);
    const key = 'castward.trip-compare.v1';
    const section = document.createElement('section');
    section.className = 'trip-compare';
    section.id = 'trip-compare';
    section.innerHTML = `<h2>Compare two trip dates</h2>
      <p>Keep two local trip checks side by side. Moon facts do not predict a catch. Tide, wind, and access notes are your entries.</p>
      <p data-compare-zone></p><div class="tc-grid">${['A', 'B'].map(slot => `<fieldset data-slot="${slot}"><legend>Date ${slot}</legend>
      <label>Trip date ${slot}<input type="date" data-field="date"></label><button type="button" data-select-day>Use selected calendar day for ${slot}</button>
      <p data-moon role="status"></p>
      <label>Place / water<input data-field="place" maxlength="150" placeholder="Town, lake, or coast"></label>
      <label>Tide station / local time zone<input data-field="station" maxlength="150" placeholder="Station ID and forecast time zone"></label>
      ${['Tide', 'Wind', 'Access'].map(field => `<label>${field} — local check<input data-field="${field.toLowerCase()}" maxlength="300" placeholder="${field === 'Tide' ? 'Time, height, datum; or non-tidal water' : field === 'Wind' ? 'Direction, speed, gusts, forecast time' : 'Open hours, closures, launch or shore entry'}"></label><label class="tc-check"><input type="checkbox" data-field="${field.toLowerCase()}Checked">${field} checked for this date</label>`).join('')}
      <label>Target species<input data-field="species" maxlength="100" placeholder="Species to identify"></label>
      <label>Licence / zone notes<input data-field="license" maxlength="200" placeholder="Jurisdiction, permits, rule check date"></label>
      <p><a href="/species/">Species guide</a> · <a href="/fishing-licenses/">Licence and rules</a></p>
      <p data-missing role="status"></p></fieldset>`).join('')}</div>
      <p class="tc-sources"><a href="https://tidesandcurrents.noaa.gov/">NOAA Tides &amp; Currents</a> · <a href="https://waterdata.usgs.gov/">USGS river gauges</a> · <a href="/tools/weather/">Local weather tool</a></p>
      <p class="small">Moon illumination is an estimate between the phase times already in this calendar. Local conditions do not load automatically.</p>
      <div class="tp-actions"><button type="button" data-compare-copy>Copy two-date brief</button><button type="button" data-compare-print>Print two-date brief</button></div>
      <p data-compare-status role="status"></p><textarea hidden readonly aria-label="Two-date brief for manual copy" rows="12"></textarea>`;
    anchor.before(section);
    const cards = [...section.querySelectorAll('[data-slot]')];
    const zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    section.querySelector('[data-compare-zone]').textContent = 'Moon dates and noon estimates use the device time zone: ' + zone + '. Record the local forecast time zone in each card.';
    const status = section.querySelector('[data-compare-status]');
    const manual = section.querySelector('textarea');
    function states() {
      return cards.map(card => Object.fromEntries([...card.querySelectorAll('[data-field]')].map(el => [el.dataset.field, el.type === 'checkbox' ? el.checked : el.value])));
    }
    function refresh(save = true) {
      const data = states();
      cards.forEach((card, i) => {
        const s = data[i];
        card.querySelector('[data-moon]').textContent = moon(s.date, rows);
        const missing = ['tide', 'wind', 'access'].filter(k => !s[k].trim() || !s[k + 'Checked']);
        card.querySelector('[data-missing]').textContent = (!s.station.trim() ? 'Tide station/time zone not recorded. ' : '') +
          (missing.length ? 'Not verified: ' + missing.join(', ') + '.' : 'Local checklist complete from your notes. Recheck before departure.') +
          (s.date && s.date === data[1 - i].date ? ' Both cards use the same date.' : '');
      });
      manual.hidden = true;
      if (save) {
        try { localStorage.setItem(key, JSON.stringify(data)); status.textContent = 'Saved on this browser.'; }
        catch { status.textContent = 'Storage unavailable. Copy your brief before you leave.'; }
      }
    }
    function restore() {
      try {
        const data = JSON.parse(localStorage.getItem(key));
        cards.forEach((card, i) => card.querySelectorAll('[data-field]').forEach(el => {
          const value = data?.[i]?.[el.dataset.field];
          if (el.type === 'checkbox') el.checked = value === true;
          else el.value = typeof value === 'string' ? value.slice(0, el.maxLength > 0 ? el.maxLength : 10) : '';
        }));
      } catch { status.textContent = 'Saved data unavailable. You can still use and copy this brief.'; }
      refresh(false);
    }
    restore();
    section.addEventListener('input', event => {
      const card = event.target.closest('[data-slot]');
      const field = event.target.dataset.field;
      if (card && ['date', 'place', 'station'].includes(field)) {
        card.querySelectorAll('[type=checkbox]').forEach(el => el.checked = false);
      } else if (card && ['tide', 'wind', 'access'].includes(field)) {
        card.querySelector(`[data-field="${field}Checked"]`).checked = false;
      }
      refresh();
    });
    section.addEventListener('change', () => refresh());
    cards.forEach(card => card.querySelector('[data-select-day]').onclick = () => {
      const selected = document.querySelector('[data-cal-grid] [aria-pressed="true"]');
      if (!selected) { status.textContent = 'Select a calendar day first.'; return; }
      const [year, month, day] = selected.dataset.key.split('-').map(Number);
      card.querySelector('[data-field=date]').value = `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
      card.querySelectorAll('[type=checkbox]').forEach(el => el.checked = false);
      refresh();
    });
    window.addEventListener('storage', event => { if (event.key === key) restore(); });
    window.addEventListener('pageshow', event => { if (event.persisted) restore(); });
    function lines(s, i) {
      return ['Date ' + (i ? 'B' : 'A') + ': ' + (s.date || 'Not selected'), moon(s.date, rows),
        'Place: ' + (s.place || 'Not recorded'), 'Tide station / local time zone: ' + (s.station || 'Not recorded'),
        ...['tide', 'wind', 'access'].map(k => `${k[0].toUpperCase() + k.slice(1)} ${s[k + 'Checked'] && s[k].trim() ? '[checked]' : '[not verified]'}: ${s[k] || 'No data entered'}`),
        'Species: ' + (s.species || 'Not selected') + ' | https://castward.app/species/',
        'Licence: ' + (s.license || 'Not verified') + ' | https://castward.app/fishing-licenses/'];
    }
    function text() {
      const columns = states().map(lines);
      return ['Castward | Two-date trip brief', 'Device time zone: ' + zone,
        ...columns[0].map((line, i) => line + '\t' + columns[1][i]),
        '', 'Moon illumination is approximate. Local notes are user-entered; recheck before departure.'].join('\n');
    }
    function printNode() {
      const sheet = document.createElement('section'); sheet.id = 'trip-pack-print';
      const title = document.createElement('h2'); title.textContent = 'Castward | Two-date trip brief'; sheet.append(title);
      const note = document.createElement('p'); note.textContent = 'Device time zone: ' + zone + '. Moon illumination is approximate. Local notes are user-entered; recheck before departure.'; sheet.append(note);
      const grid = document.createElement('div'); grid.className = 'tc-print-grid';
      states().forEach((s, i) => { const col = document.createElement('div'); lines(s, i).forEach(line => { const p = document.createElement('p'); p.textContent = line; col.append(p); }); grid.append(col); });
      sheet.append(grid); return sheet;
    }
    section.querySelector('[data-compare-copy]').onclick = async () => {
      try { await navigator.clipboard.writeText(text()); status.textContent = 'Two-date brief copied.'; }
      catch { manual.value = text(); manual.hidden = false; manual.select(); status.textContent = 'Copy the selected brief.'; }
    };
    section.querySelector('[data-compare-print]').onclick = () => {
      const sheet = printNode(); document.body.append(sheet);
      try { window.print(); } finally { sheet.remove(); }
    };
    return {text, printNode};
  }
  const api = {localDate, moon, mount};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else host.CastwardCompare = api;
})(typeof window === 'undefined' ? globalThis : window);
