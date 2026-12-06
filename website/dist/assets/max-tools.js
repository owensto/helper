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
    box.appendChild(el('label', 'Date', { 'for': 'mx-slot-date' }));
    var date = el('input', '', { id: 'mx-slot-date', type: 'date' });
    box.appendChild(date);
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
      var closedText = r.closedText || r.closed.map(function (c) { return words(c[0]) + ' to ' + words(c[1]); }).join(' and ');
      out.appendChild(el('p', r.name + ': slot ' + r.minIn + ' to ' + r.maxIn + ' inches total length. Closed to harvest ' + closedText + '.' + (r.area ? ' ' + r.area : '')));
      if (date.value) {
        var md = date.value.slice(5);
        var shut = r.closed.some(function (c) { return inRange(md, c[0], c[1]); });
        out.appendChild(el('strong', shut ? 'On ' + words(md) + ' the harvest season is closed in this region. Release every snook.' : 'On ' + words(md) + ' the harvest season is open in this region by these dates.'));
      }
      var n = parseFloat(len.value);
      if (!isNaN(n)) {
        var p = el('p');
        p.appendChild(el('strong', n < r.minIn ? n + ' inches is under the slot. Release the fish.' : n > r.maxIn ? n + ' inches is over the slot. Release the fish.' : n + ' inches is inside the slot.'));
        out.appendChild(p);
      }
      if (data.bagLimit) out.appendChild(el('p', 'Bag limit: ' + data.bagLimit + '.' + (data.gear ? ' Gear: ' + data.gear + '.' : '')));
      if (data.note) out.appendChild(el('p', data.note));
      var src = el('p', 'Rules from: ');
      src.appendChild(sourceLink(r.sourceUrl || data.sourceUrl, r.sourceLabel || data.sourceLabel || 'agency page'));
      out.appendChild(src);
    }
    [region, date, len].forEach(function (n) { n.addEventListener('input', update); n.addEventListener('change', update); });
  }
  function setup() {
    document.querySelectorAll('[data-mx-tool]').forEach(function (box) {
      var raw = box.querySelector('script[type="application/json"]');
      if (!raw || box.dataset.ready) return;
      box.dataset.ready = '1';
      var data = JSON.parse(raw.textContent);
      if (box.dataset.mxTool === 'weather-checker') weather(box, data); else if (data.type === 'slot') slot(box, data); else key(box, data);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', setup); else setup();
})();
