(function () {
  function formatRange(minIn, maxIn, multiplier) {
    var lo = minIn * multiplier;
    if (maxIn === null || typeof maxIn === 'undefined') {
      return lo + '+ inches';
    }
    var hi = maxIn * multiplier;
    return lo === hi ? lo + ' inches' : lo + '\u2013' + hi + ' inches';
  }

  function buildPlan(data, selection) {
    var formats = (data && data.formats) || [];
    var loads = (data && data.loads) || [];
    var fmt = formats[0] || null;
    for (var i = 0; i < formats.length; i++) {
      if (formats[i].id === selection.format) {
        fmt = formats[i];
        break;
      }
    }
    var load = loads[0] || null;
    for (var j = 0; j < loads.length; j++) {
      if (loads[j].id === selection.load) {
        load = loads[j];
        break;
      }
    }
    var isWhite = selection.ice === 'white';
    var mult = isWhite ? 2 : 1;
    var thickness = load ? formatRange(load.clearMin, load.clearMax, mult) : '4 inches';
    var iceNote = isWhite
      ? thickness + ' (doubled for white / refrozen snow ice per MN DNR; white ice is about half as strong as clear ice).'
      : thickness + ' of new, clear solid ice (MN DNR travel guideline; double if snow-melt white ice is present).';
    var parkingNote = 'Park vehicles at least 50 feet apart and move every 2 hours. For stationary loads over 2 hours but under 7 days, use the DNR effective-thickness table and actual loaded weight. ' + (isWhite
      ? 'Do not use the clear-ice stationary figures as measured white-ice thickness.'
      : (load ? load.stationary : 'Check the DNR stationary-load table.') + '.');
    var coNote = 'MN DNR advises keeping shelter vents clear, testing a carbon monoxide detector regularly, and using only heaters designated for indoor use.';
    var regsNote = 'Lake of the Woods MN border waters: walleye/sauger open through April 14 (6 combined, max 4 walleye; walleye 19.5\u201328 in must be released, only 1 walleye over 28 in). Border-water shelters must be removed by March 31 at 11:59 p.m.';
    return {
      format: fmt,
      load: load,
      isWhite: isWhite,
      thicknessText: thickness,
      iceNote: iceNote,
      parkingNote: parkingNote,
      coNote: coNote,
      regsNote: regsNote
    };
  }

  function renderPlan(container, plan) {
    if (!plan.format || !plan.load) return;
    container.textContent = '';
    var title = document.createElement('h3');
    title.textContent = plan.format.label + ' \u2014 ' + plan.load.label;
    container.appendChild(title);

    var dl = document.createElement('dl');
    dl.className = 'sh-dl';
    var rows = [
      ['Best fit', plan.format.fit],
      ['Shelter & stay', plan.format.shelter],
      ['Mobility', plan.format.mobility],
      ['MN DNR ice minimum', plan.iceNote],
      ['Parking & stationary load', plan.parkingNote],
      ['Heater & CO safety', plan.coNote],
      ['Lake of the Woods rules', plan.regsNote],
      ['Confirm before booking', plan.format.askOperator]
    ];
    for (var i = 0; i < rows.length; i++) {
      var dt = document.createElement('dt');
      dt.textContent = rows[i][0];
      var dd = document.createElement('dd');
      dd.textContent = rows[i][1];
      dl.appendChild(dt);
      dl.appendChild(dd);
    }
    container.appendChild(dl);

    var srcP = document.createElement('p');
    srcP.className = 'small';
    srcP.textContent = 'Primary sources: ';
    var a1 = document.createElement('a');
    a1.href = 'https://www.dnr.state.mn.us/safety/ice/thickness.html';
    a1.target = '_blank';
    a1.rel = 'noopener noreferrer';
    a1.textContent = 'Minnesota DNR Ice Thickness Guidelines';
    srcP.appendChild(a1);
    srcP.appendChild(document.createTextNode(' \u00b7 '));
    var a2 = document.createElement('a');
    a2.href = plan.format.sourceUrl;
    a2.target = '_blank';
    a2.rel = 'noopener noreferrer';
    a2.textContent = plan.format.sourceLabel;
    srcP.appendChild(a2);
    container.appendChild(srcP);
  }

  function init() {
    var form = document.getElementById('sh-form');
    var dataEl = document.getElementById('sh-data');
    var result = document.getElementById('sh-result');
    if (!form || !dataEl || !result) return;
    var data = JSON.parse(dataEl.textContent || '{}');

    function update() {
      var plan = buildPlan(data, {
        format: form.elements.format.value,
        load: form.elements.load.value,
        ice: form.elements.ice.value
      });
      renderPlan(result, plan);
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      update();
    });
    form.addEventListener('change', update);
    form.addEventListener('reset', function () {
      setTimeout(function () {
        update();
        if (form.elements.format) form.elements.format.focus();
      }, 0);
    });
    update();
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { buildPlan: buildPlan, formatRange: formatRange };
  }
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', init);
    } else {
      init();
    }
  }
})();
