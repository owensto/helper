const {test} = require('node:test');
const assert = require('node:assert/strict');
const {clearance, link, gear} = require('../src/assets/tackle-prep.js');
const {localDate, moon} = require('../src/assets/trip-compare.js');
const rows = require('../src/moon-phases.json').phases.map(p => [p.phase, p.utc]);
test('rim gap uses radius, warns below 2 mm, and allows a reel-specific target', () => {
  assert.deepEqual(clearance(50, 48, 2), {gap:1, remove:1, overfilled:true});
  assert.deepEqual(clearance(50, 46, 2), {gap:2, remove:0, overfilled:false});
  assert.equal(clearance(50, 48, 1).overfilled, false);
  assert.deepEqual(clearance(50, 52, 2), {gap:-1, remove:3, overfilled:true});
  for (const args of [['',48,2],[50,'',2],[0,40,2],[50,40,-1],[50,40,25],[NaN,40,2],[50,Infinity,2]]) assert.equal(clearance(...args), null);
});
test('date-only values retain local year and reject impossible dates', () => {
  assert.equal(localDate('2027-01-01').getFullYear(), 2027);
  assert.equal(localDate('2027-01-01').getDate(), 1);
  assert.equal(localDate('2027-02-29'), null);
  assert.equal(localDate('2028-02-29').getDate(), 29);
  assert.equal(localDate('2027-13-01'), null);
  assert.equal(localDate(''), null);
});
test('moon facts cover rollover and missing data without invented values', () => {
  for (const date of ['2026-12-31','2027-01-01']) {
    const result = moon(date, rows);
    assert.match(result, /approximately \d+% illuminated/);
    const n = Number(result.match(/(\d+)%/)[1]); assert.ok(n >= 0 && n <= 100);
  }
  assert.match(moon('2027-12-31', rows), /unavailable/);
  assert.match(moon('2035-01-01', rows), /unavailable/);
  assert.match(moon('2027-02-29', rows), /unavailable/);
  assert.match(moon('2027-01-01', []), /unavailable/);
});
test('all tackle links carry the fixed tag, rel and beacon placement', () => {
  for (const id of Object.keys(gear)) {
    const html = link(id, 'test');
    const url = new URL(html.match(/href="([^"]+)/)[1]);
    assert.equal(url.searchParams.get('tag'), 'mediaatlas08-20');
    assert.match(html, /rel="sponsored nofollow noopener noreferrer"/);
    assert.match(html, /data-track-src="amz:test-/);
    assert.doesNotMatch(html, /\$|stars|Associate/);
  }
});
