(function () {
  function fmtUsd(val) {
    if (val === null || val === undefined || Number.isNaN(Number(val))) return 'See agency';
    var n = Number(val);
    return Number.isInteger(n) ? '$' + n : '$' + n.toFixed(2);
  }

  function filterStates(states, opts) {
    var q = String((opts && opts.query) || '').trim().toLowerCase();
    var stateId = (opts && opts.stateId) || '';
    var region = (opts && opts.region) || 'all';
    var water = (opts && opts.water) || 'all';
    var only2027 = Boolean(opts && opts.only2027);
    var onlyVisitors = Boolean(opts && opts.onlyVisitors);

    return states.filter(function (s) {
      if (stateId && s.id !== stateId) return false;
      if (region !== 'all' && s.region !== region) return false;
      if (water === 'freshwater' && s.hasSaltwater) return false;
      if ((water === 'saltwater' || water === 'both') && !s.hasSaltwater) return false;
      if (only2027 && !s.dates2027) return false;
      if (onlyVisitors && s.freeVisitor !== 'yes') return false;
      if (q) {
        var hay = (
          s.name + ' ' + s.code + ' ' + s.region + ' ' + s.waterLabel + ' ' +
          s.dates2027 + ' ' + s.dates2026 + ' ' + s.freeRule + ' ' + s.authorityName + ' ' + s.exemptions
        ).toLowerCase();
        var terms = q.split(/\s+/).filter(Boolean);
        for (var i = 0; i < terms.length; i++) {
          if (hay.indexOf(terms[i]) === -1) return false;
        }
      }
      return true;
    });
  }

  function estimateTripCost(state, opts) {
    var anglers = Math.max(1, Math.min(6, parseInt((opts && opts.anglers) || 2, 10) || 2));
    var residency = (opts && opts.residency) === 'resident' ? 'resident' : 'non-resident';
    var term = (opts && opts.term) || 'weekend';
    var isFreeDay = Boolean(opts && opts.isFreeDay);

    var unitPrice = null;
    var passLabel = '';
    var annualPrice = residency === 'resident' ? state.resAnnual : state.nrAnnual;
    var annualLabel = residency === 'resident' ? state.resAnnualLabel : state.nrAnnualLabel;

    if (residency === 'resident') {
      if (term === 'annual') {
        unitPrice = state.resAnnual;
        passLabel = state.resAnnualLabel;
      } else {
        unitPrice = state.resShort !== null && state.resShort !== undefined ? state.resShort : state.resAnnual;
        passLabel = state.resShortLabel || state.resAnnualLabel;
      }
    } else {
      if (term === 'annual') {
        unitPrice = state.nrAnnual;
        passLabel = state.nrAnnualLabel;
      } else if (term === 'week') {
        unitPrice = state.nr7Day !== null && state.nr7Day !== undefined ? state.nr7Day : state.nrAnnual;
        passLabel = state.nr7DayLabel || state.nrAnnualLabel;
      } else {
        unitPrice = state.nr3Day !== null && state.nr3Day !== undefined ? state.nr3Day : state.nrAnnual;
        passLabel = state.nr3DayLabel || state.nrAnnualLabel;
      }
    }

    var freeApplied = false;
    var freeStatus = '';
    if (!state.hasFreeDay) {
      freeStatus = state.name + ' does not list a statewide adult free fishing day. Standard fees apply (see youth/senior/marine exemptions).';
    } else if (isFreeDay) {
      if (residency === 'resident') {
        freeApplied = true;
        unitPrice = 0;
        passLabel = '2027 Free Fishing Day (base license waived for residents)';
        freeStatus = 'Base license waived ($0) on ' + (state.dates2027 || state.freeRule) + '. Special species tags, trout stamps, or park entry fees may still apply.';
      } else if (state.freeVisitor === 'yes') {
        freeApplied = true;
        unitPrice = 0;
        passLabel = '2027 Free Fishing Day (base license waived for non-residents)';
        freeStatus = 'Base license waived ($0) for visitors on ' + (state.dates2027 || state.freeRule) + '. Confirm species stamps and park fees on the agency site.';
      } else if (state.freeVisitor === 'no') {
        freeStatus = state.name + ' limits its free fishing days to state residents — non-resident anglers still need a paid license.';
      } else {
        freeStatus = 'Confirm non-resident eligibility directly with ' + state.authorityName + ' before relying on a free fishing day.';
      }
    } else {
      var visNote = state.freeVisitor === 'yes'
        ? 'open to non-residents'
        : state.freeVisitor === 'no'
          ? 'residents only'
          : 'confirm visitor rules with agency';
      freeStatus = (state.dates2027 ? '2027: ' + state.dates2027 : state.freeRule + (state.dates2026 ? ' (2026: ' + state.dates2026 + ')' : '')) + ' — ' + visNote + '.';
    }

    var total = unitPrice !== null && unitPrice !== undefined ? Number((unitPrice * anglers).toFixed(2)) : null;

    var breakEven = '';
    if (freeApplied) {
      breakEven = 'Trip scheduled on a qualifying free fishing day — $0 base license cost for all ' + anglers + ' angler' + (anglers > 1 ? 's' : '') + '.';
    } else if (term !== 'annual' && unitPrice && annualPrice && annualPrice > unitPrice) {
      var tripsNeeded = Math.ceil(annualPrice / unitPrice);
      var altTotal = Number((annualPrice * anglers).toFixed(2));
      breakEven = tripsNeeded <= 2
        ? 'Just 2 trips (' + fmtUsd(unitPrice * 2) + '/angler) beat or match the ' + fmtUsd(annualPrice) + ' annual pass (' + fmtUsd(altTotal) + ' for ' + anglers + ').'
        : tripsNeeded + ' trips/year (' + fmtUsd(unitPrice * tripsNeeded) + '/angler) beat the ' + fmtUsd(annualPrice) + ' annual pass.';
    } else if (term === 'annual' && annualPrice !== null) {
      breakEven = 'Annual pass covers repeated trips all license year at ' + fmtUsd(annualPrice) + ' per adult angler.';
    } else if (unitPrice !== null && annualPrice !== null && unitPrice >= annualPrice) {
      breakEven = 'Best value is already the annual license (' + fmtUsd(annualPrice) + '/angler) — no cheaper short-term pass applies.';
    }

    return {
      stateId: state.id,
      stateName: state.name,
      anglers: anglers,
      residency: residency,
      term: term,
      unitPrice: unitPrice,
      total: total,
      passLabel: passLabel,
      annualPrice: annualPrice,
      annualLabel: annualLabel,
      freeApplied: freeApplied,
      freeStatus: freeStatus,
      breakEven: breakEven,
    };
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { fmtUsd: fmtUsd, filterStates: filterStates, estimateTripCost: estimateTripCost };
  }

  if (typeof document === 'undefined') return;

  var dataEl = document.getElementById('ffd-data');
  if (!dataEl) return;

  var STATES;
  try {
    STATES = JSON.parse(dataEl.textContent);
  } catch (e) {
    return;
  }

  var byId = {};
  STATES.forEach(function (s) { byId[s.id] = s; });

  // Estimator elements
  var estStateSel = document.getElementById('ffd-est-state');
  var anglerBtns = document.querySelectorAll('[data-ffd-anglers]');
  var resBtns = document.querySelectorAll('[data-ffd-res]');
  var termBtns = document.querySelectorAll('[data-ffd-term]');
  var estFreeCb = document.getElementById('ffd-est-freeday');

  var eyebrowEl = document.querySelector('[data-ffd-est-eyebrow]');
  var totalEl = document.querySelector('[data-ffd-est-total]');
  var perEl = document.querySelector('[data-ffd-est-per]');
  var passEl = document.querySelector('[data-ffd-est-pass]');
  var breakEvenEl = document.querySelector('[data-ffd-est-breakeven]');
  var freeNoteEl = document.querySelector('[data-ffd-est-freeday-note]');
  var exemptEl = document.querySelector('[data-ffd-est-exempt]');
  var buyEl = document.querySelector('[data-ffd-est-buy]');
  var guideEl = document.querySelector('[data-ffd-est-guide]');
  var copyBudgetBtn = document.querySelector('[data-ffd-copy-budget]');
  var statusEl = document.querySelector('[data-ffd-est-status]');

  // Filter elements
  var searchInput = document.getElementById('ffd-search');
  var jumpStateSel = document.getElementById('ffd-jump-state');
  var regionSel = document.getElementById('ffd-region');
  var waterBtns = document.querySelectorAll('[data-ffd-water]');
  var only27Cb = document.getElementById('ffd-only-2027');
  var onlyVisCb = document.getElementById('ffd-only-visitors');
  var resetBtn = document.getElementById('ffd-reset');
  var emptyResetBtn = document.getElementById('ffd-empty-reset');
  var countEl = document.getElementById('ffd-count');
  var emptyEl = document.getElementById('ffd-empty');
  var tableEl = document.getElementById('ffd-table');
  var rows = Array.prototype.slice.call(document.querySelectorAll('[data-ffd-row]'));

  var estState = {
    stateId: estStateSel ? estStateSel.value : 'us-florida',
    anglers: 2,
    residency: 'non-resident',
    term: 'weekend',
    isFreeDay: false,
  };

  var filterState = {
    query: '',
    stateId: '',
    region: 'all',
    water: 'all',
    only2027: false,
    onlyVisitors: false,
  };

  var lastEstimate = null;

  function setGroupActive(btns, attr, val) {
    for (var i = 0; i < btns.length; i++) {
      var on = btns[i].getAttribute(attr) === String(val);
      btns[i].classList.toggle('is-active', on);
      btns[i].setAttribute('aria-pressed', String(on));
    }
  }

  function renderEstimator() {
    var st = byId[estState.stateId] || STATES[0];
    if (!st) return;
    var res = estimateTripCost(st, estState);
    lastEstimate = { state: st, estimate: res };

    var termLabel = estState.term === 'weekend' ? 'WEEKEND (1–3D)' : estState.term === 'week' ? 'WEEK (4–7D)' : 'ANNUAL PASS';
    var resLabel = estState.residency === 'resident' ? 'RESIDENT' : 'NON-RESIDENT';

    if (eyebrowEl) {
      eyebrowEl.textContent = st.name.toUpperCase() + ' · ' + res.anglers + ' ' + resLabel + ' ANGLER' + (res.anglers > 1 ? 'S' : '') + ' · ' + termLabel;
    }
    if (totalEl) totalEl.textContent = fmtUsd(res.total);
    if (perEl) perEl.textContent = fmtUsd(res.unitPrice) + ' / angler';
    if (passEl) {
      passEl.innerHTML = 'Recommended pass: <strong>' + escapeHtml(res.passLabel) + '</strong> (' +
        escapeHtml(fmtUsd(res.unitPrice)) + ' each). Annual option: ' + escapeHtml(fmtUsd(res.annualPrice)) + ' each.';
    }
    if (breakEvenEl) {
      breakEvenEl.innerHTML = '<strong>Annual break-even:</strong> ' + escapeHtml(res.breakEven || 'Check state schedule.');
    }
    if (freeNoteEl) {
      freeNoteEl.innerHTML = '<strong>2027 Free Fishing Days:</strong> ' + escapeHtml(res.freeStatus);
    }
    if (exemptEl) {
      exemptEl.innerHTML = '<strong>Youth &amp; Senior exemptions:</strong> ' + escapeHtml(st.exemptions);
    }
    if (buyEl) {
      buyEl.href = st.buyUrl;
      buyEl.textContent = 'Buy ' + st.name + ' License Online ↗';
    }
    if (guideEl) {
      guideEl.href = st.statePath;
      guideEl.textContent = st.name + ' Full Rules →';
    }

    rows.forEach(function (tr) {
      tr.classList.toggle('is-selected', tr.getAttribute('data-ffd-row') === st.id);
    });
  }

  function renderTable() {
    var visible = filterStates(STATES, filterState);
    var visibleIds = {};
    visible.forEach(function (s) { visibleIds[s.id] = true; });

    rows.forEach(function (tr) {
      var sid = tr.getAttribute('data-ffd-row');
      tr.hidden = !visibleIds[sid];
    });

    if (countEl) {
      countEl.textContent = 'Showing ' + visible.length + ' of ' + STATES.length + ' US states';
    }
    if (emptyEl) emptyEl.hidden = visible.length !== 0;
    if (tableEl) tableEl.hidden = visible.length === 0;
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function copyText(text, onDone) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(onDone).catch(function () { fallbackCopy(text, onDone); });
    } else {
      fallbackCopy(text, onDone);
    }
  }

  function fallbackCopy(text, onDone) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
    onDone();
  }

  if (estStateSel) {
    estStateSel.addEventListener('change', function () {
      estState.stateId = estStateSel.value;
      renderEstimator();
    });
  }

  for (var i = 0; i < anglerBtns.length; i++) {
    anglerBtns[i].addEventListener('click', function (ev) {
      estState.anglers = parseInt(ev.currentTarget.getAttribute('data-ffd-anglers'), 10) || 2;
      setGroupActive(anglerBtns, 'data-ffd-anglers', estState.anglers);
      renderEstimator();
    });
  }

  for (var j = 0; j < resBtns.length; j++) {
    resBtns[j].addEventListener('click', function (ev) {
      estState.residency = ev.currentTarget.getAttribute('data-ffd-res');
      setGroupActive(resBtns, 'data-ffd-res', estState.residency);
      renderEstimator();
    });
  }

  for (var k = 0; k < termBtns.length; k++) {
    termBtns[k].addEventListener('click', function (ev) {
      estState.term = ev.currentTarget.getAttribute('data-ffd-term');
      setGroupActive(termBtns, 'data-ffd-term', estState.term);
      renderEstimator();
    });
  }

  if (estFreeCb) {
    estFreeCb.addEventListener('change', function () {
      estState.isFreeDay = estFreeCb.checked;
      renderEstimator();
    });
  }

  if (copyBudgetBtn) {
    copyBudgetBtn.addEventListener('click', function () {
      if (!lastEstimate) return;
      var st = lastEstimate.state;
      var est = lastEstimate.estimate;
      var text =
        st.name + ' Fishing License Budget (' + est.anglers + ' ' + est.residency + ' angler' + (est.anglers > 1 ? 's' : '') + ')\n' +
        'Estimated Total: ' + fmtUsd(est.total) + ' (' + fmtUsd(est.unitPrice) + ' / angler — ' + est.passLabel + ')\n' +
        '2027 Free Fishing Days: ' + est.freeStatus + '\n' +
        'Official agency portal: ' + st.buyUrl + '\n' +
        'Calculated via https://castward.app/tools/free-fishing-days-2027/';
      copyText(text, function () {
        copyBudgetBtn.textContent = 'Copied Budget ✓';
        if (statusEl) statusEl.textContent = 'Copied ' + st.name + ' group trip license budget to clipboard.';
        window.setTimeout(function () { copyBudgetBtn.textContent = 'Copy Trip Budget'; }, 2400);
      });
    });
  }

  // Explorer listeners
  if (searchInput) {
    searchInput.addEventListener('input', function () {
      filterState.query = searchInput.value;
      renderTable();
    });
  }

  if (jumpStateSel) {
    jumpStateSel.addEventListener('change', function () {
      filterState.stateId = jumpStateSel.value;
      if (jumpStateSel.value && estStateSel) {
        estStateSel.value = jumpStateSel.value;
        estState.stateId = jumpStateSel.value;
        renderEstimator();
      }
      renderTable();
    });
  }

  if (regionSel) {
    regionSel.addEventListener('change', function () {
      filterState.region = regionSel.value;
      renderTable();
    });
  }

  for (var w = 0; w < waterBtns.length; w++) {
    waterBtns[w].addEventListener('click', function (ev) {
      filterState.water = ev.currentTarget.getAttribute('data-ffd-water');
      setGroupActive(waterBtns, 'data-ffd-water', filterState.water);
      renderTable();
    });
  }

  if (only27Cb) {
    only27Cb.addEventListener('change', function () {
      filterState.only2027 = only27Cb.checked;
      renderTable();
    });
  }

  if (onlyVisCb) {
    onlyVisCb.addEventListener('change', function () {
      filterState.onlyVisitors = onlyVisCb.checked;
      renderTable();
    });
  }

  function resetAll() {
    filterState = { query: '', stateId: '', region: 'all', water: 'all', only2027: false, onlyVisitors: false };
    if (searchInput) searchInput.value = '';
    if (jumpStateSel) jumpStateSel.value = '';
    if (regionSel) regionSel.value = 'all';
    if (only27Cb) only27Cb.checked = false;
    if (onlyVisCb) onlyVisCb.checked = false;
    setGroupActive(waterBtns, 'data-ffd-water', 'all');
    renderTable();
  }

  if (resetBtn) resetBtn.addEventListener('click', resetAll);
  if (emptyResetBtn) emptyResetBtn.addEventListener('click', resetAll);

  // Row "Estimate Trip Cost" click syncs into Estimator
  var pickBtns = document.querySelectorAll('[data-ffd-pick]');
  for (var p = 0; p < pickBtns.length; p++) {
    pickBtns[p].addEventListener('click', function (ev) {
      var sid = ev.currentTarget.getAttribute('data-ffd-pick');
      if (!byId[sid]) return;
      estState.stateId = sid;
      if (estStateSel) estStateSel.value = sid;
      renderEstimator();
      var estSection = document.getElementById('weekend-estimator');
      if (estSection && estSection.scrollIntoView) {
        estSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  }

  renderEstimator();
  renderTable();
})();
