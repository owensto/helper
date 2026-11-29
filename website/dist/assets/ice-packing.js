(() => {
  const root = document.querySelector('.ice-packing');
  if (!root) return;
  const format = root.querySelector('#packing-format');
  const overnight = root.querySelector('[data-overnight]');
  function update() {
    overnight.hidden = format.value === 'day';
    const choices = [...root.querySelectorAll('fieldset:not([hidden]) select')];
    const count = value => choices.filter(x => x.value === value).length;
    root.querySelector('#packing-progress').textContent = `${count('pack')} to pack · ${count('supplied')} confirmed by operator · ${count('skip')} not needed · ${count('ask')} still to decide. This is a packing plan, not a safety or access check.`;
  }
  root.addEventListener('change', update);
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
    root.querySelectorAll('fieldset select').forEach(x => { x.value = 'ask'; });
    update();
  });
  update();
})();
