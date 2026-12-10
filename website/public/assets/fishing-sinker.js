(function(){
  const root = document.querySelector('[data-sinker-tool]');
  if (!root) return;

  const OZ_TO_G = 28.349523125;
  const OZ_TO_GR = 437.5;

  const LEAD_RULES = {
    nh: {
      title: 'New Hampshire (RSA 211:13-b)',
      limitOz: 1.0,
      rule: 'Use of any lead sinker or lead jig weighing 1 oz (28.35 g) or less is prohibited in all fresh waters, whether bare, painted, coated, or skirted (violation fine up to $250).'
    },
    me: {
      title: 'Maine (12 M.R.S. § 12664, effective Sep 1, 2026)',
      limitOz: 1.0,
      rule: 'Use of any lead sinker or lead jig (bare or painted) weighing 1 oz (28.35 g) or less OR measuring 2.5 inches or less in length is prohibited on inland waters ($100–$500 civil fine).'
    },
    vt: {
      title: 'Vermont (10 V.S.A. § 4606(g))',
      limitOz: 0.5,
      rule: 'Use of any lead sinker weighing 1/2 oz (14.17 g) or less is prohibited in any State waters (jig heads, weighted flies, and downrigger cannonballs are excluded from the sinker definition).'
    },
    ny: {
      title: 'New York (NYSDEC)',
      limitOz: 0.5,
      rule: 'Retail sale of small lead sinkers under 1/2 oz (14.17 g) is prohibited statewide; NYSDEC notes that lead sinkers can be dangerous to waterfowl and that many sinkers not made of lead are now available.'
    },
    yell: {
      title: 'Yellowstone National Park (NPS)',
      limitOz: 64.0,
      rule: 'Leaded split-shot sinkers, weighted jigs (lead molded to a hook), and soft lead nymph ribbon are prohibited regardless of weight; non-toxic bismuth-tin, molybdenum, or tungsten weights are permitted (heavy >4 lb downrigger weights and lead-core line remain allowed).'
    },
    other: {
      title: 'Other US states & general waters',
      limitOz: 0,
      rule: 'Confirm state and refuge-specific tackle rules before fishing; Texas Parks and Wildlife says to use lead-free sinkers when possible; tungsten, tin, steel, and bismuth are common lead-free choices.'
    }
  };

  const presetSel = root.querySelector('[data-sk-preset]');
  const ozInput = root.querySelector('[data-sk-oz]');
  const gInput = root.querySelector('[data-sk-g]');
  const stateSel = root.querySelector('[data-sk-state]');
  const out = root.querySelector('[data-sk-output]');
  const printBtn = root.querySelector('[data-sk-print]');

  function fmt(n, digits) {
    return Number(n).toFixed(digits).replace(/\.?0+$/, '');
  }

  function renderFromOz(ozVal) {
    const oz = Math.max(0.001, parseFloat(ozVal) || 0.25);
    const grams = oz * OZ_TO_G;
    const grains = oz * OZ_TO_GR;
    const rule = LEAD_RULES[stateSel.value] || LEAD_RULES.other;
    let status = 'Check local non-lead rules before tying on.';
    if (stateSel.value === 'yell') {
      status = 'Lead split shot and lead jigs are prohibited in Yellowstone National Park — use tungsten, bismuth-tin, or molybdenum.';
    } else if (rule.limitOz > 0 && oz <= rule.limitOz + 1e-9) {
      status = 'Lead restricted at this weight (' + fmt(oz, 4) + ' oz ≤ ' + rule.limitOz + ' oz threshold) — choose non-lead tungsten, tin, bismuth, or steel.';
    } else if (rule.limitOz > 0) {
      status = 'Above the ' + rule.limitOz + ' oz weight threshold (still check length limits in Maine: ≤ 2.5 in banned regardless of weight).';
    }
    out.innerHTML =
      '<div class="fw-res-main"><strong>' + fmt(oz, 4) + ' oz</strong> = <strong>' + fmt(grams, 2) + ' g</strong> <span>(' + fmt(grains, 1) + ' grains)</span></div>' +
      '<p><strong>' + rule.title + ':</strong> ' + status + '</p>' +
      '<p class="small">' + rule.rule + '</p>';
  }

  presetSel.addEventListener('change', () => {
    if (!presetSel.value) return;
    const oz = parseFloat(presetSel.value);
    ozInput.value = fmt(oz, 5);
    gInput.value = fmt(oz * OZ_TO_G, 2);
    renderFromOz(oz);
  });

  ozInput.addEventListener('input', () => {
    presetSel.value = '';
    const oz = parseFloat(ozInput.value);
    if (oz > 0) {
      gInput.value = fmt(oz * OZ_TO_G, 2);
      renderFromOz(oz);
    }
  });

  gInput.addEventListener('input', () => {
    presetSel.value = '';
    const g = parseFloat(gInput.value);
    if (g > 0) {
      const oz = g / OZ_TO_G;
      ozInput.value = fmt(oz, 4);
      renderFromOz(oz);
    }
  });

  stateSel.addEventListener('change', () => renderFromOz(ozInput.value));
  if (printBtn) printBtn.addEventListener('click', () => window.print());
  renderFromOz(ozInput.value);
})();
