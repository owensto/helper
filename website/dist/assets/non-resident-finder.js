(function () {
  'use strict';

  function formatUsd(n) {
    if (n === null || n === undefined || Number.isNaN(Number(n))) return 'See state site';
    const num = Number(n);
    return Number.isInteger(num) ? ('$' + num) : ('$' + num.toFixed(2));
  }

  function compareTwoStates(stateA, stateB, period) {
    const key = (period === 'd7' || period === 'year') ? period : 'd3';
    const optA = stateA && stateA[key] ? stateA[key] : null;
    const optB = stateB && stateB[key] ? stateB[key] : null;
    if (!stateA) return {valid: false, summary: 'Select a destination state.'};
    if (!stateB || stateB.id === stateA.id) {
      return {
        valid: true,
        single: true,
        stateA,
        optA,
        diff: null,
        cheaper: null,
      };
    }
    let diff = null;
    let cheaper = null;
    if (optA && optB) {
      diff = Math.round(Math.abs(optA.price - optB.price) * 100) / 100;
      if (optA.price < optB.price) cheaper = stateA.name;
      else if (optB.price < optA.price) cheaper = stateB.name;
      else cheaper = 'tie';
    }
    return {
      valid: true,
      single: false,
      stateA,
      stateB,
      optA,
      optB,
      diff,
      cheaper,
    };
  }

  function filterAndSortStates(rows, criteria) {
    const q = String((criteria && criteria.query) || '').trim().toLowerCase();
    const budget = String((criteria && criteria.budget) || '').trim();
    const expiry = String((criteria && criteria.expiry) || '').trim();
    const sortBy = String((criteria && criteria.sortBy) || 'name-asc').trim();

    const filtered = rows.filter(row => {
      const name = String(row.name || '').toLowerCase();
      if (q && !name.includes(q)) return false;
      if (expiry && String(row.expiry || '') !== expiry) return false;
      if (budget === 'd3-25') {
        if (row.d3 === null || row.d3 === undefined || row.d3 >= 25) return false;
      } else if (budget === 'd7-40') {
        if (row.d7 === null || row.d7 === undefined || row.d7 >= 40) return false;
      } else if (budget === 'year-60') {
        if (row.year === null || row.year === undefined || row.year >= 60) return false;
      }
      return true;
    });

    const numVal = (v, missing) => (v === null || v === undefined || Number.isNaN(Number(v)) ? missing : Number(v));
    filtered.sort((a, b) => {
      if (sortBy === 'd3-asc') {
        return (numVal(a.d3, 99999) - numVal(b.d3, 99999)) || a.name.localeCompare(b.name);
      }
      if (sortBy === 'd7-asc') {
        return (numVal(a.d7, 99999) - numVal(b.d7, 99999)) || a.name.localeCompare(b.name);
      }
      if (sortBy === 'year-asc') {
        return (numVal(a.year, 99999) - numVal(b.year, 99999)) || a.name.localeCompare(b.name);
      }
      if (sortBy === 'year-desc') {
        return (numVal(b.year, -1) - numVal(a.year, -1)) || a.name.localeCompare(b.name);
      }
      return a.name.localeCompare(b.name);
    });
    return filtered;
  }

  if (typeof module !== 'undefined') {
    module.exports = {formatUsd, compareTwoStates, filterAndSortStates};
  }
  if (typeof document === 'undefined') return;

  const dataEl = document.getElementById('nr-data');
  const table = document.querySelector('table[data-lic-sort]');
  if (!dataEl || !table || !table.tBodies[0]) return;

  let states = [];
  try {
    states = JSON.parse(dataEl.textContent || '[]');
  } catch (_) {
    return;
  }
  const byId = new Map(states.map(s => [s.id, s]));

  const stateAEl = document.querySelector('[data-nr-state]');
  const stateBEl = document.querySelector('[data-nr-state-b]');
  const daysEl = document.querySelector('[data-nr-days]');
  const resultEl = document.querySelector('[data-nr-result]');

  const searchEl = document.querySelector('[data-nr-q]');
  const budgetEl = document.querySelector('[data-nr-budget]');
  const expiryEl = document.querySelector('[data-nr-expiry]');
  const sortEl = document.querySelector('[data-nr-sort]');
  const statusEl = document.querySelector('[data-nr-status]');
  const emptyEl = document.querySelector('[data-nr-empty]');
  const printBtn = document.querySelector('[data-nr-print]');
  const resetBtns = document.querySelectorAll('[data-nr-reset]');

  const PERIOD_LABELS = {
    d3: '3-day weekend',
    d7: '7-day week',
    year: 'Full year',
  };

  function esc(str) {
    return String(str || '').replace(/[&<>"']/g, c => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    }[c]));
  }

  function renderCard(state, opt, period) {
    const label = PERIOD_LABELS[period] || '3-day weekend';
    const priceHtml = opt
      ? '<strong class="nr-price">' + esc(formatUsd(opt.price)) + '</strong>'
      : '<strong class="nr-price">See state site</strong>';
    const detail = opt
      ? esc(opt.label) + (opt.notes && opt.notes.length ? ' · ' + esc(opt.notes.join(' · ')) : '')
      : 'Confirm current fee directly with ' + esc(state.agency);
    const expiryNote = period === 'year' ? (' · Valid: ' + esc(state.expiryLabel)) : '';
    const buyLink = state.buyUrl
      ? ' · <a class="link" href="' + esc(state.buyUrl) + '" rel="noopener noreferrer" target="_blank">Official agency site</a>'
      : '';
    return (
      '<div class="nr-card">' +
      '<div class="nr-card-kicker">' + esc(state.name) + ' · ' + esc(label) + '</div>' +
      priceHtml +
      '<p class="nr-card-detail">' + detail + expiryNote + '</p>' +
      '<p class="nr-card-links"><a class="link" href="' + esc(state.path) + '">Full ' + esc(state.name) + ' guide &amp; stamps</a>' + buyLink + '</p>' +
      '</div>'
    );
  }

  function updateCalculator() {
    if (!resultEl || !stateAEl || !daysEl) return;
    const sA = byId.get(stateAEl.value);
    const sB = stateBEl && stateBEl.value ? byId.get(stateBEl.value) : null;
    const period = daysEl.value || 'd3';
    const cmp = compareTwoStates(sA, sB, period);
    if (!cmp.valid) {
      resultEl.textContent = cmp.summary;
      return;
    }
    if (cmp.single) {
      resultEl.innerHTML = '<div class="nr-cards nr-cards-one">' + renderCard(cmp.stateA, cmp.optA, period) + '</div>';
      return;
    }
    let deltaHtml = '';
    if (cmp.cheaper === 'tie') {
      deltaHtml = '<p class="nr-delta">Both states list the same adult non-resident base price (' + esc(formatUsd(cmp.optA.price)) + ') for ' + esc(PERIOD_LABELS[period].toLowerCase()) + '.</p>';
    } else if (cmp.cheaper) {
      deltaHtml = '<p class="nr-delta"><strong>' + esc(cmp.cheaper) + '</strong> is <strong>' + esc(formatUsd(cmp.diff)) + ' less</strong> for a ' + esc(PERIOD_LABELS[period].toLowerCase()) + ' base licence (species stamps excluded).</p>';
    } else {
      deltaHtml = '<p class="nr-delta">Compare agency pages directly when one state does not list a base online price for this trip length.</p>';
    }
    resultEl.innerHTML =
      '<div class="nr-cards">' +
      renderCard(cmp.stateA, cmp.optA, period) +
      renderCard(cmp.stateB, cmp.optB, period) +
      '</div>' + deltaHtml;
  }

  const tbody = table.tBodies[0];
  const trList = Array.from(tbody.rows);
  const rowRecords = trList.map(tr => {
    const numAttr = v => (v === '' || v === undefined || v === '99999' ? null : Number(v));
    return {
      tr,
      id: tr.dataset.id || '',
      name: tr.dataset.n || '',
      expiry: tr.dataset.exp || 'fixed',
      d3: numAttr(tr.dataset.d3),
      d7: numAttr(tr.dataset.d7),
      year: numAttr(tr.dataset.yr),
    };
  });

  function applyTable() {
    const matched = filterAndSortStates(rowRecords, {
      query: searchEl ? searchEl.value : '',
      budget: budgetEl ? budgetEl.value : '',
      expiry: expiryEl ? expiryEl.value : '',
      sortBy: sortEl ? sortEl.value : 'name-asc',
    });
    const matchedSet = new Set(matched);
    for (const rec of rowRecords) {
      rec.tr.hidden = !matchedSet.has(rec);
    }
    for (const rec of matched) {
      tbody.appendChild(rec.tr);
    }
    if (statusEl) {
      statusEl.textContent = 'Showing ' + matched.length + ' of ' + rowRecords.length + ' states.';
    }
    if (emptyEl) {
      emptyEl.hidden = matched.length > 0;
    }
  }

  function resetAll() {
    if (searchEl) searchEl.value = '';
    if (budgetEl) budgetEl.value = '';
    if (expiryEl) expiryEl.value = '';
    if (sortEl) sortEl.value = 'name-asc';
    applyTable();
    if (searchEl) searchEl.focus();
  }

  [stateAEl, stateBEl, daysEl].forEach(el => {
    if (!el) return;
    el.addEventListener('change', updateCalculator);
  });
  [searchEl, budgetEl, expiryEl, sortEl].forEach(el => {
    if (!el) return;
    el.addEventListener('input', applyTable);
    el.addEventListener('change', applyTable);
  });
  const filterForm = document.getElementById('nr-filter-form');
  if (filterForm) {
    filterForm.addEventListener('submit', e => {
      e.preventDefault();
      applyTable();
    });
  }
  resetBtns.forEach(btn => btn.addEventListener('click', resetAll));
  if (printBtn) {
    printBtn.addEventListener('click', () => window.print());
  }

  updateCalculator();
})();
