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
test('catch bonus: rarity, size and skill pay more; the streak adds 10% per fish up to 50%',()=>{
 assert.deepEqual(C.bonus({rarity:'common'},1,70),{parts:[],xp:0,coins:0});
 const b=C.bonus({rarity:'legendary',trophy:true,quick:true,smooth:true,clean:true},3,70);
 assert.equal(b.xp,130);assert.deepEqual(b.parts.map(p=>p[1]),[140,60,10,15,10,Math.round((70+235)*.2)]);assert.equal(b.coins,235+61);
 assert.equal(C.streakPct(1),0);assert.equal(C.streakPct(2),10);assert.equal(C.streakPct(6),50);assert.equal(C.streakPct(11),50);assert.equal(C.streakPct(40),50);assert.equal(C.streakPct(-2),0);
});
test('hook depth: every species has a depth, every water has fish at two or more depths, the weight favours the fit',()=>{
 for(const s of G.species)assert.ok([0,1,2].includes(C.depthOf[s.id]),s.id);
 for(const w of Object.keys(G.waters))assert.ok(new Set(G.species.filter(s=>s.water===w).map(s=>C.depthOf[s.id])).size>=2,w);
 assert.deepEqual([0,1,2].map(d=>C.depthWeight('lake-trout',d)),[.25,1,4]);
});
test('more: a new or broken save gives safe values; workshop, supplies and setup follow their costs and limits',()=>{
 const m=C.moreRestore({depth:7,setup:'x',up:{line:99,reel:-1},scent:400,leader:'a',stars:{river:9},best:-3,daily:{date:'bad',n:['x']}});
 assert.deepEqual([m.depth,m.setup,m.up.line,m.up.reel,m.up.hook,m.scent,m.leader,m.stars.river,m.best,m.daily.date],[1,'mid',4,0,0,15,0,3,0,'']);
 const s=C.restore(null,places),n=C.moreRestore(null);s.coins=500;
 assert.ok(C.upgrade(s,n,'line'));assert.equal(s.coins,200);assert.equal(C.upgrade(s,n,'line'),false,'level 2 costs 700');assert.equal(n.up.line,1);
 assert.ok(C.supply(s,n,'scent'));assert.equal(n.scent,5);assert.equal(s.coins,110);assert.equal(C.supply(s,n,'leader'),false,'not enough coins');s.coins=140;assert.ok(C.supply(s,n,'leader'));assert.equal(n.leader,1);
 assert.ok(C.tune(n).attract>1);n.scent=0;n.setup='light';const t=C.tune(n);assert.ok(t.wear<1.25&&t.tier>0);n.setup='heavy';assert.ok(C.tune(n).wear>1.25&&C.tune(n).tier<0);
 assert.deepEqual(C.moreRestore(JSON.parse(JSON.stringify(n))),n,'a saved value loads unchanged');
});
test('stars: half, all, all at trophy size; each star pays once',()=>{
 const ice=G.species.filter(s=>s.water==='ice'),col={},book={},s=C.restore(null,places),m=C.moreRestore(null),c0=s.coins;
 assert.equal(C.starsClaim(s,m,'ice',col,book).stars,0);
 ice.slice(0,3).forEach(f=>{col[f.id]={length:f.min};});assert.equal(C.starsClaim(s,m,'ice',col,book).coins,100);assert.equal(C.starsClaim(s,m,'ice',col,book).coins,0);
 ice.forEach(f=>{col[f.id]={length:f.min};});assert.equal(C.starsClaim(s,m,'ice',col,book).coins,300);
 ice.forEach(f=>{book[f.id]={l:C.trophyAt(f)};});const r=C.starsClaim(s,m,'ice',col,book);assert.deepEqual([r.stars,r.coins],[3,800]);assert.equal(s.coins-c0,1200);
});
test('ranks, daily set, quest change and session pay',()=>{
 assert.equal(C.rank(0).name,'Bank Angler');assert.equal(C.rank(5).name,'Weekend Angler');assert.equal(C.rank(88).next,null);assert.equal(C.rankPoints({},{}),0);{const col={},book={};for(const f of G.species){col[f.id]={length:f.max};}assert.equal(C.rankPoints(col,book),88);}assert.equal(C.xpScale(1),1);assert.ok(C.xpScale(10)<.5);
 for(let d=1;d<29;d++){const date='2026-12-'+String(d).padStart(2,'0'),a=C.dailySet(date,{}),b=C.dailySet(date,{depth:true});assert.notEqual(a[0].id,a[1].id);assert.ok(a.every(q=>!q.depth));assert.deepEqual(b,C.dailySet(date,{depth:true}));}
 const s=C.restore(null,places),m=C.moreRestore(null),c0=s.coins,date='2026-12-01',set=C.dailySet(date,{depth:true});let paid=0;
 for(let i=0;i<12;i++){const r=C.dailyEvent(s,m,date,{type:'land',id:G.species[i].id,rarity:'rare',smooth:true,quick:true,trophy:true,depth:i%3},i>5,{depth:true});paid+=r.coins;}
 assert.equal(paid,2*C.dailyCoins+C.dailyBonus);assert.equal(s.coins-c0,paid);assert.ok(m.daily.bonus);
 assert.equal(C.dailyEvent(s,m,'2026-12-02',{type:'lose'},false,{}).coins,0);assert.deepEqual(m.daily.paid,[false,false],'a new day starts clean');
 const q=C.questRestore({id:'five',n:3,done:6},{total:9});s.coins=20;assert.ok(C.questSwap(s,q,m,{}));assert.notEqual(q.id,'five');assert.equal(s.coins,20,'the first change is free');assert.equal(C.questSwap(s,q,m,{}),false,'the second change costs 30 coins');s.coins=50;assert.ok(C.questSwap(s,q,m,{}));assert.equal(s.coins,20);
 const d=C.questRestore({id:'depths3',n:0,done:6},{depth:true});C.questEvent(d,{type:'land',id:'walleye',depth:1});C.questEvent(d,{type:'land',id:'walleye',depth:1});assert.equal(d.n,1);C.questEvent(d,{type:'land',id:'walleye',depth:0});assert.equal(C.questEvent(d,{type:'land',id:'walleye',depth:2},{depth:true}).id,'depths3');
 assert.notEqual(C.questRestore({id:'depths3',n:1,done:6},{}).id,'depths3','no depth quest before the depth opens');
 const e=C.sessionEnd(s,m,6.2,4);assert.deepEqual([e.coins,e.best,m.best],[210,true,6.2]);assert.equal(C.sessionEnd(s,m,5,3).coins,45);assert.equal(C.sessionEnd(s,m,0,0).coins,0);
});
test('Cast & Catch 5.0 knot & drag rigging presets alter fight physics and validate cleanly on restore',()=>{
 const safe=C.moreRestore({knot:'palomar',drag:'safe22'}),strike=C.moreRestore({knot:'loop',drag:'strike30'}),fg=C.moreRestore({knot:'fg',drag:'safe22'});
 const rs=C.rigEffects(safe),rt=C.rigEffects(strike),rf=C.rigEffects(fg);
 assert.ok(rs.wear>rt.wear,'Safe 22% Drag protects line wear');
 assert.ok(rt.reel>rs.reel&&rt.tension>rs.tension,'Strike 30% Drag reels faster with steeper tension');
 assert.ok(rt.action>rs.action&&rt.hookup>rs.hookup,'Non-Slip Loop boosts lure action and hook-up');
 assert.ok(rs.strength>rt.strength,'Palomar 95% has strongest knot rating');
 assert.ok(rf.stealth>rs.stealth,'FG Slim Leader improves cast stealth');
 const bad=C.moreRestore({knot:'bad',drag:'max',bosses:['old-ironsides','fake','old-ironsides'],cups:{wins:-2,medals:['gold','plastic'],bestBag:Infinity}});
 assert.equal(bad.knot,'palomar');assert.equal(bad.drag,'safe22');
 assert.deepEqual(bad.bosses,['old-ironsides']);
 assert.deepEqual(bad.cups,{wins:0,medals:['gold'],bestBag:0});
});
test('Cast & Catch 5.0 3-Stage Angler Cup scores cast-by-cast against 4 pro rivals and awards medals/purses',()=>{
 const s=C.restore(null,places),m=C.moreRestore(null),c0=s.coins;
 const cup=C.cupCreate('2026-12-30',7);
 assert.equal(cup.rivals.length,4);assert.equal(C.cupRounds.map(r=>r.water).join(','),'river,flats,offshore');
 // Sweep all 3 rounds with monster weights to win Gold Angler Cup
 for(let stage=0;stage<3;stage++){
  assert.equal(cup.round,stage);
  for(let c=0;c<5;c++){
   const st=C.cupRecordCast(cup,stage===0?8:stage===1?45:260,'Trophy');
   assert.equal(st.castsDone,c+1);assert.equal(st.list.length,5);
   assert.equal(st.roundComplete,c===4);
  }
  const res=C.cupResolveRound(s,m,cup);
  assert.equal(res.rank,1);
  assert.ok(res.purse>=160);
  if(stage<2){assert.equal(res.advanced,true);assert.equal(cup.finished,false);}
  else{assert.equal(res.champion,true);assert.equal(cup.finished,true);}
 }
 assert.equal(m.cups.wins,1);assert.deepEqual(m.cups.medals,['bronze','silver','gold']);
 assert.ok(s.coins>c0+900);
 // Missing the cut eliminates cleanly
 const cup2=C.cupCreate('2026-12-30',11);
 for(let c=0;c<5;c++)C.cupRecordCast(cup2,0,'Missed');
 const elim=C.cupResolveRound(s,m,cup2);
 assert.equal(elim.advanced,false);assert.equal(cup2.finished,true);
});
test('Cast & Catch 5.0 Boss Leviathan defeats persist once and pay full first-time bounty',()=>{
 const s=C.restore(null,places),m=C.moreRestore(null),c0=s.coins;
 const first=C.recordBoss(s,m,'old-ironsides');
 assert.equal(first.first,true);assert.equal(first.coins,260);assert.deepEqual(m.bosses,['old-ironsides']);
 const again=C.recordBoss(s,m,'old-ironsides');
 assert.equal(again.first,false);assert.ok(again.coins>0&&again.coins<first.coins);
 assert.deepEqual(m.bosses,['old-ironsides']);
 assert.equal(s.coins-c0,first.coins+again.coins);
 assert.equal(C.recordBoss(s,m,'not-a-boss').coins,0);
});
test('the built game page carries the 25 real places with their trip paths and target species',()=>{const fs=require('node:fs'),path=require('node:path'),html=fs.readFileSync(path.join(__dirname,'../dist/play/index.html'),'utf8');const data=JSON.parse(html.match(/<script id="career-data" type="application\/json">([^<]+)<\/script>/)[1]);const world=JSON.parse(fs.readFileSync(path.join(__dirname,'../src/world.json'),'utf8'));assert.equal(data.places.length,25);assert.equal(new Set(data.places.map(p=>p.water)).size,6);for(const p of data.places){const source=world.trips.find(t=>t.id===p.id);assert.equal(p.canonicalPath,source.canonicalPath);assert.deepEqual(p.speciesIds,source.speciesIds);assert.ok(C.targets(p).length>0,p.id);assert.ok(G.waters[p.water],p.id);}});
test('the game page is light: three own scripts, no outside code, and art for every water and species',()=>{const fs=require('node:fs'),path=require('node:path'),root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'dist/play/index.html'),'utf8');assert.ok(html.length<60000,'page HTML stays small');assert.doesNotMatch(html,/cdn\.jsdelivr|three\.module/);for(const name of ['game-engine.js','game-career.js','game-play.js'])assert.match(html,new RegExp('/assets/'+name.replace('.','\\.')+'\\?v='));const plates=JSON.parse(html.match(/data-plates='([^']+)'/)[1].replace(/&quot;/g,'"'));for(const w of Object.keys(G.waters)){assert.ok(plates[w].hz>.3&&plates[w].hz<.5,w);for(const file of [plates[w].thumb,...Object.values(plates[w].sizes)])assert.ok(fs.existsSync(path.join(root,'public',file)),file);}for(const s of G.species)for(const size of [320,640])assert.ok(fs.existsSync(path.join(root,'public/media/game/fish',s.id+'-'+size+'.webp')),s.id);assert.ok(fs.statSync(path.join(root,'public/assets/game-play.js')).size<104000);});
test('Cast & Catch 5.0 /play/ JSON-LD, /tools/fishing-calendar/ Plan & Pack card, and beacon.js fetch fallback',()=>{
 const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),root=path.join(__dirname,'..');
 const playHtml=fs.readFileSync(path.join(root,'dist/play/index.html'),'utf8');
 assert.match(playHtml,/data-v5="5\.0"/);
 assert.match(playHtml,/\/assets\/game-v5\.js\?v=/);
 const blocks=[...playHtml.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map(m=>JSON.parse(m[1].replace(/<\\\//g,'</')));
 const types=new Set(blocks.flatMap(d=>Array.isArray(d['@graph'])?d['@graph'].map(n=>n['@type']):[d['@type']]));
 assert.ok(types.has('VideoGame'),'VideoGame JSON-LD present');
 assert.ok(types.has('WebApplication'),'WebApplication JSON-LD present');
 assert.ok(types.has('FAQPage'),'FAQPage JSON-LD present');
 const calHtml=fs.readFileSync(path.join(root,'dist/tools/fishing-calendar/index.html'),'utf8');
 assert.match(calHtml,/Plan &amp; Pack This Day/);
 assert.match(calHtml,/data-track-src="cal-selected-day"/);
 assert.match(calHtml,/tag=mediaatlas08-20/);
 for(const href of ['/tools/tide-moon-bite-predictor/','/tools/free-fishing-days-2027/','/play/'])assert.ok(calHtml.includes('href="'+href+'"'),href);
 for(const route of ['dist/tools/index.html','dist/tools/angler-iq-quiz/index.html','dist/tools/tide-moon-bite-predictor/index.html']){
  assert.ok(fs.readFileSync(path.join(root,route),'utf8').includes('href="/play/"'),route);
 }
 // Verify beacon.js falls back cleanly to fetch(..., {method:'POST', keepalive:true}) when sendBeacon returns false
 const beaconSrc=fs.readFileSync(path.join(root,'public/assets/beacon.js'),'utf8');
 const fetchCalls=[];
 const sandbox={
  window:{innerWidth:1280},
  document:{prerendering:false,visibilityState:'visible',referrer:'',cookie:'',addEventListener(){}},
  location:{hostname:'castward.app',pathname:'/play/',protocol:'https:',search:'',origin:'https://castward.app'},
  navigator:{webdriver:false,sendBeacon(){return false;}},
  URLSearchParams,URL,Blob,
  sessionStorage:{getItem(){return '';},setItem(){}},
  fetch(url,opts){fetchCalls.push({url,opts});return Promise.resolve();}
 };
 vm.runInNewContext(beaconSrc,sandbox);
 assert.equal(fetchCalls.length,1);
 assert.equal(fetchCalls[0].opts.method,'POST');
 assert.equal(fetchCalls[0].opts.keepalive,true);
});
