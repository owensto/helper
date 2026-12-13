const test = require('node:test');
const assert = require('node:assert/strict');
const { buildPlan, formatRange } = require('../public/assets/sleeper-house.js');

const SAMPLE = {
  formats: [
    { id: 'guided-day', label: 'Guided day trip', fit: 'Mobile', shelter: 'Day', mobility: 'High', askOperator: 'Ask bait', sourceLabel: 'MN DNR', sourceUrl: 'https://www.dnr.state.mn.us/fishing/regs.html' },
    { id: 'sleeper-house', label: 'Sleeper house', fit: 'Overnight', shelter: 'Heated cabin', mobility: 'Low', askOperator: 'Ask CO detector', sourceLabel: 'MN DNR CO', sourceUrl: 'https://www.dnr.state.mn.us/safety/ice/carbon-monoxide-poisoning-ice-shelters.html' }
  ],
  loads: [
    { id: 'foot', label: 'Walking', clearMin: 4, clearMax: 4, stationary: '6 inches' },
    { id: 'sled-atv', label: 'Snowmobile', clearMin: 5, clearMax: 7, stationary: '10 inches' },
    { id: 'wheelhouse', label: 'Heavy-duty truck with wheelhouse', clearMin: 20, clearMax: null, stationary: '22+ inches' }
  ]
};

test('formats clear and white ice ranges accurately', () => {
  assert.equal(formatRange(4, 4, 1), '4 inches');
  assert.equal(formatRange(4, 4, 2), '8 inches');
  assert.equal(formatRange(5, 7, 2), '10\u201314 inches');
  assert.equal(formatRange(20, null, 1), '20+ inches');
  assert.equal(formatRange(20, null, 2), '40+ inches');
});

test('doubles wheelhouse thickness on white ice and returns sleeper guidance', () => {
  const plan = buildPlan(SAMPLE, { format: 'sleeper-house', load: 'wheelhouse', ice: 'white' });
  assert.equal(plan.format.id, 'sleeper-house');
  assert.equal(plan.thicknessText, '40+ inches');
  assert.match(plan.iceNote, /doubled for white/i);
  assert.match(plan.parkingNote, /50 feet/i);
  assert.match(plan.regsNote, /March 31/i);
});

test('falls back safely on unknown selections', () => {
  const plan = buildPlan(SAMPLE, { format: 'bad', load: 'bad', ice: 'clear' });
  assert.equal(plan.format.id, 'guided-day');
  assert.equal(plan.load.id, 'foot');
  assert.equal(plan.thicknessText, '4 inches');
});

test('does not present clear-ice parked-load figures as white-ice minimums', () => {
  for (const load of SAMPLE.loads) {
    const plan = buildPlan(SAMPLE, { format: 'sleeper-house', load: load.id, ice: 'white' });
    assert.match(plan.parkingNote, /Do not use the clear-ice stationary figures/);
    assert.doesNotMatch(plan.parkingNote, /(?:6|10|22\+) inches/);
    assert.match(plan.parkingNote, /under 7 days/);
  }
});
