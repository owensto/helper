const test = require('node:test');
const assert = require('node:assert/strict');
const { buildBrief } = require('../public/assets/sight-fishing.js');

const SAMPLE = [
  { id: 'tx-red-drum', label: 'Red drum TX', habitat: '1 to 4 feet', cue: 'Tailing', forage: 'Shrimp', tideNote: 'NOAA', sourceLabel: 'TPWD', sourceUrl: 'https://tpwd.texas.gov/huntwild/wild/species/reddrum/' },
  { id: 'fl-bonefish', label: 'Bonefish FL', habitat: 'Less than 1 foot', cue: 'Schools', forage: 'Crabs', tideNote: 'Skinny flats', sourceLabel: 'FWC', sourceUrl: 'https://myfwc.com/wildlifehabitats/profiles/saltwater/bonefish/' }
];

test('selects matching fishery profile', () => {
  const res = buildBrief(SAMPLE, { fishery: 'fl-bonefish', access: 'boat', clarity: 'clear-sun' });
  assert.equal(res.profile.id, 'fl-bonefish');
  assert.match(res.accessNote, /clock-face/i);
  assert.match(res.clarityNote, /polarized/i);
});

test('handles wind/glare visibility guidance', () => {
  const res = buildBrief(SAMPLE, { fishery: 'tx-red-drum', access: 'wade', clarity: 'glare-wind' });
  assert.equal(res.profile.id, 'tx-red-drum');
  assert.match(res.accessNote, /Slowly|footing/i);
  assert.match(res.clarityNote, /wind ripple/i);
});

test('falls back cleanly to first profile when unknown id passed', () => {
  const res = buildBrief(SAMPLE, { fishery: 'unknown', access: 'unknown', clarity: 'unknown' });
  assert.equal(res.profile.id, 'tx-red-drum');
  assert.ok(res.accessNote.length > 10);
  assert.ok(res.clarityNote.length > 10);
});
