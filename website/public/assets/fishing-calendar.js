(() => {
  const root = document.querySelector('[data-fishing-calendar]');
  const raw = document.querySelector('[data-cal-data]');
  if (!root || !raw) return;
  const LABEL = {'new':'New moon','first-quarter':'First quarter','full':'Full moon','last-quarter':'Last quarter'};
  const ICON = {'new':'🌑','first-quarter':'🌓','full':'🌕','last-quarter':'🌗'};
  const phases = JSON.parse(raw.textContent).map(([phase, utc]) => ({phase, at: new Date(utc.replace('Z', ':00Z'))}));
  const grid = root.querySelector('[data-cal-grid]'), title = root.querySelector('[data-cal-title]');
  const first = new Date(phases[0].at.getFullYear(), phases[0].at.getMonth(), 1);
  const lastPhase = phases[phases.length - 1].at, last = new Date(lastPhase.getFullYear(), lastPhase.getMonth(), 1);
  const now = new Date();
  let view = new Date(now.getFullYear(), now.getMonth(), 1);
  if (view < first) view = first;
  if (view > last) view = last;
  const time = d => d.toLocaleTimeString([], {hour: 'numeric', minute: '2-digit'});
  const key = d => d.getFullYear() + '-' + d.getMonth() + '-' + d.getDate();
  const byDay = new Map(phases.map(p => [key(p.at), p]));
  function draw() {
    title.textContent = view.toLocaleDateString([], {month: 'long', year: 'numeric'});
    const days = new Date(view.getFullYear(), view.getMonth() + 1, 0).getDate();
    let html = '';
    for (let i = 0; i < 7; i++) html += '<span>' + new Date(2026, 1, 1 + i).toLocaleDateString([], {weekday: 'short'}) + '</span>';
    for (let i = 0; i < view.getDay(); i++) html += '<div class="cal-empty"></div>';
    for (let d = 1; d <= days; d++) {
      const date = new Date(view.getFullYear(), view.getMonth(), d), p = byDay.get(key(date));
      const cls = [p ? (p.phase === 'new' || p.phase === 'full' ? 'cal-spring' : 'cal-neap') : '', key(date) === key(now) ? 'cal-today' : ''].join(' ').trim();
      html += '<div' + (cls ? ' class="' + cls + '"' : '') + '><b>' + d + '</b>' + (p ? '<small>' + ICON[p.phase] + ' ' + LABEL[p.phase] + '<br>' + time(p.at) + '</small>' : '') + '</div>';
    }
    grid.innerHTML = html;
    root.querySelector('[data-cal-prev]').disabled = view <= first;
    root.querySelector('[data-cal-next-month]').disabled = view >= last;
  }
  root.querySelector('[data-cal-prev]').addEventListener('click', () => { view = new Date(view.getFullYear(), view.getMonth() - 1, 1); draw(); });
  root.querySelector('[data-cal-next-month]').addEventListener('click', () => { view = new Date(view.getFullYear(), view.getMonth() + 1, 1); draw(); });
  const next = phases.filter(p => p.at > now).slice(0, 2);
  if (next.length) root.querySelector('[data-cal-next]').textContent = 'Next: ' + next.map(p => LABEL[p.phase] + ' on ' + p.at.toLocaleDateString([], {weekday: 'long', month: 'long', day: 'numeric'}) + ' at ' + time(p.at)).join('. Then: ') + ' (your local time).';
  draw();
})();
