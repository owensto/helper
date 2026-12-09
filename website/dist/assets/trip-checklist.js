(() => {
  const root = document.querySelector('.trip-tick-list');
  if (!root) return;
  const boxes = [...root.querySelectorAll('input[type="checkbox"]')];
  const key = 'castward-checklist:' + location.pathname;
  function update() {
    root.querySelector('.tick-progress').textContent = `${boxes.filter(box => box.checked).length} of ${boxes.length} items packed or confirmed.`;
  }
  try {
    const saved = JSON.parse(localStorage.getItem(key) || '[]');
    boxes.forEach((box, index) => { box.checked = saved[index] === true; });
  } catch (_) { /* The list also works when browser storage is unavailable. */ }
  root.addEventListener('change', () => {
    update();
    try { localStorage.setItem(key, JSON.stringify(boxes.map(box => box.checked))); } catch (_) {}
  });
  root.querySelector('.tick-reset').addEventListener('click', () => {
    boxes.forEach(box => { box.checked = false; });
    try { localStorage.removeItem(key); } catch (_) {}
    update();
  });
  root.querySelector('.tick-print').addEventListener('click', () => window.print());
  update();
})();
