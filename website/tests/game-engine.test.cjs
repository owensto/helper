const test=require('node:test');
const assert=require('node:assert/strict');
const G=require('../public/assets/game-engine.js');
test('every water has discoverable fish and all three rarity tiers',()=>{
 assert.equal(new Set(G.species.map(s=>s.id)).size,34);
 for(const id of Object.keys(G.waters)){
  const pool=G.species.filter(s=>s.water===id);assert.ok(pool.length>=3);
  assert.deepEqual(new Set(pool.map(s=>s.rarity)),new Set(['common','rare','legendary']));
  const rng=G.random(42),seen=new Set();for(let i=0;i<1000;i++)seen.add(G.choose(id,.8,'spoon',rng).id);
  assert.deepEqual(seen,new Set(pool.map(s=>s.id)));
 }
});
test('daily challenges and fish sequences are stable for one UTC date',()=>{
 const a=G.daily('2026-11-11'),b=G.daily('2026-11-11');assert.deepEqual(a,b);
 const x=G.random(a.seed),y=G.random(b.seed);for(let i=0;i<20;i++)assert.equal(G.choose(a.water,.7,'spoon',x).id,G.choose(b.water,.7,'spoon',y).id);
 assert.notEqual(a.seed,G.daily('2026-11-12').seed);assert.ok(G.waters[a.water]);
});
test('streak scoring is capped and rare fish earn more',()=>{
 assert.ok(G.points('common',1,2)>G.points('common',1,1));assert.equal(G.points('common',1,100),G.points('common',1,9));assert.ok(G.points('legendary',.5,1)>G.points('rare',1,1));
});
test('old catch books migrate; corrupt records cannot create unlocks or scores',()=>{
 const c={species:'Rainbow trout',length:40,weight:.8,water:'River'};
 const old=G.restore({log:[c],best:c});assert.equal(old.total,1);assert.equal(old.collected['rainbow-trout'].species,c.species);
 const bad=G.restore({total:'999',log:[{...c,weight:Infinity}],scores:[{score:'999',date:'today'},null],daily:{'garbage':3}});assert.equal(bad.total,0);assert.deepEqual(bad.log,[]);assert.deepEqual(bad.daily,{});assert.deepEqual(bad.scores,[]);
});
test('Cast & Catch 5.0 conditions: deterministic tide/thermocline and barometric fronts per water',()=>{
 const c1=G.conditionsOf('2026-12-30',0,'flats'),c2=G.conditionsOf('2026-12-30',0,'flats');
 assert.deepEqual(c1,c2);
 assert.equal(c1.coastal,true);assert.ok(c1.tideStage&&!c1.thermoclineRegime);
 const fw=G.conditionsOf('2026-12-30',1,'river');
 assert.equal(fw.coastal,false);assert.ok(fw.thermoclineRegime&&!fw.tideStage);
 const baros=new Set();
 for(let sh=0;sh<6;sh++){
  const cf=G.conditionsOf('2026-12-30',0,'offshore',sh);
  baros.add(cf.barometer.id);
  assert.ok([0,1,2].includes(cf.optimalDepth));
  assert.ok(cf.pill.includes('•'));
 }
 assert.deepEqual(baros,new Set(['falling','steady','high']));
 const falling=[0,1,2].map(sh=>G.conditionsOf('2026-12-30',0,'flats',sh)).find(x=>x.barometer.id==='falling');
 const high=[0,1,2].map(sh=>G.conditionsOf('2026-12-30',0,'flats',sh)).find(x=>x.barometer.id==='high');
 assert.equal(falling.barometer.strikeMult,1.25);assert.equal(falling.inHg,29.74);
 assert.equal(high.barometer.strikeMult,.85);assert.equal(high.inHg,30.26);
 assert.ok(falling.optimalDepth<=high.optimalDepth);
});
test('Cast & Catch 5.0 active retrieve cadences reward lure-matched sync pulses',()=>{
 assert.equal(G.cadenceForLure('fly').id,'strip');
 assert.equal(G.cadenceForLure('jig').id,'jig');
 assert.equal(G.cadenceForLure('spinner').id,'twitch');
 const matched=G.evalCadence('fly','strip',3),mismatch=G.evalCadence('fly','jig',3);
 assert.equal(matched.matched,true);assert.equal(mismatch.matched,false);
 assert.ok(matched.reactionMult>mismatch.reactionMult);
 assert.ok(matched.trophyBonus>mismatch.trophyBonus);
});
test('Cast & Catch 5.0 named Boss Leviathans cover all 6 waters with 98th-100th percentile specs and 3 stamina phases',()=>{
 assert.equal(new Set(G.species.map(s=>s.id)).size,34,'34 canonical species preserved');
 for(const w of Object.keys(G.waters)){
  const b=G.bossFor(w,()=>0);assert.equal(b.water,w);
  const sp=G.species.find(s=>s.id===b.speciesId);assert.ok(sp&&sp.water===w,b.id);
  const spec=G.bossSpecimen(b,()=>.5);
  assert.ok(spec.size>=.98&&spec.size<=1,b.id);
  assert.ok(spec.length>=sp.min&&spec.length<=sp.max,b.id);
  const prof=G.bossFightProfile(b,spec.size),normal=G.fightProfile(sp,spec.size);
  assert.equal(prof.boss,true);assert.equal(prof.phases,3);
  assert.ok(prof.duration>normal.duration);
 }
 const names=G.bosses.map(b=>b.name).join(' | ');
 for(const must of ['Old Ironsides','Midnight Express','Mangrove Ghost','Copperback King','Coral Crusher','Icebreaker']){
  assert.ok(names.includes(must),must);
 }
});
test('Rival Ghost Challenge (?rival=<base64url>) round-trips cleanly and rejects malformed payloads',()=>{
 for(const sample of [
  {s:18.4,m:'derby',r:'Master Angler',f:'Black Marlin',d:'2026-12-30'},
  {s:142.75,m:'cup',r:'Gold Angler Cup',f:'Offshore Championship',d:'2026-12-30'},
  {s:64.2,m:'boss',r:'Boss Crown',f:'"Old Ironsides" Lake Sturgeon',d:'2026-12-30'}
 ]){
  const tok=G.encodeRival(sample);
  assert.match(tok,/^[A-Za-z0-9_-]+$/,'base64url safe characters only');
  assert.deepEqual(G.decodeRival(tok),sample);
  const url=G.rivalUrl(sample);
  assert.equal(url,'https://castward.app/play/?rival='+tok);
 }
 for(const bad of ['',null,undefined,123,'not valid base64!','a'.repeat(450),
  Buffer.from('not-json').toString('base64url'),
  Buffer.from(JSON.stringify([1,2,3])).toString('base64url'),
  Buffer.from(JSON.stringify({s:-5,m:'derby',r:'A',f:'B',d:'2026-12-30'})).toString('base64url'),
  Buffer.from(JSON.stringify({s:999999,m:'derby',r:'A',f:'B',d:'2026-12-30'})).toString('base64url'),
  Buffer.from(JSON.stringify({s:10,m:'hacked',r:'A',f:'B',d:'2026-12-30'})).toString('base64url'),
  Buffer.from(JSON.stringify({s:10,m:'derby',r:'A',f:'B',d:'bad-date'})).toString('base64url')
 ]){
  assert.equal(G.decodeRival(bad),null,'malformed payload rejected');
 }
 const xssTok=G.encodeRival({s:12.5,m:'derby',r:'<script>alert(1)</script>',f:'<b>Bass</b>',d:'2026-12-30'});
 const dec=G.decodeRival(xssTok);
 assert.ok(!dec.r.includes('<')&&!dec.f.includes('<'),'HTML angle brackets stripped');
});
