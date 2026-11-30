const test=require('node:test'),assert=require('node:assert/strict');
const G=require('../public/assets/game-engine.js'),C=require('../public/assets/game-career.js');
const places=[{id:'river-trip',level:1,licence:'us-montana',permit:{coins:60},speciesIds:['rainbow-trout']},{id:'ice-trip',level:2,licence:'ca-manitoba',permit:{coins:70},speciesIds:['walleye']}];
const catchEntry={id:'rainbow-trout',species:'Rainbow trout',length:58,weight:2.2,water:'River'};
test('licence purchase, catch objectives, level unlock and travel form a full career loop',()=>{const s=C.restore(null,places);assert.equal(C.travel(s,places[1]),false);assert.ok(C.travel(s,places[0]));assert.equal(s.coins,240);C.land(s,places[0],catchEntry,true,'2026-11-11');assert.deepEqual(s.objectives['river-trip'],[true,true,true]);assert.equal(C.level(s),2);assert.ok(C.travel(s,places[1]));assert.equal(s.place,'ice-trip');const coins=s.coins;assert.ok(C.travel(s,places[1]));assert.equal(s.coins,coins);});
test('objectives award once; species records retain their largest catch',()=>{const s=C.restore(null,places);const a=C.land(s,places[0],catchEntry,true,'2026-11-11'),b=C.land(s,places[0],{...catchEntry,length:30},true,'2026-11-11');assert.ok(a.xp>b.xp);assert.equal(s.records['rainbow-trout'].length,58);});
test('gear has measurable effects; repeat purchases equip without charging twice',()=>{const s=C.restore(null,places);assert.ok(C.buy(s,'rod'));assert.equal(C.effects(s).cast,1.2);const coins=s.coins;assert.ok(C.buy(s,'rod'));assert.equal(s.coins,coins);assert.equal(C.buy(s,'boat'),false);});
test('streak uses UTC dates and cannot award twice on one date',()=>{const s=C.restore(null,places);C.visit(s,'2026-11-11');const coins=s.coins;C.visit(s,'2026-11-11');assert.equal(s.coins,coins);C.visit(s,'2026-11-12');assert.equal(s.streak,2);C.visit(s,'2026-11-15');assert.equal(s.streak,1);});
test('daily challenge caps its reward and weekly water is deterministic',()=>{const s=C.restore(null,places);for(let i=0;i<3;i++)C.land(s,null,catchEntry,false,'2026-11-11',true);const coins=s.coins;C.land(s,null,catchEntry,false,'2026-11-11',true);assert.equal(s.coins-coins,70);assert.equal(s.daily.count,3);assert.equal(C.weekly('2026-11-11',places),C.weekly('2026-11-12',places));});
test('save validation rejects corrupt fields, impossible records and unowned equipment',()=>{const s=C.restore({xp:Infinity,coins:-8,owned:['unknown','rod','rod'],equipped:{boat:'boat',rod:'rod'},permits:['bad'],place:'ice-trip',records:{'rainbow-trout':{...catchEntry,length:900}},objectives:{'river-trip':['true',true,1]},lastDay:'bad'},places);assert.equal(s.xp,0);assert.equal(s.coins,0);assert.deepEqual(s.owned,['rod']);assert.deepEqual(s.equipped,{rod:'rod'});assert.deepEqual(s.records,{});assert.equal(s.place,null);assert.deepEqual(s.objectives['river-trip'],[false,true,false]);assert.equal(s.lastDay,null);});
test('boat depth adds to the lure depth regardless of purchase order',()=>{const s=C.restore(null,places);s.coins=1000;C.buy(s,'boat');C.buy(s,'jig');assert.equal(C.effects(s).depth,12);});
test('the first-cast aid is consumed once and survives reload, import, and older careers',()=>{
 const s=C.restore(null,places);assert.equal(C.firstCast(s),true);assert.equal(C.firstCast(s),false);
 assert.equal(C.firstCast(C.restore(JSON.parse(JSON.stringify(s)),places)),false);
 assert.equal(C.firstCast(C.restore({total:1},places)),false);
 assert.equal(C.firstCast(C.restore({firstCastUsed:'true'},places)),true);
});
test('the next goal follows the current catch and unfinished place objectives',()=>{
 const s=C.restore(null,places);assert.equal(C.nextGoal(s,null).action,'cast');
 C.land(s,null,catchEntry,false,'2026-11-11');assert.equal(C.nextGoal(s,null).action,'map');
 C.travel(s,places[0]);assert.match(C.nextGoal(s,places[0]).text,/Rainbow trout/);
 C.land(s,places[0],catchEntry,true,'2026-11-11');assert.equal(C.nextGoal(s,places[0]).action,'map');
});
test('quests: fixed opening order, progress, a lost fish resets a row quest, rewards come once',()=>{
 const q=C.questRestore(null,{total:0},()=>0);assert.equal(q.id,'first');
 const land=(o={})=>({type:'land',id:'rainbow-trout',rarity:'common',...o});
 assert.equal(C.questEvent(q,land(),{},()=>0).id,'first');assert.equal(q.id,'row2');
 assert.equal(C.questEvent(q,land()),null);assert.equal(q.n,1);C.questEvent(q,{type:'lose'});assert.equal(q.n,0);
 C.questEvent(q,land());assert.equal(C.questEvent(q,land()).coins,60);assert.equal(q.id,'kinds2');
 C.questEvent(q,land());assert.equal(C.questEvent(q,land()),null,'the same species does not count twice');assert.equal(q.n,1);
 assert.equal(C.questEvent(q,land({id:'brown-trout'}),{},()=>0).id,'kinds2');assert.equal(q.done,3);assert.equal(q.n,0);
 assert.ok(!['first','row2','kinds2'].includes(q.id));
 for(let i=0;i<200;i++){const before=q.id;const done=C.questEvent(q,land({quick:true,clean:true,smooth:true,trophy:true,low:true,isNew:true,rarity:'rare',id:G.species[i%34].id}),{complete:true});if(done){assert.equal(done.id,before);assert.notEqual(q.id,before,'no quest twice in a row');assert.notEqual(q.id,'new1','no new-species quest when the Fish Log is complete');}}
});
test('quests: a saved quest loads with its progress; bad data and returning players get a valid quest',()=>{
 const q=C.questRestore({id:'row3',n:2,done:7,last:'five',best:4},{total:9});assert.deepEqual([q.id,q.n,q.done,q.best],['row3',2,7,4]);
 assert.equal(C.questRestore({id:'nope',n:'x',done:-4,ids:'bad'},{total:3},()=>0).id,'row2','a player with fish skips the first-fish quest');
 const k=C.questRestore({id:'kinds3',n:9,ids:['rainbow-trout','rainbow-trout','no-fish','brown-trout','walleye'],done:5},{});assert.deepEqual(k.ids,['rainbow-trout','brown-trout']);assert.equal(k.n,2);
 assert.equal(C.questRestore({id:'five',n:99,done:5},{}).n,4);
});
test('catch bonus: rarity, size and skill pay more; the streak adds 10% per fish up to 100%',()=>{
 assert.deepEqual(C.bonus({rarity:'common'},1,70),{parts:[],xp:0,coins:0});
 const b=C.bonus({rarity:'legendary',trophy:true,quick:true,smooth:true,clean:true},3,70);
 assert.equal(b.xp,130);assert.deepEqual(b.parts.map(p=>p[1]),[140,60,10,15,10,Math.round((70+235)*.2)]);assert.equal(b.coins,235+61);
 assert.equal(C.streakPct(1),0);assert.equal(C.streakPct(2),10);assert.equal(C.streakPct(6),50);assert.equal(C.streakPct(11),100);assert.equal(C.streakPct(40),100);assert.equal(C.streakPct(-2),0);
});
test('the built game page carries the 25 real places with their trip paths and target species',()=>{const fs=require('node:fs'),path=require('node:path'),html=fs.readFileSync(path.join(__dirname,'../dist/play/index.html'),'utf8');const data=JSON.parse(html.match(/<script id="career-data" type="application\/json">([^<]+)<\/script>/)[1]);const world=JSON.parse(fs.readFileSync(path.join(__dirname,'../src/world.json'),'utf8'));assert.equal(data.places.length,25);assert.equal(new Set(data.places.map(p=>p.water)).size,6);for(const p of data.places){const source=world.trips.find(t=>t.id===p.id);assert.equal(p.canonicalPath,source.canonicalPath);assert.deepEqual(p.speciesIds,source.speciesIds);assert.ok(C.targets(p).length>0,p.id);assert.ok(G.waters[p.water],p.id);}});
test('the game page is light: three own scripts, no outside code, and art for every water and species',()=>{const fs=require('node:fs'),path=require('node:path'),root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'dist/play/index.html'),'utf8');assert.ok(html.length<60000,'page HTML stays small');assert.doesNotMatch(html,/cdn\.jsdelivr|three\.module/);for(const name of ['game-engine.js','game-career.js','game-play.js'])assert.match(html,new RegExp('/assets/'+name.replace('.','\\.')+'\\?v='));const plates=JSON.parse(html.match(/data-plates='([^']+)'/)[1].replace(/&quot;/g,'"'));for(const w of Object.keys(G.waters)){assert.ok(plates[w].hz>.3&&plates[w].hz<.5,w);for(const file of [plates[w].thumb,...Object.values(plates[w].sizes)])assert.ok(fs.existsSync(path.join(root,'public',file)),file);}for(const s of G.species)for(const size of [320,640])assert.ok(fs.existsSync(path.join(root,'public/media/game/fish',s.id+'-'+size+'.webp')),s.id);assert.ok(fs.statSync(path.join(root,'public/assets/game-play.js')).size<86000);});
