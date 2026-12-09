/* Small page tools. Each reads its rules from the JSON inside its own block; no network call. */
(function () {
  function el(tag, text, attrs) {
    var node = document.createElement(tag);
    if (text) node.textContent = text;
    for (var key in attrs || {}) node.setAttribute(key, attrs[key]);
    return node;
  }
  function sourceLink(url, label) {
    var a = el('a', label || 'Source', { href: url, target: '_blank', rel: 'noopener noreferrer', 'class': 'link' });
    return a;
  }
  function weather(box, data) {
    box.appendChild(el('h3', 'Check your wind and water numbers against the NWS thresholds'));
    box.appendChild(el('p', 'Type the forecast sustained wind and the water temperature. The result shows which National Weather Service range each number is in. It does not tell you that a trip is safe.'));
    var windLabel = el('label', 'Sustained wind (knots)', { 'for': 'mx-wind' });
    var wind = el('input', '', { id: 'mx-wind', type: 'number', min: '0', max: '120', inputmode: 'numeric', placeholder: '18' });
    var waterLabel = el('label', 'Water temperature (°F)', { 'for': 'mx-water' });
    var water = el('input', '', { id: 'mx-water', type: 'number', min: '28', max: '100', inputmode: 'numeric', placeholder: '55' });
    var out = el('output', 'Type one or both numbers.', { 'aria-live': 'polite' });
    [windLabel, wind, waterLabel, water, out].forEach(function (n) { box.appendChild(n); });
    function line(kind, band) {
      var p = el('p');
      p.appendChild(el('strong', kind + ': ' + band.label + '. '));
      p.appendChild(document.createTextNode(band.text + ' '));
      p.appendChild(sourceLink(band.sourceUrl, 'NWS source'));
      return p;
    }
    function update() {
      out.textContent = '';
      var w = parseFloat(wind.value), t = parseFloat(water.value), any = false;
      if (!isNaN(w) && w >= 0) {
        var kt = Math.round(w);
        var band = data.wind.filter(function (b) { return kt >= b.minKt && (b.maxKt === null || kt <= b.maxKt); })[0];
        if (band) { out.appendChild(line('Wind ' + kt + ' kt', band)); any = true; }
      }
      if (!isNaN(t)) {
        var wb = data.water.filter(function (b) { return b.maxF === null || t <= b.maxF; })[0];
        if (wb) { out.appendChild(line('Water ' + t + '°F', wb)); any = true; }
      }
      if (!any) out.textContent = 'Type one or both numbers.';
    }
    wind.addEventListener('input', update); water.addEventListener('input', update);
  }
  function key(box, data) {
    box.appendChild(el('h3', data.title || 'Field ID key'));
    if (data.intro) box.appendChild(el('p', data.intro));
    var selects = [];
    data.traits.forEach(function (trait, i) {
      var id = 'mx-key-' + i;
      box.appendChild(el('label', trait.question, { 'for': id }));
      var select = el('select', '', { id: id });
      select.appendChild(el('option', 'Not sure', { value: '' }));
      trait.options.forEach(function (o, j) { select.appendChild(el('option', o.label, { value: String(j) })); });
      box.appendChild(select); selects.push(select);
    });
    var out = el('output', 'Choose what you see on the fish.', { 'aria-live': 'polite' });
    box.appendChild(out);
    function update() {
      var score = {}, used = 0;
      selects.forEach(function (select, i) {
        if (select.value === '') return;
        used += 1;
        var pts = data.traits[i].options[+select.value].points || {};
        for (var k in pts) score[k] = (score[k] || 0) + pts[k];
      });
      out.textContent = '';
      if (!used) { out.textContent = 'Choose what you see on the fish.'; return; }
      var names = data.names || {};
      var rank = Object.keys(score).sort(function (a, b) { return score[b] - score[a]; });
      var top = rank.filter(function (k) { return score[k] === score[rank[0]] && score[k] > 0; });
      var p = el('p');
      if (!top.length) p.textContent = (data.noMatch || 'These answers do not match one fish. Count the pores under the jaw again.');
      else if (top.length > 1) p.textContent = 'These answers fit more than one fish: ' + top.map(function (k) { return names[k] || k; }).join(' or ') + '. Answer more questions.';
      else p.appendChild(el('strong', 'Your answers fit: ' + (names[top[0]] || top[0]) + '.'));
      out.appendChild(p);
      if (data.note) out.appendChild(el('p', data.note));
      var seen = {}, src = el('p', 'Traits from: ');
      data.traits.forEach(function (t) {
        if (!t.sourceUrl || seen[t.sourceUrl]) return;
        seen[t.sourceUrl] = 1;
        src.appendChild(sourceLink(t.sourceUrl, t.sourceLabel || 'agency page')); src.appendChild(document.createTextNode(' '));
        (t.moreSources || []).forEach(function (x) { if (seen[x.url]) return; seen[x.url] = 1; src.appendChild(sourceLink(x.url, x.label)); src.appendChild(document.createTextNode(' ')); });
      });
      out.appendChild(src);
    }
    selects.forEach(function (s) { s.addEventListener('change', update); });
  }
  function slot(box, data) {
    box.appendChild(el('h3', data.title || 'Slot and season checker'));
    if (data.intro) box.appendChild(el('p', data.intro));
    box.appendChild(el('label', data.regionLabel || 'Where will you fish?', { 'for': 'mx-slot-region' }));
    var region = el('select', '', { id: 'mx-slot-region' });
    region.appendChild(el('option', 'Choose a region', { value: '' }));
    data.regions.forEach(function (r, i) { region.appendChild(el('option', r.name, { value: String(i) })); });
    box.appendChild(region);
    var dated = data.regions.some(function (r) { return r.closed.length && !r.catchAndRelease; });
    var date = el('input', '', { id: 'mx-slot-date', type: 'date' });
    if (dated) { box.appendChild(el('label', 'Date', { 'for': 'mx-slot-date' })); box.appendChild(date); }
    box.appendChild(el('label', 'Total length of the fish (inches)', { 'for': 'mx-slot-len' }));
    var len = el('input', '', { id: 'mx-slot-len', type: 'number', min: '1', max: '60', step: '0.25', inputmode: 'decimal' });
    box.appendChild(len);
    var out = el('output', 'Choose a region.', { 'aria-live': 'polite' });
    box.appendChild(out);
    var months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
    function words(md) { var p = md.split('-'); return months[+p[0] - 1] + ' ' + (+p[1]); }
    function inRange(md, from, to) { return from <= to ? (md >= from && md <= to) : (md >= from || md <= to); }
    function update() {
      out.textContent = '';
      if (region.value === '') { out.textContent = 'Choose a region.'; return; }
      var r = data.regions[+region.value];
      var fish = data.fish || 'snook';
      var closedText = r.closedText || r.closed.map(function (c) { return words(c[0]) + ' to ' + words(c[1]); }).join(' and ');
      if (r.catchAndRelease) {
        out.appendChild(el('p', r.name + ': ' + (r.season || 'Catch and release only') + '. No ' + fish + ' may be kept.' + (r.area ? ' ' + r.area : '')));
        out.appendChild(el('strong', 'Release every ' + fish + ' in this region.'));
      } else {
        out.appendChild(el('p', r.name + ': slot ' + r.minIn + ' to ' + r.maxIn + ' inches total length. ' + (closedText ? 'Closed to harvest ' + closedText + '.' : (r.season || 'Open all year') + '.') + (r.area ? ' ' + r.area : '')));
        if (date.value && r.closed.length) {
          var md = date.value.slice(5);
          var shut = r.closed.some(function (c) { return inRange(md, c[0], c[1]); });
          out.appendChild(el('strong', shut ? 'On ' + words(md) + ' the harvest season is closed in this region. Release every ' + fish + '.' : 'On ' + words(md) + ' the harvest season is open in this region by these dates.'));
        }
        var n = parseFloat(len.value);
        if (!isNaN(n)) {
          var p = el('p');
          p.appendChild(el('strong', n < r.minIn ? n + ' inches is under the slot. Release the fish.' : n > r.maxIn ? n + ' inches is over the slot. Release the fish.' : n + ' inches is inside the slot.'));
          out.appendChild(p);
        }
      }
      var bag = r.bag || data.bagLimit;
      if (bag) out.appendChild(el('p', 'Bag limit: ' + bag + '.' + (r.vesselLimit && r.vesselLimit !== bag ? ' Vessel limit: ' + r.vesselLimit + '.' : '') + (data.gear ? ' Gear: ' + data.gear + '.' : '')));
      if (data.note) out.appendChild(el('p', data.note));
      var src = el('p', 'Rules from: ');
      src.appendChild(sourceLink(r.sourceUrl || data.sourceUrl, r.sourceLabel || data.sourceLabel || 'agency page'));
      out.appendChild(src);
    }
    [region, date, len].forEach(function (n) { n.addEventListener('input', update); n.addEventListener('change', update); });
  }
  function dryice(box, data) {
    box.appendChild(el('h3', data.title));
    if (data.intro) box.appendChild(el('p', data.intro));
    function pick(id, label, list) {
      box.appendChild(el('label', label, { 'for': id }));
      var select = el('select', '', { id: id });
      list.forEach(function (o) { select.appendChild(el('option', o.label, { value: o.id })); });
      box.appendChild(select);
      return select;
    }
    var coolant = pick('mx-ice-coolant', 'What keeps the fish cold?', data.coolants);
    var bag = pick('mx-ice-bag', 'Which bag?', data.bags);
    var weightLabel = el('label', 'Net weight of dry ice', { 'for': 'mx-ice-weight' });
    var weight = el('input', '', { id: 'mx-ice-weight', type: 'number', min: '0', max: '100', step: '0.1', inputmode: 'decimal' });
    var unit = el('select', '', { id: 'mx-ice-unit', 'aria-label': 'Weight unit' });
    unit.appendChild(el('option', 'pounds', { value: 'lb' })); unit.appendChild(el('option', 'kilograms', { value: 'kg' }));
    [weightLabel, weight, unit].forEach(function (n) { box.appendChild(n); });
    var out = el('output', '', { 'aria-live': 'polite' });
    box.appendChild(out);
    function update() {
      var dry = coolant.value === 'dry-ice', carry = bag.value === 'carry-on', m = data.messages, text;
      [weightLabel, weight, unit].forEach(function (n) { n.style.display = dry ? '' : 'none'; });
      if (dry) {
        var w = parseFloat(weight.value);
        if (isNaN(w) || w <= 0) text = m.dryNoWeight;
        else if ((unit.value === 'kg' && w > data.limitKg) || (unit.value === 'lb' && w > data.limitLb)) text = m.dryOver;
        else text = carry ? m.dryOkCarry : m.dryOkChecked;
      } else if (coolant.value === 'gel') text = carry ? m.gelCarry : m.gelChecked;
      else text = m.noneAny;
      out.textContent = '';
      out.appendChild(el('strong', text));
      if (data.note) out.appendChild(el('p', data.note));
      var src = el('p', 'Rules from: ');
      data.sources.forEach(function (x) { src.appendChild(sourceLink(x.url, x.label)); src.appendChild(document.createTextNode(' ')); });
      out.appendChild(src);
    }
    [coolant, bag, weight, unit].forEach(function (n) { n.addEventListener('input', update); n.addEventListener('change', update); });
    update();
  }
  function gear(box, data) {
    box.appendChild(el('h3', data.title));
    if (data.intro) box.appendChild(el('p', data.intro));
    var picks = {};
    data.questions.forEach(function (q) {
      var id = 'mx-gear-' + q.id;
      box.appendChild(el('label', q.label, { 'for': id }));
      var select = el('select', '', { id: id });
      q.options.forEach(function (o) { select.appendChild(el('option', o[1], { value: o[0] })); });
      box.appendChild(select); picks[q.id] = select;
    });
    var out = el('output', '', { 'aria-live': 'polite' });
    box.appendChild(out);
    function update() {
      out.textContent = '';
      var list = el('ul');
      data.items.forEach(function (item) {
        for (var k in item.when) if (picks[k].value !== item.when[k]) return;
        list.appendChild(el('li', item.text));
      });
      out.appendChild(list);
      if (data.note) out.appendChild(el('p', data.note));
      var src = el('p', 'Rules from: ');
      data.sources.forEach(function (x) { src.appendChild(sourceLink(x.url, x.label)); src.appendChild(document.createTextNode(' ')); });
      out.appendChild(src);
    }
    for (var k in picks) picks[k].addEventListener('change', update);
    update();
  }
  function bands(box, data) {
    box.appendChild(el('h3', data.title));
    if (data.intro) box.appendChild(el('p', data.intro));
    var id = 'mx-bands-' + box.dataset.mxTool;
    box.appendChild(el('label', data.label, { 'for': id }));
    var input = el('input', '', { id: id, type: 'number', inputmode: 'decimal', min: String(data.min), max: String(data.max), step: String(data.step) });
    var out = el('output', '', { 'aria-live': 'polite' });
    box.appendChild(input); box.appendChild(out);
    function update() {
      var v = parseFloat(input.value);
      out.textContent = '';
      if (isNaN(v) || v < data.min || v > data.max) { out.textContent = 'Type a length from ' + data.min + ' to ' + data.max + ' inches.'; return; }
      var b = data.bands.filter(function (x) { return x.max === null || v < x.max || (x.maxInclusive && v === x.max); })[0];
      out.appendChild(el('strong', b.result));
      if (b.detail) out.appendChild(el('p', b.detail));
      if (data.note) out.appendChild(el('p', data.note));
      var src = el('p', 'Rule from: ');
      src.appendChild(sourceLink(data.sourceUrl, data.sourceLabel));
      out.appendChild(src);
    }
    input.addEventListener('input', update);
    update();
  }
  function licenseFinder(box, data) {
    box.appendChild(el('h3', data.title || 'US State Fishing License Fee & Age Finder'));
    if (data.intro) box.appendChild(el('p', data.intro));
    box.appendChild(el('label', 'Select a US state', { 'for': 'mx-lic-state' }));
    var stateSel = el('select', '', { id: 'mx-lic-state' });
    stateSel.appendChild(el('option', 'Choose a state (all 50 states)', { value: '' }));
    data.states.forEach(function (s, i) { stateSel.appendChild(el('option', s.name, { value: String(i) })); });
    box.appendChild(stateSel);
    box.appendChild(el('label', 'Residency', { 'for': 'mx-lic-who' }));
    var whoSel = el('select', '', { id: 'mx-lic-who' });
    whoSel.appendChild(el('option', 'Resident', { value: 'resident' }));
    whoSel.appendChild(el('option', 'Non-resident (visitor)', { value: 'non-resident' }));
    box.appendChild(whoSel);
    var out = el('output', 'Choose a state to see verified 2026 fees, age rules, short-term options, and the official agency portal.', { 'aria-live': 'polite' });
    box.appendChild(out);
    function update() {
      out.textContent = '';
      if (stateSel.value === '') {
        out.textContent = 'Choose a state to see verified 2026 fees, age rules, short-term options, and the official agency portal.';
        return;
      }
      var s = data.states[+stateSel.value];
      var who = whoSel.value;
      var list = (s.options || []).filter(function (o) { return o.who === who || o.who === 'any'; });
      out.appendChild(el('p')).appendChild(el('strong', s.name + ' (' + (who === 'resident' ? 'Resident' : 'Non-resident') + ')'));
      if (s.summary) out.appendChild(el('p', s.summary));
      if (list.length) {
        var ul = el('ul');
        list.slice(0, 6).forEach(function (o) {
          ul.appendChild(el('li', o.name + (o.duration ? ' (' + o.duration + ')' : '') + (o.priceText ? ': ' + o.priceText : '')));
        });
        out.appendChild(ul);
      }
      if (s.mandatoryNote) out.appendChild(el('p', 'Required add-ons: ' + s.mandatoryNote));
      if (s.whoNeedsOne && s.whoNeedsOne.length) out.appendChild(el('p', 'Who needs one: ' + [].concat(s.whoNeedsOne).join(' ')));
      if (s.freeDays) out.appendChild(el('p', 'Free fishing days: ' + s.freeDays));
      var actions = el('p');
      var guide = el('a', 'Full ' + s.name + ' licence table & rules', { href: s.path, 'class': 'link' });
      actions.appendChild(guide);
      if (s.buyUrl) {
        actions.appendChild(document.createTextNode(' · '));
        actions.appendChild(sourceLink(s.buyUrl, 'Official portal ↗'));
      }
      if (s.authorityUrl) {
        actions.appendChild(document.createTextNode(' · '));
        actions.appendChild(sourceLink(s.authorityUrl, s.authorityName || 'State agency'));
      }
      out.appendChild(actions);
      if (s.checked) out.appendChild(el('p', 'Verified against official agency page: ' + s.checked + '.'));
    }
    stateSel.addEventListener('change', update);
    whoSel.addEventListener('change', update);
  }
  function setup() {
    document.querySelectorAll('[data-mx-tool]').forEach(function (box) {
      var raw = box.querySelector('script[type="application/json"]');
      if (!raw || box.dataset.ready) return;
      box.dataset.ready = '1';
      var data = JSON.parse(raw.textContent);
      if (box.dataset.mxTool === 'weather-checker') weather(box, data); else if (data.type === 'license-finder') licenseFinder(box, data); else if (data.type === 'slot') slot(box, data); else if (data.type === 'dryice') dryice(box, data); else if (data.type === 'gear') gear(box, data); else if (data.type === 'bands') bands(box, data); else key(box, data);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', setup); else setup();
})();
