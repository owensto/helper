const {test} = require('node:test');
const assert = require('node:assert/strict');
const {compare} = require('../public/assets/wader-fit.js');
const rows = [{name:'Simms M regular',maker:'Simms',girth:[39,40],inseam:[33,34],foot:[9,11]}];
const base = {maker:'Simms',unit:'in',chest:39,waist:37,hips:40,inseam:33,foot:10};
test('uses the largest body measurement, including hips', () => {
  assert.deepEqual(compare(base,rows).checks[0].misses,[]);
  assert.deepEqual(compare({...base,hips:41},rows).checks[0].misses,['girth']);
});
test('converts centimeters without converting shoe size', () => {
  const result = compare({...base,unit:'cm',chest:99.06,waist:93.98,hips:101.6,inseam:83.82},rows);
  assert.deepEqual(result.checks[0].misses,[]);
  assert.equal(result.measurements.foot,10);
});
test('reports independent leg and foot mismatches', () => {
  assert.deepEqual(compare({...base,inseam:32,foot:12},rows).checks[0].misses,['inseam','foot']);
});
test('does not round an out-of-range measurement into a match', () => {
  assert.deepEqual(compare({...base,hips:40.001},rows).checks[0].misses,['girth']);
});
test('rejects blank, nonfinite, zero and negative measurements', () => {
  for (const value of ['', ' ', 'no', Infinity, 0, -1]) assert.equal(compare({...base,chest:value},rows),null);
});
test('never mixes makers or unknown units', () => {
  assert.deepEqual(compare({...base,maker:'Orvis'},rows).checks,[]);
  assert.equal(compare({...base,unit:'mm'},rows),null);
});
