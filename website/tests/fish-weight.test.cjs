const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

function calculator() {
  const fields = {};
  for (const name of ['species', 'unit', 'length', 'girth', 'girth-wrap', 'output', 'print', 'copy', 'download', 'sheet', 'status']) {
    fields[name] = {value: '', style: {}, handlers: {}, addEventListener(type, fn) { this.handlers[type] = fn; }, focus() {}, select() {}};
  }
  Object.assign(fields.species, {value: 'general'});
  fields.unit.value = 'in'; fields.length.value = '26'; fields.girth.value = '20.25';
  const root = {querySelector(selector) { return fields[selector.match(/data-fw-(.+)\]/)[1]]; }, querySelectorAll() { return []; }};
  const state = {fields};
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../public/assets/fish-weight.js'), 'utf8'), {
    document: {querySelector: () => root, body: {appendChild() {}}, createElement: () => ({click() {}, remove() {}})},
    navigator: {clipboard: {writeText: async text => { state.copied = text; }}},
    window: {print() {}}, Blob,
    URL: {createObjectURL: blob => { state.blob = blob; return 'blob:test'; }, revokeObjectURL() {}},
    setTimeout: fn => fn()
  });
  state.input = (name, value) => { fields[name].value = value; fields[name].handlers.input(); };
  state.change = (name, value) => { fields[name].value = value; fields[name].handlers.change(); };
  return state;
}

test('agency examples and repeated unit changes retain the original measurements', () => {
  const c = calculator();
  assert.match(c.fields.output.innerHTML, /13\.33 lb/);
  for (let i = 0; i < 20; i++) { c.change('unit', 'cm'); c.change('unit', 'in'); }
  assert.equal(c.fields.length.value, '26');
  assert.equal(c.fields.girth.value, '20.25');
  assert.match(c.fields.output.innerHTML, /13\.33 lb/);
  c.change('unit', 'cm'); c.input('length', '91.44'); c.input('girth', '48.26');
  assert.match(c.fields.output.innerHTML, /16\.25 lb/);
  c.change('unit', 'in');
  assert.equal(c.fields.length.value, '36'); assert.equal(c.fields.girth.value, '19');
});

test('length-only result exports omit the unused girth and retain source and units', async () => {
  const c = calculator(); c.change('species', 'walleye'); c.input('length', '16'); c.input('girth', '');
  assert.match(c.fields.output.innerHTML, /1\.52 lb/);
  await c.fields.copy.handlers.click();
  assert.match(c.copied, /Girth: not required/);
  assert.match(c.copied, /dnr.wisconsin.gov/);
  c.fields.download.handlers.click();
  const data = JSON.parse(await c.blob.text());
  assert.equal(data.girth, null); assert.equal(data.unit, 'in');
  assert.equal(data.pounds, 4096 / 2700); assert.equal(data.estimateOnly, true);
});

test('invalid measurements clear the old result and disable exports', () => {
  const c = calculator();
  for (const value of ['', '-1', 'Infinity', '1e308']) {
    c.input('length', value);
    assert.equal(c.fields.copy.disabled, true);
    assert.equal(c.fields.download.disabled, true);
    assert.doesNotMatch(c.fields.output.innerHTML, /Estimated weight:/);
  }
});
