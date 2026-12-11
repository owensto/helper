(function () {
  'use strict';
  function compare(values, rows) {
    const keys = ['chest', 'waist', 'hips', 'inseam', 'foot'];
    if (!keys.every(k => String(values[k]).trim() !== '' && Number.isFinite(Number(values[k])) && Number(values[k]) > 0)) return null;
    if (!['in', 'cm'].includes(values.unit) || !['Simms', 'Orvis'].includes(values.maker)) return null;
    const divisor = values.unit === 'cm' ? 2.54 : 1;
    const measurements = {girth: Math.max(+values.chest, +values.waist, +values.hips) / divisor, inseam: +values.inseam / divisor, foot: +values.foot};
    const checks = rows.filter(row => row.maker === values.maker).map(row => ({name: row.name, misses: ['girth', 'inseam', 'foot'].filter(k => measurements[k] < row[k][0] - 1e-9 || measurements[k] > row[k][1] + 1e-9)}));
    return {measurements, checks};
  }
  if (typeof module !== 'undefined') module.exports = {compare};
  if (typeof document === 'undefined') return;
  const form = document.getElementById('wader-fit-form');
  if (!form) return;
  const result = document.getElementById('wf-result');
  const rows = JSON.parse(document.getElementById('wf-rows').textContent);
  const initial = 'Enter all five measurements to compare the selected rows.';
  const resetResult = () => { result.textContent = initial; };
  form.addEventListener('input', resetResult);
  form.addEventListener('change', event => {
    resetResult();
    if (event.target.name === 'maker') {
      form.elements.inseam.value = '';
      document.getElementById('wf-method').textContent = (form.elements.maker.value === 'Simms' ? 'Simms inseam: measure from crotch to floor.' : 'Orvis inseam: use pant inseam, not crotch to floor.') + ' Foot size always uses US men’s shoe sizing.';
    }
    if (event.target.name === 'unit') {
      for (const key of ['chest', 'waist', 'hips', 'inseam']) form.elements[key].value = '';
      result.textContent = 'Unit changed. Enter body measurements in the new unit; shoe size stays the same.';
    }
  });
  form.addEventListener('reset', () => {
    resetResult();
    document.getElementById('wf-method').textContent = 'Simms inseam: measure from crotch to floor. Foot size always uses US men’s shoe sizing.';
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const answer = compare(Object.fromEntries(new FormData(form)), rows);
    if (!answer) { result.textContent = 'Enter a positive number in every measurement field.'; return; }
    result.replaceChildren();
    const heading = document.createElement('p');
    heading.textContent = 'Largest girth: ' + answer.measurements.girth.toFixed(2) + ' in. These are chart comparisons, not a fit guarantee.';
    result.append(heading);
    const list = document.createElement('ul');
    const labels = {girth: 'largest girth', inseam: 'inseam', foot: 'shoe size'};
    for (const check of answer.checks) {
      const item = document.createElement('li');
      item.textContent = check.name + ': ' + (check.misses.length ? 'outside this row for ' + check.misses.map(k => labels[k]).join(', ') + '.' : 'all three measurements fall within this selected row. Try the exact model with your layers.');
      list.append(item);
    }
    result.append(list);
    if (answer.checks.every(check => check.misses.length)) {
      const note = document.createElement('p');
      note.textContent = 'No match among these selected rows. Check the maker’s full chart for other lengths, cuts and foot options. Do not round down to force a match.';
      result.append(note);
    }
  });
})();
