const {test} = require('node:test');
const assert = require('node:assert/strict');
const {formatUsd, compareTwoStates, filterAndSortStates} = require('../public/assets/non-resident-finder.js');

const sampleStates = [
  {id: 'us-florida', name: 'Florida', expiry: 'rolling', d3: 17, d7: 30, year: 47},
  {id: 'us-montana', name: 'Montana', expiry: 'fixed', d3: 73.5, d7: 73.5, year: 117.5},
  {id: 'us-virginia', name: 'Virginia', expiry: 'rolling', d3: 36, d7: 72, year: 72},
  {id: 'us-new-jersey', name: 'New Jersey', expiry: 'calendar', d3: 19.5, d7: 19.5, year: 34},
  {id: 'us-example-none', name: 'Example', expiry: 'fixed', d3: null, d7: null, year: null},
];

test('formats USD cleanly with exact cents when non-integer', () => {
  assert.equal(formatUsd(17), '$17');
  assert.equal(formatUsd(73.5), '$73.50');
  assert.equal(formatUsd(27.97), '$27.97');
  assert.equal(formatUsd(null), 'See state site');
});

test('compares two states for a selected trip period with exact dollar difference', () => {
  const fl = {id: 'us-florida', name: 'Florida', d3: {price: 17, label: '3-day'}, d7: {price: 30, label: '7-day'}, year: {price: 47, label: 'Annual'}};
  const mt = {id: 'us-montana', name: 'Montana', d3: {price: 73.5, label: '5-day'}, d7: {price: 73.5, label: '5-day'}, year: {price: 117.5, label: 'Season'}};
  const cmp = compareTwoStates(fl, mt, 'd3');
  assert.equal(cmp.valid, true);
  assert.equal(cmp.single, false);
  assert.equal(cmp.cheaper, 'Florida');
  assert.equal(cmp.diff, 56.5);
});

test('handles single state selection and ties accurately', () => {
  const a = {id: 'us-a', name: 'State A', d3: {price: 20, label: '3-day'}};
  const b = {id: 'us-b', name: 'State B', d3: {price: 20, label: '3-day'}};
  assert.equal(compareTwoStates(a, null, 'd3').single, true);
  assert.equal(compareTwoStates(a, a, 'd3').single, true);
  const tie = compareTwoStates(a, b, 'd3');
  assert.equal(tie.cheaper, 'tie');
  assert.equal(tie.diff, 0);
});

test('filters by budget cap and annual expiry type', () => {
  assert.deepEqual(
    filterAndSortStates(sampleStates, {budget: 'd3-25'}).map(s => s.id),
    ['us-florida', 'us-new-jersey']
  );
  assert.deepEqual(
    filterAndSortStates(sampleStates, {budget: 'year-60', expiry: 'calendar'}).map(s => s.id),
    ['us-new-jersey']
  );
  assert.deepEqual(
    filterAndSortStates(sampleStates, {query: '  mont  '}).map(s => s.id),
    ['us-montana']
  );
});

test('sorts cheapest 3-day, 7-day, and full year while keeping unpriced states last', () => {
  assert.deepEqual(
    filterAndSortStates(sampleStates, {sortBy: 'd3-asc'}).map(s => s.id),
    ['us-florida', 'us-new-jersey', 'us-virginia', 'us-montana', 'us-example-none']
  );
  assert.deepEqual(
    filterAndSortStates(sampleStates, {sortBy: 'year-desc'}).map(s => s.id),
    ['us-montana', 'us-virginia', 'us-florida', 'us-new-jersey', 'us-example-none']
  );
});
