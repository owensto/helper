const {test} = require('node:test');
const assert = require('node:assert/strict');
const {extractMonths, filterRows} = require('../public/assets/free-days.js');

const sampleRows = [
  {name: 'tennessee', months: ['june'], visitor: 'yes', has2027: true},
  {name: 'minnesota', months: ['january', 'may', 'june'], visitor: 'no', has2027: true},
  {name: 'michigan', months: ['february', 'june'], visitor: 'yes', has2027: false},
  {name: 'nebraska', months: [], visitor: 'yes', has2027: false},
  {name: 'washington', months: ['june'], visitor: 'unknown', has2027: true},
];

test('extracts months strictly from published 2027 and 2026 date strings', () => {
  assert.deepEqual(
    extractMonths('Saturday, June 12, 2027', 'June 6, 2026'),
    ['june']
  );
  assert.deepEqual(
    extractMonths('January 16-18, 2027; May 8-9, 2027; June 4-6, 2027', ''),
    ['january', 'may', 'june']
  );
  assert.deepEqual(
    extractMonths('', 'Feb. 14-15, 2026 and Sept. 26, 2026'),
    ['february', 'september']
  );
  assert.deepEqual(extractMonths('', ''), []);
});

test('filters by case-insensitive state search query', () => {
  const hits = filterRows(sampleRows, {query: '  TENN  '});
  assert.deepEqual(hits.map(r => r.name), ['tennessee']);
});

test('filters by published month and explicit no-date bucket', () => {
  assert.deepEqual(
    filterRows(sampleRows, {month: 'january'}).map(r => r.name),
    ['minnesota']
  );
  assert.deepEqual(
    filterRows(sampleRows, {month: 'none'}).map(r => r.name),
    ['nebraska']
  );
});

test('filters by visitor access categories separately', () => {
  assert.deepEqual(
    filterRows(sampleRows, {visitor: 'no'}).map(r => r.name),
    ['minnesota']
  );
  assert.deepEqual(
    filterRows(sampleRows, {visitor: 'unknown'}).map(r => r.name),
    ['washington']
  );
});

test('combines month, visitor, and 2027-published filters accurately', () => {
  const hits = filterRows(sampleRows, {month: 'june', visitor: 'yes', only2027: true});
  assert.deepEqual(hits.map(r => r.name), ['tennessee']);
});

test('returns empty array when no states match combined filters', () => {
  const hits = filterRows(sampleRows, {query: 'michigan', only2027: true});
  assert.deepEqual(hits, []);
});
