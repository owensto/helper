(function () {
  'use strict';

  const MONTH_MAP = {
    jan: 'january', january: 'january',
    feb: 'february', february: 'february',
    mar: 'march', march: 'march',
    apr: 'april', april: 'april',
    may: 'may',
    jun: 'june', june: 'june',
    jul: 'july', july: 'july',
    aug: 'august', august: 'august',
    sep: 'september', sept: 'september', september: 'september',
    oct: 'october', october: 'october',
    nov: 'november', november: 'november',
    dec: 'december', december: 'december',
  };
  const MONTH_ORDER = [
    'january', 'february', 'march', 'april', 'may', 'june',
    'july', 'august', 'september', 'october', 'november', 'december',
  ];
  const MONTH_RE = /\b(january|february|march|april|may|june|july|august|september|october|november|december|jan\.?|feb\.?|mar\.?|apr\.?|jun\.?|jul\.?|aug\.?|sept\.?|sep\.?|oct\.?|nov\.?|dec\.?)\b/gi;

  function extractMonths(dates2027, dates2026) {
    const found = new Set();
    for (const text of [dates2027 || '', dates2026 || '']) {
      let m;
      MONTH_RE.lastIndex = 0;
      while ((m = MONTH_RE.exec(String(text))) !== null) {
        const key = m[1].toLowerCase().replace(/\.$/, '');
        if (MONTH_MAP[key]) found.add(MONTH_MAP[key]);
      }
    }
    return MONTH_ORDER.filter(m => found.has(m));
  }

  function filterRows(rows, criteria) {
    const q = String((criteria && criteria.query) || '').trim().toLowerCase();
    const month = String((criteria && criteria.month) || '').trim().toLowerCase();
    const visitor = String((criteria && criteria.visitor) || '').trim().toLowerCase();
    const only2027 = Boolean(criteria && criteria.only2027);

    return rows.filter(row => {
      const name = String(row.name || '').toLowerCase();
      if (q && !name.includes(q)) return false;
      const rowMonths = Array.isArray(row.months) ? row.months : [];
      if (month === 'none') {
        if (rowMonths.length > 0) return false;
      } else if (month) {
        if (!rowMonths.includes(month)) return false;
      }
      if (visitor && String(row.visitor || '').toLowerCase() !== visitor) return false;
      if (only2027 && !row.has2027) return false;
      return true;
    });
  }

  if (typeof module !== 'undefined') {
    module.exports = {extractMonths, filterRows};
  }
  if (typeof document === 'undefined') return;

  const form = document.getElementById('fd-controls');
  const table = document.querySelector('table[data-free]');
  if (!form || !table || !table.tBodies[0]) return;

  const searchInput = form.querySelector('[data-free-q]');
  const monthSelect = form.querySelector('[data-free-m]');
  const visitorSelect = form.querySelector('[data-free-v]');
  const yearCheck = form.querySelector('[data-free-27]');
  const statusEl = form.querySelector('[data-free-status]');
  const emptyEl = document.querySelector('[data-free-empty]');
  const printBtn = form.querySelector('[data-free-print]');
  const resetBtns = document.querySelectorAll('[data-free-reset]');

  const trList = Array.from(table.tBodies[0].rows);
  const rowRecords = trList.map((tr, idx) => ({
    idx,
    tr,
    name: tr.dataset.n || '',
    months: (tr.dataset.m || '').split(',').filter(Boolean),
    visitor: tr.dataset.v || 'unknown',
    has2027: tr.dataset.y === '1',
  }));

  function apply() {
    const matched = filterRows(rowRecords, {
      query: searchInput ? searchInput.value : '',
      month: monthSelect ? monthSelect.value : '',
      visitor: visitorSelect ? visitorSelect.value : '',
      only2027: yearCheck ? yearCheck.checked : false,
    });
    const matchedIdx = new Set(matched.map(r => r.idx));
    for (const rec of rowRecords) {
      rec.tr.hidden = !matchedIdx.has(rec.idx);
    }
    if (statusEl) {
      statusEl.textContent = 'Showing ' + matched.length + ' of ' + rowRecords.length + ' states with free fishing days.';
    }
    if (emptyEl) {
      emptyEl.hidden = matched.length > 0;
    }
  }

  function resetAll() {
    if (searchInput) searchInput.value = '';
    if (monthSelect) monthSelect.value = '';
    if (visitorSelect) visitorSelect.value = '';
    if (yearCheck) yearCheck.checked = false;
    apply();
    if (searchInput) searchInput.focus();
  }

  form.addEventListener('submit', event => {
    event.preventDefault();
    apply();
  });
  [searchInput, monthSelect, visitorSelect, yearCheck].forEach(el => {
    if (!el) return;
    el.addEventListener('input', apply);
    el.addEventListener('change', apply);
  });
  resetBtns.forEach(btn => btn.addEventListener('click', resetAll));
  if (printBtn) {
    printBtn.addEventListener('click', () => window.print());
  }
  apply();
})();
