(() => {
  const root = document.querySelector('.ice-packing');
  if (!root) return;
  const format = root.querySelector('#packing-format');
  const overnight = root.querySelector('[data-overnight]');
  function update() {
    overnight.hidden = format.value === 'day';
    const choices = [...root.querySelectorAll('fieldset:not([hidden]) select')];
    const count = value => choices.filter(x => x.value === value).length;
    root.querySelector('#packing-progress').textContent = `${count('pack')} to pack · ${count('supplied')} confirmed by operator · ${count('skip')} not needed · ${count('ask')} still to decide. Check access and safety with your operator.`;
  }
  // Choices are kept in this browser for this page until the visitor resets them.
  const KEY = 'castward.packing:' + location.pathname, selects = () => [...root.querySelectorAll('fieldset select')];
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify({format: format.value, items: Object.fromEntries(selects().map(x => [x.getAttribute('aria-label'), x.value]))})); } catch {} };
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) || 'null');
    if (saved && saved.items) {
      if ([...format.options].some(o => o.value === saved.format)) format.value = saved.format;
      selects().forEach(x => { const v = saved.items[x.getAttribute('aria-label')]; if ([...x.options].some(o => o.value === v)) x.value = v; });
    }
  } catch {}
  root.addEventListener('change', () => { update(); save(); });
  function finishPrint() {
    document.body.classList.remove('packing-print-mode');
    document.querySelectorAll('.packing-print-path').forEach(x => x.classList.remove('packing-print-path'));
    root.querySelector('.packing-print-heading')?.remove();
  }
  window.addEventListener('afterprint', finishPrint);
  root.querySelector('#packing-print').addEventListener('click', () => {
    finishPrint();
    const heading = document.createElement('h2');
    heading.className = 'packing-print-heading';
    heading.textContent = document.querySelector('h1')?.textContent || document.title;
    root.prepend(heading);
    for (let parent = root.parentElement; parent; parent = parent.parentElement) {
      parent.classList.add('packing-print-path');
    }
    document.body.classList.add('packing-print-mode');
    try { window.print(); } catch (error) { finishPrint(); throw error; }
  });
  root.querySelector('#packing-reset').addEventListener('click', () => {
    root.querySelectorAll('fieldset select').forEach(x => { x.value = x.dataset.default || 'ask'; });
    try { localStorage.removeItem(KEY); } catch {}
    update();
  });
  update();
})();
