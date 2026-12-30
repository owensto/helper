/* Career rules are shared by the browser and Node tests. No DOM or storage here. */
(function(scope){
 'use strict';
 const G=typeof module!=='undefined'&&module.exports?require('./game-engine.js'):scope.CastwardGame;
 const gear=[
  {id:'spinner',slot:'lure',name:'Silver spinner',cost:120,effect:'A faster response to a steady retrieve.',guide:'fishing-gear-you-already-own',stats:{attraction:1.2}},
  {id:'fly',slot:'lure',name:'Dusk fly',cost:180,effect:'A quiet surface lure. Rare fish respond sooner.',guide:'first-five-flies-to-tie',stats:{attraction:1.25,depth:.4}},
  {id:'jig',slot:'lure',name:'Deepwater jig',cost:180,effect:'Reaches deep fish and bottom structure.',guide:'first-offshore-fishing-charter-checklist',stats:{depth:8,attraction:1.15}},
  {id:'rod',slot:'rod',name:'Reach / 240',cost:220,effect:'20% more cast distance. More control on a run.',guide:'fishing-gear-quality-tiers',stats:{cast:1.2,control:1.12}},
  {id:'line',slot:'line',name:'Rockguard braid',cost:160,effect:'30% less snag damage. A stronger line.',guide:'fishing-gear-you-already-own',stats:{snag:.7,strength:1.15}},
  {id:'reel',slot:'reel',name:'Current / 3000',cost:240,effect:'Smoother drag. 18% more line per turn.',guide:'fishing-gear-quality-tiers',stats:{reel:1.18,drag:.88}},
  {id:'waders',slot:'waders',name:'Quietstep waders',cost:140,effect:'Fish tolerate a faster lure near the bank.',guide:'fishing-waders-buying-guide',stats:{stealth:1.2}},
  {id:'kayak',slot:'boat',name:'Drift kayak',cost:280,effect:'Quiet approach and sonar on boat waters.',guide:'inshore-vs-offshore-fishing-charter',stats:{stealth:1.3,cast:1.1,sonar:1}},
  {id:'boat',slot:'boat',name:'Sounder skiff',cost:420,effect:'Sonar, longer casts, and 4 m of extra depth.',guide:'first-offshore-fishing-charter-checklist',stats:{cast:1.25,depth:4,sonar:1}}
 ];
 const aliases={'bonefish-group':'bonefish','permit-group':'permit','tarpon-group':'atlantic-tarpon','snook':'common-snook','brook-trout-group':'brook-trout','lake-trout-group':'lake-trout','giant-trevally-group':'giant-trevally'};
 const level=s=>Math.min(30,1+Math.floor(s.xp/180));
 const natural=(n,max=10000000)=>Number.isSafeInteger(n)&&n>=0?Math.min(n,max):0;
 const validDay=d=>typeof d==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(d)&&!Number.isNaN(Date.parse(d));
 function restore(raw,places=[]){
  const d=raw&&typeof raw==='object'?raw:{};
  const owned=Array.isArray(d.owned)?[...new Set(d.owned.filter(id=>gear.some(g=>g.id===id)))]:[];
  const equipped={};for(const g of gear)if(d.equipped?.[g.slot]===g.id&&owned.includes(g.id))equipped[g.slot]=g.id;
  const permits=Array.isArray(d.permits)?[...new Set(d.permits.filter(id=>places.some(p=>p.licence===id)))]:[];
  const objectives={};for(const p of places){const o=d.objectives?.[p.id];if(Array.isArray(o))objectives[p.id]=[0,1,2].map(i=>o[i]===true);}
  const records={};for(const s of G.species){const c=d.records?.[s.id];if(G.validCatch(c)&&c.id===s.id&&c.length>=s.min&&c.length<=s.max)records[s.id]={id:s.id,species:s.name,length:c.length,weight:c.weight,water:c.water};}
  const place=places.find(p=>p.id===d.place&&permits.includes(p.licence)&&p.level<=1+Math.floor(natural(d.xp)/180));
  return {version:2,xp:natural(d.xp),coins:d.coins===undefined?300:natural(d.coins),owned,equipped,permits,objectives,records,place:place?.id||null,total:natural(d.total),firstCastUsed:d.firstCastUsed===true||natural(d.total)>0,streak:natural(d.streak,3650),lastDay:validDay(d.lastDay)?d.lastDay:null,tutorial:d.tutorial===true,achievements:Array.isArray(d.achievements)?d.achievements.filter(x=>['first','traveller','collector','trophy','master'].includes(x)):[],daily:validDay(d.daily?.date)?{date:d.daily.date,count:natural(d.daily.count,3)}:{date:'',count:0},settings:{quality:['auto','low','medium','high'].includes(d.settings?.quality)?d.settings.quality:'auto',motion:d.settings?.motion===true}};
 }
 function targets(p){return p.speciesIds.map(id=>G.species.find(s=>s.id===(aliases[id]||id))).filter(Boolean);}
 function effects(s){const result={cast:1,control:1,strength:1,snag:1,reel:1,drag:1,stealth:1,depth:1.5,attraction:1,sonar:0};for(const g of gear.filter(g=>s.equipped[g.slot]===g.id)){if(g)for(const [k,v]of Object.entries(g.stats))result[k]=k==='depth'?(g.slot==='boat'?result[k]+v:v):k==='sonar'?v:result[k]*v;}return result;}
 function buy(s,id){const g=gear.find(g=>g.id===id);if(!g)return false;if(!s.owned.includes(id)){if(s.coins<g.cost)return false;s.coins-=g.cost;s.owned.push(id);}s.equipped[g.slot]=id;return true;}
 function travel(s,p){if(level(s)<p.level)return false;if(!s.permits.includes(p.licence)){if(s.coins<p.permit.coins)return false;s.coins-=p.permit.coins;s.permits.push(p.licence);}s.place=p.id;return true;}
 function visit(s,date){if(s.lastDay===date)return false;const yesterday=new Date(Date.parse(date)-86400000).toISOString().slice(0,10);s.streak=s.lastDay===yesterday?s.streak+1:1;s.lastDay=date;s.coins+=Math.min(70,20+s.streak*5);return true;}
 function land(s,p,entry,technique,date,challenge=false){
  const species=G.species.find(f=>f.id===entry.id);if(!species||!G.validCatch(entry))return {xp:0,coins:0};
  let xp=70,coins=70;s.total++;
  if(!s.records[entry.id]||entry.length>s.records[entry.id].length)s.records[entry.id]=entry;
  const trophy=entry.length>=Math.round(species.min+(species.max-species.min)*.7);
  if(p&&targets(p).some(f=>f.id===entry.id)){
   const o=s.objectives[p.id]||[false,false,false],done=[entry.id===targets(p)[0].id,trophy,technique];
   done.forEach((v,i)=>{if(v&&!o[i]){o[i]=true;xp+=60;coins+=55;}});s.objectives[p.id]=o;
  }
  if(challenge){if(s.daily.date!==date)s.daily={date,count:0};if(s.daily.count<3){s.daily.count++;if(s.daily.count===3){xp+=120;coins+=180;}}}
  const awards={first:s.total>=1,traveller:s.permits.length>=3,collector:Object.keys(s.records).length>=5,trophy,master:Object.values(s.objectives).filter(o=>o.every(Boolean)).length>=3};
  for(const [id,ok]of Object.entries(awards))if(ok&&!s.achievements.includes(id)){s.achievements.push(id);coins+=40;}
  s.xp+=xp;s.coins+=coins;return {xp,coins,trophy};
 }
 function firstCast(s){if(s.firstCastUsed)return false;s.firstCastUsed=true;return true;}
 function nextGoal(s,p){
  if(!s.total)return {text:'Land your first fish',action:'cast'};
  if(!p)return {text:'Choose your first expedition on the world map',action:'map'};
  const done=s.objectives[p.id]||[];
  if(!done[0])return {text:'Catch '+targets(p)[0].name+' at '+p.name,action:'cast'};
  if(!done[2])return {text:'Land a fish after 3 twitches or a clean jump bow',action:'cast'};
  if(!done[1])return {text:'Land a trophy at '+p.name,action:'cast'};
  return {text:'Choose a new water. Level '+level(s)+' is yours.',action:'map'};
 }
 function weekly(date,places){const week=Math.floor((Date.parse(date)-345600000)/604800000);return places[G.seed('week-'+week)%places.length];}
 // Quests: one short goal at a time. The first three come in a fixed order, then the order is random.
 const quests=[
  {id:'first',text:'Land your first fish',need:1,coins:40},
  {id:'row2',text:'Land 2 fish in a row',need:2,coins:60,row:true},
  {id:'kinds2',text:'Catch 2 different species',need:2,coins:70,kinds:true},
  {id:'row3',text:'Land 3 fish in a row',need:3,coins:90,row:true},
  {id:'kinds3',text:'Catch 3 different species',need:3,coins:90,kinds:true},
  {id:'fast2',text:'Land 2 fish with a fast strike',need:2,coins:80,on:e=>e.quick},
  {id:'clean2',text:'Land 2 fish with the bar out of the red',need:2,coins:80,on:e=>e.clean},
  {id:'smooth1',text:'Land a fish with a smooth reel',need:1,coins:80,on:e=>e.smooth},
  {id:'rare1',text:'Land a rare or legendary fish',need:1,coins:110,on:e=>e.rarity==='rare'||e.rarity==='legendary'},
  {id:'trophy1',text:'Land a trophy fish. Cast on a gold shadow.',need:1,coins:120,on:e=>e.trophy},
  {id:'low1',text:'Land a fish at dusk, night or dawn',need:1,coins:70,on:e=>e.low},
  {id:'new1',text:'Catch a species new to your Fish Log',need:1,coins:110,on:e=>e.isNew},
  {id:'five',text:'Land 5 fish',need:5,coins:90}
 ];
 const questOf=q=>quests.find(x=>x.id===q.id)||quests[0];
 function questPick(q,ctx={},rng=Math.random){
  const intro=['first','row2','kinds2'];let id=q.done<intro.length?intro[q.done]:null;
  if(id==='first'&&ctx.total>0){q.done=1;id=intro[1];}
  if(!id){const pool=quests.filter(x=>!intro.includes(x.id)&&x.id!==q.last&&x.id!==ctx.skip&&!(x.id==='new1'&&ctx.complete)&&!(x.req&&!ctx[x.req]));id=pool[Math.floor(rng()*pool.length)%pool.length].id;}
  q.id=id;q.n=0;q.ids=[];return q;
 }
 function questRestore(raw,ctx={},rng=Math.random){
  const d=raw&&typeof raw==='object'?raw:{},q={v:1,id:'',n:0,ids:[],done:natural(d.done,100000),last:typeof d.last==='string'?d.last:'',best:natural(d.best,100000)};
  const def=quests.find(x=>x.id===d.id);
  if(!def||(def.id==='new1'&&ctx.complete)||(def.req&&!ctx[def.req]))return questPick(q,ctx,rng);
  q.id=def.id;q.n=Math.min(def.need-1,natural(d.n));q.ids=Array.isArray(d.ids)?[...new Set(d.ids.filter(id=>def.depths?/^depth-[012]$/.test(id):G.species.some(s=>s.id===id)))].slice(0,def.need-1):[];if(def.kinds||def.depths)q.n=q.ids.length;return q;
 }
 // Change the quest. Free one time for each quest, then 30 coins.
 function questSwap(s,q,more,ctx={},rng=Math.random){const key=q.id+':'+q.done,free=more.swap!==key;if(!free){if(s.coins<30)return false;s.coins-=30;}more.swap='';const old=q.id;questPick(q,{...ctx,skip:old},rng);more.swap=q.id+':'+q.done;return true;}
 // e: {type:'land',id,rarity,trophy,quick,clean,smooth,low,isNew} or {type:'lose'}. Returns the finished quest, or null.
 function questEvent(q,e,ctx={},rng=Math.random){
  const def=questOf(q);
  if(e.type==='lose'){if(def.row)q.n=0;return null;}
  if(def.kinds){if(!q.ids.includes(e.id))q.ids.push(e.id);q.n=q.ids.length;}
  else if(def.depths){const k='depth-'+e.depth;if([0,1,2].includes(e.depth)&&!q.ids.includes(k))q.ids.push(k);q.n=q.ids.length;}
  else if(!def.on||def.on(e))q.n++;
  if(q.n<def.need)return null;
  q.done++;q.last=def.id;questPick(q,ctx,rng);return def;
 }
 // Extra coins and XP for one landed fish. The streak adds 10% for each fish in a row, up to 50%. base = the coins that land() paid. streak = fish landed in a row, this one included.
 function bonus(e,streak=1,base=0){
  const parts=[];let xp=0;
  if(e.rarity==='rare'){parts.push(['Rare fish',40]);xp+=30;}
  if(e.rarity==='legendary'){parts.push(['Legendary fish',140]);xp+=100;}
  if(e.trophy){parts.push(['Trophy size',60]);xp+=30;}
  if(e.quick)parts.push(['Fast strike',10]);
  if(e.smooth)parts.push(['Smooth reel',15]);
  if(e.clean)parts.push(['Clean fight',10]);
  if(e.net)parts.push(['Net at the first try',10]);
  const pct=streakPct(streak),sum=parts.reduce((n,p)=>n+p[1],0);
  if(pct)parts.push([streak+' in a row',Math.round((base+sum)*pct/100)]);
  return {parts,xp,coins:parts.reduce((n,p)=>n+p[1],0)};
 }
 const streakPct=n=>Math.min(5,Math.max(0,natural(n)-1))*10;
 // ---- Depth, supplies, workshop, stars, ranks, daily set (own save key in the browser) ----
 // Game rule, not a statement about the species: the hook depth where each fish bites most in this game.
 const depths=['Shallow','Mid','Deep'];
 const depthOf={'rainbow-trout':1,'brown-trout':2,'brook-trout':0,'arctic-grayling':0,'atlantic-salmon':1,'peacock-bass':1,'tigerfish':2,'taimen':2,
  'largemouth-bass':0,'yellow-perch':1,'smallmouth-bass':2,'northern-pike':1,'muskellunge':2,
  'walleye':1,'burbot':2,'lake-trout':2,'arctic-char':0,'lake-sturgeon':2,
  'bonefish':0,'red-drum':1,'common-snook':0,'permit':2,'atlantic-tarpon':0,'giant-trevally':2,'barramundi':1,
  'mahi-mahi':0,'yellowfin-tuna':1,'wahoo':1,'sailfish':0,'blue-marlin':2,'black-marlin':1,
  'snapper':1,'grouper':2,'barracuda':0};
 const depthWeight=(id,depth)=>[4,1,.25][Math.abs((depthOf[id]??1)-depth)];
 const lureDepth={fly:0,spinner:1,jig:2};
 const upgrades=[
  {id:'line',name:'Line',text:'The line takes 25% more strain for each level.',costs:[300,700,1500,3000]},
  {id:'reel',name:'Reel',text:'6% more line for each turn, for each level.',costs:[300,700,1500,3000]},
  {id:'hook',name:'Hooks',text:'More time to set the hook. A head shake loosens it slower.',costs:[300,700,1500,3000]}
 ];
 const supplies=[
  {id:'scent',name:'Bait scent',cost:90,add:5,max:15,text:'For 5 casts fish come sooner and more rare fish bite.'},
  {id:'leader',name:'Shock leader',cost:140,add:1,max:3,text:'Saves the line one time when it would break.'}
 ];
 const setups=[
  {id:'light',name:'Light line',text:'Fish come sooner and more rare fish bite. The line wears 40% faster.',level:8},
  {id:'mid',name:'Balanced line',text:'No change.',level:1},
  {id:'heavy',name:'Heavy line',text:'The line wears 35% slower. Fish come slower and fewer rare fish bite.',level:8}
 ];
 const knots=[
  {id:'palomar',name:'Palomar 95%',strength:1.12,hookup:.08,action:1,stealth:1,detail:'95% knot retention and reliable hooksets under heavy drag.'},
  {id:'fg',name:'FG Slim Leader',strength:1.06,hookup:.05,action:1.12,stealth:1.15,detail:'Ultra-slim braid-to-fluoro join; boosts cast stealth and glide.'},
  {id:'loop',name:'Non-Slip Loop',strength:.95,hookup:.12,action:1.24,stealth:1.05,detail:'Free-swinging lure action (+24% attraction) and fast hook-up.'}
 ];
 const dragPresets=[
  {id:'safe22',name:'Safe 22% Drag',wear:1.28,reel:.96,tension:.88,detail:'Protects light line against red-zone wear at steady reel speed.'},
  {id:'strike30',name:'Strike 30% Drag',wear:.82,reel:1.22,tension:1.15,detail:'Turns big fish 22% faster with steeper red-zone line strain.'}
 ];
 function rigEffects(more){
  const k=knots.find(x=>x.id===more?.knot)||knots[0],d=dragPresets.find(x=>x.id===more?.drag)||dragPresets[0];
  return {knot:k,drag:d,strength:k.strength,hookup:k.hookup,action:k.action,stealth:k.stealth,wear:Math.round(d.wear*k.strength*100)/100,reel:d.reel,tension:d.tension};
 }
 function recordBoss(s,more,bossId){
  const boss=Array.isArray(G.bosses)?G.bosses.find(b=>b.id===bossId):null;
  if(!boss)return {first:false,coins:0,boss:null};
  if(!Array.isArray(more.bosses))more.bosses=[];
  const first=!more.bosses.includes(boss.id);
  if(first)more.bosses.push(boss.id);
  const coins=first?boss.coinBonus:Math.round(boss.coinBonus*.4);
  s.coins+=coins;return {first,coins,boss};
 }
 const cupRounds=[
  {id:'qualifier',stage:1,name:'River Qualifier',water:'river',casts:5,advanceTop:3,medal:'bronze',medalName:'Bronze Qualifier Medal',purse:[160,100,60]},
  {id:'semifinal',stage:2,name:'Flats Semi-Final',water:'flats',casts:5,advanceTop:2,medal:'silver',medalName:'Silver Semi-Final Medal',purse:[280,170,90]},
  {id:'championship',stage:3,name:'Offshore Championship',water:'offshore',casts:5,advanceTop:1,medal:'gold',medalName:'Gold Angler Cup Trophy',purse:[550,320,180]}
 ];
 const cupRivals=[
  {id:'elena',name:'Capt. Elena Vance',skill:.88},
  {id:'ray',name:'Mako Ray Sato',skill:.78},
  {id:'cole',name:'Tidewalker Cole',skill:.68},
  {id:'tess',name:'Braidmaster Tess',skill:.58}
 ];
 function cupCreate(date='2026-12-30',seedExtra=0){
  const rng=G.random(G.seed('angler-cup-'+date+'-'+seedExtra));
  const rivals=cupRivals.map(r=>{
   const rounds=cupRounds.map(rd=>{
    const pool=G.species.filter(s=>s.water===rd.water);
    const casts=[];
    for(let i=0;i<rd.casts;i++){
     if(rng()>.78+r.skill*.14){casts.push({weight:0,species:'Missed'});continue;}
     const sp=G.choose(rd.water,r.skill*.6,'spinner',rng)||pool[0];
     const spec=G.specimen(sp,rng,r.skill*.35);
     casts.push({weight:Math.round(spec.weight*100)/100,species:sp.name});
    }
    return casts;
   });
   return {id:r.id,name:r.name,skill:r.skill,rounds};
  });
  return {active:true,date,round:0,cast:0,playerCasts:[],playerBag:0,totalBag:0,rivals,history:[],finished:false,champion:false,lastRound:null};
 }
 function cupStandings(cup,roundIdx=cup.round,castsCount=cup.cast){
  const rd=cupRounds[roundIdx]||cupRounds[0];
  const rows=[{id:'player',name:'You',isPlayer:true,bag:Math.round(cup.playerBag*100)/100,catches:cup.playerCasts.filter(c=>c.weight>0).length}];
  for(const r of cup.rivals){
   const slice=(r.rounds[roundIdx]||[]).slice(0,castsCount);
   const bag=Math.round(slice.reduce((a,c)=>a+c.weight,0)*100)/100;
   rows.push({id:r.id,name:r.name,isPlayer:false,bag,catches:slice.filter(c=>c.weight>0).length,last:slice[slice.length-1]||null});
  }
  rows.sort((a,b)=>b.bag-a.bag||(a.isPlayer?-1:b.isPlayer?1:0));
  const playerRank=rows.findIndex(x=>x.isPlayer)+1;
  return {round:rd,castsDone:castsCount,list:rows,playerRank};
 }
 function cupRecordCast(cup,weightKg=0,speciesName=''){
  const rd=cupRounds[cup.round];
  if(!cup||cup.finished||!rd||cup.cast>=rd.casts)return {...cupStandings(cup),roundComplete:true};
  const w=typeof weightKg==='number'&&Number.isFinite(weightKg)&&weightKg>0?Math.round(weightKg*100)/100:0;
  cup.cast++;cup.playerBag=Math.round((cup.playerBag+w)*100)/100;cup.totalBag=Math.round((cup.totalBag+w)*100)/100;
  cup.playerCasts.push({cast:cup.cast,weight:w,species:w>0?(speciesName||'Catch'):'Missed'});
  return {...cupStandings(cup),roundComplete:cup.cast>=rd.casts};
 }
 function cupResolveRound(s,more,cup){
  const rd=cupRounds[cup.round],st=cupStandings(cup,cup.round,rd.casts),rank=st.playerRank;
  const purse=rd.purse[rank-1]||25;
  const passed=rank<=rd.advanceTop,hasNext=cup.round<cupRounds.length-1,advanced=passed&&hasNext,champion=passed&&!hasNext;
  let medalEarned=null;
  if(passed||rank<=3){
   if(!more.cups)more.cups={wins:0,medals:[],bestBag:0};
   if(passed&&!more.cups.medals.includes(rd.medal))more.cups.medals.push(rd.medal);
   medalEarned=passed?rd.medalName:null;
  }
  if(!more.cups)more.cups={wins:0,medals:[],bestBag:0};
  if(champion)more.cups.wins++;
  if(cup.totalBag>more.cups.bestBag)more.cups.bestBag=Math.round(cup.totalBag*100)/100;
  s.coins+=purse;
  const summary={stage:rd.stage,roundId:rd.id,roundName:rd.name,water:rd.water,rank,playerBag:cup.playerBag,totalBag:cup.totalBag,purse,passed,advanced,champion,medalEarned,nextRound:advanced?cupRounds[cup.round+1]:null,standings:st.list};
  cup.history.push(summary);cup.lastRound=summary;
  if(advanced){cup.round++;cup.cast=0;cup.playerBag=0;cup.playerCasts=[];}
  else{cup.finished=true;cup.active=false;cup.champion=champion;}
  return summary;
 }
 const unlocks={depth:3,session:4,workshop:5,setup:8};
 const waterIds=()=>Object.keys(G.waters);
 function moreRestore(raw){
  const d=raw&&typeof raw==='object'?raw:{},up={},stars={};
  for(const u of upgrades)up[u.id]=natural(d.up?.[u.id],u.costs.length);
  for(const w of waterIds())stars[w]=natural(d.stars?.[w],3);
  const dd=d.daily&&typeof d.daily==='object'?d.daily:{};
  const cp=d.cups&&typeof d.cups==='object'?d.cups:{};
  return {v:1,depth:[0,1,2].includes(d.depth)?d.depth:1,setup:setups.some(x=>x.id===d.setup)?d.setup:'mid',up,scent:natural(d.scent,15),leader:natural(d.leader,3),stars,starsSeeded:d.starsSeeded===true,
   best:typeof d.best==='number'&&Number.isFinite(d.best)&&d.best>0?Math.min(d.best,100000):0,sessions:natural(d.sessions),swap:typeof d.swap==='string'?d.swap.slice(0,40):'',rank:typeof d.rank==='string'?d.rank.slice(0,40):'',
   daily:{date:validDay(dd.date)?dd.date:'',n:[0,1].map(i=>natural(dd.n?.[i],9)),ids:[0,1].map(i=>Array.isArray(dd.ids?.[i])?dd.ids[i].filter(x=>typeof x==='string').slice(0,9):[]),paid:[0,1].map(i=>dd.paid?.[i]===true),bonus:dd.bonus===true},
   knot:knots.some(x=>x.id===d.knot)?d.knot:'palomar',drag:dragPresets.some(x=>x.id===d.drag)?d.drag:'safe22',
   bosses:Array.isArray(d.bosses)?[...new Set(d.bosses.filter(id=>Array.isArray(G.bosses)&&G.bosses.some(b=>b.id===id)))]:[],
   cups:{wins:natural(cp.wins,10000),medals:Array.isArray(cp.medals)?[...new Set(cp.medals.filter(m=>['bronze','silver','gold'].includes(m)))]:[],bestBag:typeof cp.bestBag==='number'&&Number.isFinite(cp.bestBag)&&cp.bestBag>0?Math.min(cp.bestBag,100000):0}};
 }
 function upgrade(s,more,id){const u=upgrades.find(x=>x.id===id);if(!u)return false;const lv=more.up[id],cost=u.costs[lv];if(cost===undefined||s.coins<cost)return false;s.coins-=cost;more.up[id]=lv+1;return true;}
 function supply(s,more,id){const x=supplies.find(x=>x.id===id);if(!x||s.coins<x.cost||more[id]+x.add>x.max)return false;s.coins-=x.cost;more[id]+=x.add;return true;}
 // What the workshop, the line setup and the scent change in play.
 function tune(more){
  const light=more.setup==='light',heavy=more.setup==='heavy';
  return {wear:(1+.25*more.up.line)*(light?1/1.4:heavy?1/.65:1),reel:1+.06*more.up.reel,strike:1+.1*more.up.hook,shake:.75+.12*more.up.hook,attract:(light?1.25:heavy?.8:1)*(more.scent>0?1.8:1),tier:(light?.04:heavy?-.04:0)+(more.scent>0?.08:0)};
 }
 const trophyAt=s=>Math.round(s.min+(s.max-s.min)*.7);
 // Stars for one water: 1 = half of its species, 2 = all species, 3 = a trophy-size catch of each species.
 const starPay=[0,100,300,800];
 function waterStars(water,collected,book){
  const list=G.species.filter(s=>s.water===water),got=list.filter(s=>collected[s.id]).length,big=list.filter(s=>Math.max(book?.[s.id]?.l||0,collected[s.id]?.length||0)>=trophyAt(s)).length;
  return {all:list.length,got,big,stars:big===list.length?3:got===list.length?2:got>=Math.ceil(list.length/2)?1:0};
 }
 function starsClaim(s,more,water,collected,book){const st=waterStars(water,collected,book);let coins=0;for(let i=more.stars[water]+1;i<=st.stars;i++)coins+=starPay[i];if(st.stars>more.stars[water])more.stars[water]=st.stars;s.coins+=coins;return {...st,coins};}
 // Rank points: 1 for each species in the Fish Log and 3 for each star. 88 in total.
 const ranks=[[0,'Bank Angler'],[4,'Weekend Angler'],[10,'Steady Hand'],[20,'Water Reader'],[34,'Guide'],[52,'Master Angler'],[76,'Legend']];
 const rankPoints=(collected,book)=>Object.keys(collected).length+3*waterIds().reduce((n,w)=>n+waterStars(w,collected,book).stars,0);
 function rank(pts){let i=0;while(i+1<ranks.length&&ranks[i+1][0]<=pts)i++;return {name:ranks[i][1],points:pts,next:ranks[i+1]?{points:ranks[i+1][0],name:ranks[i+1][1]}:null};}
 // XP comes slower at a higher level. The level of a saved game does not change.
 const xpScale=lv=>1/(1+.2*(Math.max(1,lv)-1));
 // Two more quests for each day, next to the daily water. The date sets them. All three done pays a bonus.
 const dailyPool=[
  {id:'d-kinds',text:'Land 3 different species',need:3,kinds:true},
  {id:'d-rare',text:'Land a rare or legendary fish',need:1,on:e=>e.rarity!=='common'},
  {id:'d-smooth',text:'Land 2 fish with a smooth reel',need:2,on:e=>e.smooth},
  {id:'d-row',text:'Land 3 fish in a row',need:3,row:true},
  {id:'d-fast',text:'Land 3 fish with a fast strike',need:3,on:e=>e.quick},
  {id:'d-trophy',text:'Land a trophy fish',need:1,on:e=>e.trophy},
  {id:'d-shallow',text:'Land 2 fish with a shallow hook',need:2,depth:true,on:e=>e.depth===0},
  {id:'d-deep',text:'Land 2 fish with a deep hook',need:2,depth:true,on:e=>e.depth===2}
 ];
 const dailyCoins=60,dailyBonus=200;
 function dailySet(date,ctx={}){const pool=dailyPool.filter(x=>!x.depth||ctx.depth),n=G.seed('set-'+date),a=n%pool.length;let b=(n>>>8)%(pool.length-1);if(b>=a)b++;return [pool[a],pool[b]];}
 // Returns the coins paid now. waterDone = the three fish on the daily water are landed.
 function dailyEvent(s,more,date,e,waterDone,ctx={}){
  const d=more.daily;if(d.date!==date){d.date=date;d.n=[0,0];d.ids=[[],[]];d.paid=[false,false];d.bonus=false;}
  const set=dailySet(date,ctx);let coins=0;const done=[];
  set.forEach((q,i)=>{if(d.paid[i])return;
   if(e.type==='lose'){if(q.row)d.n[i]=0;return;}
   if(q.kinds){if(!d.ids[i].includes(e.id))d.ids[i].push(e.id);d.n[i]=d.ids[i].length;}else if(q.row||q.on(e))d.n[i]++;
   if(d.n[i]>=q.need){d.n[i]=q.need;d.paid[i]=true;coins+=dailyCoins;done.push(q);}});
  let bonus=false;if(!d.bonus&&waterDone&&d.paid[0]&&d.paid[1]){d.bonus=bonus=true;coins+=dailyBonus;}
  s.coins+=coins;return {coins,done,bonus,set};
 }
 // A timed session: coins for each fish, and more for a new best weight.
 function sessionEnd(s,more,weight,n){const best=n>0&&weight>more.best,coins=n*15+(best?150:0);if(best)more.best=Math.round(weight*100)/100;more.sessions++;s.coins+=coins;return {coins,best};}
 quests.push({id:'depths3',text:'Land a fish at each hook depth',need:3,coins:100,depths:true,req:'depth'},{id:'net1',text:'Net a trophy fish at the first try',need:1,coins:120,on:e=>e.net});
 const api={gear,level,firstCast,nextGoal,restore,targets,effects,buy,travel,visit,land,weekly,quests,questOf,questPick,questRestore,questEvent,bonus,streakPct,
  depths,depthOf,depthWeight,lureDepth,upgrades,supplies,setups,unlocks,moreRestore,upgrade,supply,tune,trophyAt,starPay,waterStars,starsClaim,ranks,rank,rankPoints,xpScale,dailyPool,dailySet,dailyEvent,dailyCoins,dailyBonus,sessionEnd,questSwap,
  knots,dragPresets,rigEffects,recordBoss,cupRounds,cupRivals,cupCreate,cupStandings,cupRecordCast,cupResolveRound};
 if(typeof module!=='undefined'&&module.exports)module.exports=api;else scope.CastwardCareer=api;
})(typeof globalThis!=='undefined'?globalThis:this);
