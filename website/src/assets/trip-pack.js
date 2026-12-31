(() => {
  const first = selector => document.querySelector(selector);
  const card = first('#cc-card .cc-card-links');
  const anchor = card || first('[data-fishing-calendar]') || first('.lic-step, .lic-jump') ||
    first('#main > section') || first('#main h1');
  if (!anchor) return;

  const key = 'castward.trip-pack.v1';
  const gear = [
    ['combo', '7 ft medium spinning rod and 2500 reel combo'],
    ['leader', '10 lb fluorocarbon fishing leader'],
    ['pliers', 'Long-nose fishing pliers with line cutters'],
    ['scale', '50 lb digital fishing scale with sling'],
    ['tray', '3600 tackle tray with adjustable dividers'],
    ['holder', 'Waterproof fishing license holder with lanyard']
  ];
  const pack = document.createElement('details');
  pack.className = 'trip-pack';
  pack.innerHTML = `
    <summary>Pack My Trip &amp; Tackle-Box Checklist <span aria-live="polite"></span></summary>
    <div class="tp-body">
      <p>Freshwater starter kit · Check what you have. Match the rod and line to your target fish.</p>
      <div class="tp-actions"><label>Trip date <input type="date"></label>
      ${first('[data-cal-grid]') ? '<button type="button" data-day>Use selected calendar day</button>' : ''}</div>
      <div class="tp-items"></div>
      <div class="tp-actions">
        <button type="button" data-copy>Copy trip list</button>
        <button type="button" data-print>Print trip list</button>
        <button type="button" data-clear>Uncheck all</button>
      </div>
      <small></small>
      <div role="status"></div>
      <textarea hidden readonly aria-label="Trip list for manual copy" rows="9"></textarea>
    </div>`;
  anchor.after(pack);
  const get = selector => pack.querySelector(selector);
  const date = get('input');
  const status = get('[role=status]');
  const manual = get('textarea');
  const slug = location.pathname.split('/').filter(Boolean).pop();
  const boxes = gear.map(([id, name]) => {
    const row = document.createElement('div');
    const product = 'pack-' + id;
    const params = new URLSearchParams({
      k: name, tag: 'mediaatlas08-20', ascsubtag: 'castward_' + slug + '_' + product
    });
    row.innerHTML = `<label><input type="checkbox" value="${id}">${name}</label>
      <a href="https://www.amazon.com/s?${params}" target="_blank" rel="sponsored nofollow noopener noreferrer"
         data-track-src="amz:${product}" data-amz-product="${product}" data-outbound="shopping"
         aria-label="Search Amazon for ${name}">Amazon ↗</a>`;
    get('.tp-items').append(row);
    return row.querySelector('input');
  });

  function refresh(save) {
    const packed = boxes.filter(box => box.checked).map(box => box.value);
    get('summary span').textContent = packed.length + ' / ' + boxes.length + ' packed';
    manual.hidden = true;
    status.textContent = '';
    try {
      if (save) localStorage.setItem(key, JSON.stringify({date: date.value, packed}));
      get('small').textContent = 'One list shared across Castward on this browser.';
    } catch {
      get('small').textContent = 'Storage unavailable. Copy your list before you leave.';
    }
  }
  function restore() {
    try {
      const state = JSON.parse(localStorage.getItem(key)) || {};
      date.value = state.date || '';
      boxes.forEach(box => box.checked = Array.isArray(state.packed) && state.packed.includes(box.value));
      refresh(false);
    } catch {
      refresh(true);
    }
  }
  restore();
  window.addEventListener('storage', event => { if (event.key === key) restore(); });
  window.addEventListener('pageshow', event => { if (event.persisted) restore(); });
  pack.addEventListener('change', () => refresh(true));
  get('[data-clear]').onclick = () => {
    boxes.forEach(box => box.checked = false);
    refresh(true);
  };
  if (get('[data-day]')) get('[data-day]').onclick = () => {
    const selected = first('[data-cal-grid] [aria-pressed="true"]');
    if (!selected) return;
    // The calendar stores a zero-based month in data-key.
    const [year, month, day] = selected.dataset.key.split('-').map(Number);
    date.value = [year, month + 1, day].map(n => String(n).padStart(2, '0')).join('-');
    refresh(true);
  };
  function list() {
    return ['Castward | Freshwater trip' + (date.value ? ' | ' + date.value : ''),
      ...gear.map(([, name], i) => (boxes[i].checked ? '[x] ' : '[ ] ') + name)].join('\n');
  }
  get('[data-copy]').onclick = async () => {
    try {
      await navigator.clipboard.writeText(list());
      status.textContent = 'Trip list copied.';
    } catch {
      manual.value = list();
      manual.hidden = false;
      manual.select();
      status.textContent = 'Copy the selected text.';
    }
  };
  get('[data-print]').onclick = () => {
    const sheet = document.createElement('pre');
    sheet.id = 'trip-pack-print';
    sheet.textContent = list();
    document.body.append(sheet);
    try { window.print(); } finally { sheet.remove(); }
  };
})();
