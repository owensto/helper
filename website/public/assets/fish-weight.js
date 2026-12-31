/* Offline Fish Weight Calculator using verified WI DNR, SC DNR, and TPWD formulas. */
(function () {
  var root = document.querySelector('[data-fw-calc]');
  if (!root) return;

  var FORMULAS = {
    general: {
      name: 'General freshwater & saltwater (Red drum, bass, striped bass, trout, offshore)',
      mode: 'lg',
      expr: '(Girth × Girth × Length) ÷ 800',
      source: 'South Carolina DNR & Texas Parks & Wildlife',
      url: 'https://www.dnr.sc.gov/marine/tagfish/weight.html',
      calc: function (l, g) { return (g * g * l) / 800; },
      note: 'Measure length in inches (lower jaw to tail fork per SCDNR; TPWD says only length) and girth around the thickest part.'
    },
    trout: {
      name: 'Trout (rainbow, brown, brook, lake)',
      mode: 'lg',
      expr: '(Length × Girth × Girth) ÷ 800',
      source: 'Wisconsin DNR',
      url: 'https://dnr.wisconsin.gov/topic/Fishing/questions/estfishweight',
      calc: function (l, g) { return (l * g * g) / 800; },
      note: 'Wisconsin DNR trout formula using length and maximum girth in inches.'
    },
    bass: {
      name: 'Largemouth & smallmouth bass (WI DNR)',
      mode: 'lg',
      expr: '(Length × Length × Girth) ÷ 1,200',
      source: 'Wisconsin DNR',
      url: 'https://dnr.wisconsin.gov/topic/Fishing/questions/estfishweight',
      calc: function (l, g) { return (l * l * g) / 1200; },
      note: 'Wisconsin DNR bass formula (alternative to the TPWD girth-squared ÷ 800 formula).'
    },
    walleye: {
      name: 'Walleye (length only)',
      mode: 'l',
      expr: '(Length × Length × Length) ÷ 2,700',
      source: 'Wisconsin DNR',
      url: 'https://dnr.wisconsin.gov/topic/Fishing/questions/estfishweight',
      calc: function (l) { return (l * l * l) / 2700; },
      note: 'No girth measurement needed. Wisconsin DNR example: a 16-inch walleye weighs about 1.5 lbs.'
    },
    pike: {
      name: 'Northern pike (length only)',
      mode: 'l',
      expr: '(Length × Length × Length) ÷ 3,500',
      source: 'Wisconsin DNR',
      url: 'https://dnr.wisconsin.gov/topic/Fishing/questions/estfishweight',
      calc: function (l) { return (l * l * l) / 3500; },
      note: 'No girth measurement needed. Built for slender pike proportions.'
    },
    sunfish: {
      name: 'Sunfish & bluegill (length only)',
      mode: 'l',
      expr: '(Length × Length × Length) ÷ 1,200',
      source: 'Wisconsin DNR',
      url: 'https://dnr.wisconsin.gov/topic/Fishing/questions/estfishweight',
      calc: function (l) { return (l * l * l) / 1200; },
      note: 'No girth measurement needed. Built for deep-bodied panfish.'
    }
  };

  var sel = root.querySelector('[data-fw-species]');
  var unitSel = root.querySelector('[data-fw-unit]');
  var lenIn = root.querySelector('[data-fw-length]');
  var girthIn = root.querySelector('[data-fw-girth]');
  var girthWrap = root.querySelector('[data-fw-girth-wrap]');
  var lenUnitLabels = root.querySelectorAll('[data-fw-len-unit]');
  var outBox = root.querySelector('[data-fw-output]');
  var printBtn = root.querySelector('[data-fw-print]');
  var copyBtn = root.querySelector('[data-fw-copy]');
  var downloadBtn = root.querySelector('[data-fw-download]');
  var sheet = root.querySelector('[data-fw-sheet]');
  var status = root.querySelector('[data-fw-status]');
  var result = null;
  var storedInches = null;

  function actionSheet() {
    return ['Castward fish weight action sheet', result.species,
      'Length: ' + result.length + ' ' + result.unit,
      result.girth === null ? 'Girth: not required' : 'Girth: ' + result.girth + ' ' + result.unit,
      'Estimated weight: ' + result.pounds.toFixed(2) + ' lb / ' + result.kilograms.toFixed(2) + ' kg',
      'Formula (inches to pounds): ' + result.formula,
      result.measurementNote, 'Source: ' + result.source,
      'Estimate only. Check local size limits separately. A record requires an approved weighing process.',
      'https://castward.app/tools/fish-weight-calculator/'].join('\n');
  }

  function fmtLbOz(lbs) {
    var whole = Math.floor(lbs);
    var oz = Math.round((lbs - whole) * 16);
    if (oz === 16) { whole += 1; oz = 0; }
    return whole + ' lb ' + oz + ' oz';
  }

  function update() {
    result = null;
    if (copyBtn) copyBtn.disabled = true;
    if (downloadBtn) downloadBtn.disabled = true;
    if (sheet) { sheet.hidden = true; sheet.value = ''; }
    if (status) status.textContent = '';
    var key = sel.value;
    var f = FORMULAS[key] || FORMULAS.general;
    var isMetric = unitSel.value === 'cm';
    var uLbl = isMetric ? 'cm' : 'in';
    for (var i = 0; i < lenUnitLabels.length; i++) {
      lenUnitLabels[i].textContent = uLbl;
    }

    var needsGirth = f.mode === 'lg';
    girthWrap.style.display = needsGirth ? '' : 'none';
    girthIn.required = needsGirth;

    var rawL = parseFloat(lenIn.value);
    var rawG = parseFloat(girthIn.value);
    if (!Number.isFinite(rawL) || !(rawL > 0) || (needsGirth && (!Number.isFinite(rawG) || !(rawG > 0)))) {
      outBox.innerHTML = '<p class="small">Enter positive measurements to calculate an estimated weight.</p>';
      return;
    }

    var lIn = isMetric ? rawL / 2.54 : rawL;
    var gIn = isMetric ? rawG / 2.54 : rawG;
    var lbs = needsGirth ? f.calc(lIn, gIn) : f.calc(lIn);
    var kg = lbs * 0.45359237;
    if (!Number.isFinite(lbs) || !Number.isFinite(kg)) {
      outBox.innerHTML = '<p class="small">These measurements are too large. Check the units and enter the measurements again.</p>';
      return;
    }
    result = {species: f.name, length: rawL, girth: needsGirth ? rawG : null,
      unit: uLbl, pounds: lbs, kilograms: kg, formula: f.expr,
      source: f.url, measurementNote: f.note, estimateOnly: true};
    if (copyBtn) copyBtn.disabled = false;
    if (downloadBtn) downloadBtn.disabled = false;

    var mathLine;
    if (key === 'general' || key === 'trout') {
      mathLine = '(' + gIn.toFixed(2) + ' × ' + gIn.toFixed(2) + ' × ' + lIn.toFixed(2) + ') ÷ 800 = ' + lbs.toFixed(2) + ' lb';
    } else if (key === 'bass') {
      mathLine = '(' + lIn.toFixed(2) + ' × ' + lIn.toFixed(2) + ' × ' + gIn.toFixed(2) + ') ÷ 1,200 = ' + lbs.toFixed(2) + ' lb';
    } else if (key === 'walleye') {
      mathLine = '(' + lIn.toFixed(2) + '³) ÷ 2,700 = ' + lbs.toFixed(2) + ' lb';
    } else if (key === 'pike') {
      mathLine = '(' + lIn.toFixed(2) + '³) ÷ 3,500 = ' + lbs.toFixed(2) + ' lb';
    } else {
      mathLine = '(' + lIn.toFixed(2) + '³) ÷ 1,200 = ' + lbs.toFixed(2) + ' lb';
    }

    var ctaHtml =
      '<div class="cw-calc-cta-inline">' +
      '<div class="cw-calc-cta-inline-copy">' +
      '<small>CATCH-AND-RELEASE MEASURING KIT</small>' +
      '<strong>Verify exact weight &amp; legal slot length on the water</strong>' +
      '<span>Pair a 36" aluminum bump board and waterproof girth tape with a 50 lb digital fish scale.</span>' +
      '</div>' +
      '<div class="cw-calc-cta-actions">' +
      '<a class="cw-calc-cta-btn" href="https://www.amazon.com/s?k=Rapala+Touch+Screen+digital+fishing+scale+50+lb&tag=mediaatlas08-20&ascsubtag=castward_weight_scale" target="_blank" rel="sponsored nofollow noopener noreferrer" data-outbound="shopping">Shop Digital Scale ↗</a>' +
      '<a class="cw-calc-cta-btn secondary" href="https://www.amazon.com/s?k=aluminum+fishing+bump+board+ruler+36+inch&tag=mediaatlas08-20&ascsubtag=castward_weight_board" target="_blank" rel="sponsored nofollow noopener noreferrer" data-outbound="shopping">Shop Bump Board ↗</a>' +
      '</div></div>';

    outBox.innerHTML =
      '<div class="fw-res-main"><strong>Estimated weight: ' + lbs.toFixed(2) + ' lb</strong> <span>(' + fmtLbOz(lbs) + ' · ' + kg.toFixed(2) + ' kg)</span></div>' +
      '<p class="small"><strong>Formula:</strong> ' + f.expr + ' — ' + mathLine + '</p>' +
      '<p class="small">' + f.note + ' Source: <a href="' + f.url + '" target="_blank" rel="noopener noreferrer">' + f.source + ' ↗</a></p>' +
      ctaHtml;
  }

  sel.addEventListener('change', update);
  unitSel.addEventListener('change', function () {
    var isMetric = unitSel.value === 'cm';
    if (!storedInches) {
      var previousFactor = isMetric ? 1 : 2.54;
      storedInches = [parseFloat(lenIn.value) / previousFactor, parseFloat(girthIn.value) / previousFactor];
    }
    [lenIn, girthIn].forEach(function (input, i) {
      var value = storedInches[i];
      if (Number.isFinite(value) && value > 0) input.value = String(Number((value * (isMetric ? 2.54 : 1)).toFixed(8)));
    });
    lenIn.max = isMetric ? '508' : '200';
    girthIn.max = isMetric ? '381' : '150';
    update();
  });
  function measurementsChanged() { storedInches = null; update(); }
  lenIn.addEventListener('input', measurementsChanged);
  girthIn.addEventListener('input', measurementsChanged);
  if (copyBtn) copyBtn.addEventListener('click', async function () {
    if (!result) return;
    var text = actionSheet();
    try {
      await navigator.clipboard.writeText(text);
      status.textContent = 'Action sheet copied.';
    } catch (_) {
      sheet.value = text;
      sheet.hidden = false;
      sheet.focus();
      sheet.select();
      status.textContent = 'Select and copy the action sheet below.';
    }
  });
  if (downloadBtn) downloadBtn.addEventListener('click', function () {
    if (!result) return;
    var blob = new Blob([JSON.stringify(result, null, 2) + '\n'], {type: 'application/json'});
    var url = URL.createObjectURL(blob);
    var link = document.createElement('a');
    link.href = url;
    link.download = 'castward-fish-weight.json';
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
    status.textContent = 'Result JSON download started.';
  });
  if (printBtn) {
    printBtn.addEventListener('click', function () { window.print(); });
  }
  update();
})();
