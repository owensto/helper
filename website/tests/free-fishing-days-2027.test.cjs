const { test } = require('node:test');
const assert = require('node:assert/strict');
const { fmtUsd, filterStates, estimateTripCost } = require('../public/assets/free-fishing-days-2027.js');

const sampleStates = [
  {
    id: 'us-florida',
    code: 'FL',
    name: 'Florida',
    region: 'Southeast',
    waterType: 'both',
    hasSaltwater: true,
    waterLabel: 'Freshwater & Saltwater',
    resAnnual: 17,
    resAnnualLabel: 'Resident freshwater annual',
    resShort: 17,
    resShortLabel: 'Resident freshwater annual',
    nr3Day: 17,
    nr3DayLabel: 'Non-resident freshwater 3-day',
    nr7Day: 30,
    nr7DayLabel: 'Non-resident freshwater 7-day',
    nrAnnual: 47,
    nrAnnualLabel: 'Non-resident freshwater annual',
    hasFreeDay: true,
    dates2027: 'April 3–4, 2027 (freshwater)',
    dates2026: 'April 4–5, 2026',
    freeRule: 'First consecutive Sat/Sun in April',
    freeVisitor: 'yes',
    authorityName: 'Florida FWC',
    exemptions: 'Youth under 16 exempt; FL residents 65+ exempt.',
  },
  {
    id: 'us-minnesota',
    code: 'MN',
    name: 'Minnesota',
    region: 'Midwest',
    waterType: 'freshwater',
    hasSaltwater: false,
    waterLabel: 'Freshwater Only',
    resAnnual: 25,
    resAnnualLabel: 'Resident annual fishing',
    resShort: 25,
    resShortLabel: 'Resident annual fishing',
    nr3Day: 36,
    nr3DayLabel: 'Non-resident 72-hour',
    nr7Day: 43,
    nr7DayLabel: 'Non-resident 7-day',
    nrAnnual: 51,
    nrAnnualLabel: 'Non-resident annual',
    hasFreeDay: true,
    dates2027: 'June 4–6, 2027',
    dates2026: 'June 5–7, 2026',
    freeRule: 'Take a Kid Fishing Weekend',
    freeVisitor: 'no',
    authorityName: 'Minnesota DNR',
    exemptions: 'Youth under 16 exempt.',
  },
  {
    id: 'us-alaska',
    code: 'AK',
    name: 'Alaska',
    region: 'West',
    waterType: 'both',
    hasSaltwater: true,
    waterLabel: 'Freshwater & Saltwater',
    resAnnual: 20,
    resAnnualLabel: 'Resident annual sport fishing',
    resShort: 20,
    resShortLabel: 'Resident annual sport fishing',
    nr3Day: 30,
    nr3DayLabel: 'Non-resident 3-day',
    nr7Day: 45,
    nr7DayLabel: 'Non-resident 7-day',
    nrAnnual: 100,
    nrAnnualLabel: 'Non-resident annual',
    hasFreeDay: false,
    dates2027: '',
    dates2026: '',
    freeRule: 'No statewide adult free fishing day',
    freeVisitor: 'none',
    authorityName: 'Alaska ADF&G',
    exemptions: 'Non-residents under 16 exempt; resident seniors 60+ free ID.',
  },
];

test('formats USD cleanly with cents when needed', () => {
  assert.equal(fmtUsd(17), '$17');
  assert.equal(fmtUsd(35.65), '$35.65');
  assert.equal(fmtUsd(0), '$0');
  assert.equal(fmtUsd(null), 'See agency');
});

test('filters states by water type, region, search query, and free-day toggles', () => {
  assert.deepEqual(filterStates(sampleStates, { water: 'freshwater' }).map(s => s.id), ['us-minnesota']);
  assert.deepEqual(filterStates(sampleStates, { water: 'saltwater' }).map(s => s.id), ['us-florida', 'us-alaska']);
  assert.deepEqual(filterStates(sampleStates, { water: 'both' }).map(s => s.id), ['us-florida', 'us-alaska']);
  assert.deepEqual(filterStates(sampleStates, { region: 'West' }).map(s => s.id), ['us-alaska']);
  assert.deepEqual(filterStates(sampleStates, { only2027: true, onlyVisitors: true }).map(s => s.id), ['us-florida']);
  assert.deepEqual(filterStates(sampleStates, { query: '  FWC  ' }).map(s => s.id), ['us-florida']);
});

test('estimates 1-6 angler weekend & annual costs accurately for residents and non-residents', () => {
  const fl4 = estimateTripCost(sampleStates[0], { anglers: 4, residency: 'non-resident', term: 'weekend', isFreeDay: false });
  assert.equal(fl4.total, 68);
  assert.equal(fl4.unitPrice, 17);
  assert.equal(fl4.freeApplied, false);

  const flFree = estimateTripCost(sampleStates[0], { anglers: 6, residency: 'non-resident', term: 'weekend', isFreeDay: true });
  assert.equal(flFree.total, 0);
  assert.equal(flFree.freeApplied, true);

  // Minnesota free day is residents-only: non-resident pays standard rate, resident pays $0
  const mnVisitor = estimateTripCost(sampleStates[1], { anglers: 2, residency: 'non-resident', term: 'weekend', isFreeDay: true });
  assert.equal(mnVisitor.freeApplied, false);
  assert.equal(mnVisitor.total, 72);

  const mnResident = estimateTripCost(sampleStates[1], { anglers: 2, residency: 'resident', term: 'weekend', isFreeDay: true });
  assert.equal(mnResident.freeApplied, true);
  assert.equal(mnResident.total, 0);

  // Alaska has no statewide adult free day
  const akFree = estimateTripCost(sampleStates[2], { anglers: 3, residency: 'non-resident', term: 'week', isFreeDay: true });
  assert.equal(akFree.freeApplied, false);
  assert.equal(akFree.total, 135);
});
