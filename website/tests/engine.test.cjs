const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const E=require('../public/assets/engine.js');
const D=JSON.parse(fs.readFileSync(path.join(__dirname,'../src/data.json'),'utf8'));

// Execute the shipped app without the planner engine, as on most tool pages.
function emailCaptureHarness({valid=true,honeypot='',preview=false,fetchImpl=async()=>({ok:true})}={}){
  const handlers={},requests=[],timers=new Map(),attrs={};
  const email={value:' angler@example.test ',readOnly:false};
  const fields={disabled:true},button={disabled:false,textContent:'Email Me the Solunar Bite & Rig Cheat Sheet'},status={textContent:''};
  const form={
    elements:{email,company_fax:{value:honeypot},latitude:{value:'28.12345'},calculator:{value:'private-value'}},
    querySelector:s=>s==='fieldset'?fields:s==='button[type="submit"]'?button:status,
    addEventListener:(name,fn)=>{handlers[name]=fn;},
    reportValidity:()=>valid,
    setAttribute:(name,value)=>{attrs[name]=value;},
    removeAttribute:name=>{delete attrs[name];},
    reset:()=>{email.value='';}
  };
  const location={pathname:'/tools/best-fishing-times/',search:'?lat=28.12345&lng=-81.54321&calculator=private-value',hash:'#private-plan'};
  const document={readyState:'complete',querySelectorAll:s=>s==='[data-email-capture]'?[form]:[],querySelector:()=>null,addEventListener:()=>{}};
  require('node:vm').runInNewContext(fs.readFileSync(path.join(__dirname,'../public/assets/app.js'),'utf8'),{
    document,window:{location,ATLAS_PREVIEW:preview},AbortController,
    fetch:async(url,options)=>{requests.push({url,options});return fetchImpl(url,options);},
    setTimeout:(fn,ms)=>{timers.set(1,{fn,ms});return 1;},clearTimeout:id=>timers.delete(id)
  });
  return {email,fields,button,status,requests,timers,attrs,submit:()=>handlers.submit({preventDefault(){}})};
}

test('email capture sends only the approved fields and omits credentials and referrer',async()=>{
  const h=emailCaptureHarness();
  assert.equal(h.fields.disabled,false);
  await h.submit();
  assert.equal(h.requests.length,1);
  const {url,options}=h.requests[0];
  assert.equal(url,'https://mediaatl.as/clicks/api/subscribe');
  assert.equal(options.method,'POST');
  assert.equal(options.credentials,'omit');
  assert.equal(options.referrerPolicy,'no-referrer');
  assert.equal(options.headers['Content-Type'],'application/json');
  assert.deepEqual(JSON.parse(options.body),{site:'castward.app',email:'angler@example.test',lead_magnet:'solunar-bite-rig-cheat-sheet',page_path:'/tools/best-fishing-times/',traffic_source:'website',consent_version:'v1',company_fax:''});
  assert.match(h.status.textContent,/accepted/);
  assert.equal(h.email.value,'');
  assert.equal(h.timers.size,0);
});

for(const [name,settings] of [['invalid email',{valid:false}],['honeypot',{honeypot:'spam'}],['offline preview',{preview:true}]]){
  test(`email capture blocks ${name} without a network request`,async()=>{
    const h=emailCaptureHarness(settings);
    await h.submit();
    assert.equal(h.requests.length,0);
    assert.equal(h.button.disabled,false);
    if(settings.preview)assert.equal(h.fields.disabled,true);
  });
}

test('email capture blocks duplicate requests and restores the controls',async()=>{
  let resolve;
  const h=emailCaptureHarness({fetchImpl:()=>new Promise(r=>{resolve=r;})});
  const first=h.submit();
  assert.equal(h.button.disabled,true);
  assert.equal(h.email.readOnly,true);
  assert.equal(h.attrs['aria-busy'],'true');
  await h.submit();
  assert.equal(h.requests.length,1);
  resolve({ok:true});
  await first;
  assert.equal(h.button.disabled,false);
  assert.equal(h.email.readOnly,false);
  assert.equal(h.attrs['aria-busy'],undefined);
});

for(const [name,failure] of [['HTTP error',async()=>({ok:false})],['network error',async()=>{throw new Error('Network failed');}]]){
  test(`email capture preserves the email after ${name} and permits retry`,async()=>{
    let attempts=0;
    const h=emailCaptureHarness({fetchImpl:()=>++attempts===1?failure():Promise.resolve({ok:true})});
    await h.submit();
    assert.match(h.status.textContent,/try again/);
    assert.equal(h.email.value,'angler@example.test');
    assert.equal(h.button.disabled,false);
    assert.equal(h.timers.size,0);
    await h.submit();
    assert.equal(h.requests.length,2);
    assert.match(h.status.textContent,/accepted/);
  });
}

test('email capture times out stalled requests and permits retry',async()=>{
  let attempts=0;
  const h=emailCaptureHarness({fetchImpl:(_url,{signal})=>++attempts===1?new Promise((_resolve,reject)=>signal.addEventListener('abort',()=>reject(new Error('Timeout')))):Promise.resolve({ok:true})});
  const first=h.submit();
  assert.equal(h.timers.get(1).ms,15000);
  h.timers.get(1).fn();
  await first;
  assert.match(h.status.textContent,/try again/);
  assert.equal(h.button.disabled,false);
  assert.equal(h.email.readOnly,false);
  assert.equal(h.timers.size,0);
  await h.submit();
  assert.match(h.status.textContent,/accepted/);
});

test('tool share bar supports navigator.share, clipboard fallback, Reddit/X open, and clean citations',async()=>{
  const shareCalls=[],copied=[],opened=[];
  let clickHandler=null;
  const status={textContent:''};
  const bar={
    dataset:{shareTitle:'Fishing Calendar 2026–2027: Lunar Moon Phases & Tides',shareUrl:'https://castward.app/tools/fishing-calendar/'},
    querySelector:s=>s==='.cw-share-status'?status:null,
    addEventListener:(name,fn)=>{if(name==='click')clickHandler=fn;}
  };
  const document={
    readyState:'complete',
    title:'Fishing Calendar 2026–2027: Lunar Moon Phases & Tides | Castward',
    querySelectorAll:s=>s==='[data-cw-share-bar]'?[bar]:[],
    querySelector:()=>null,
    addEventListener:()=>{}
  };
  const location={href:'https://castward.app/tools/fishing-calendar/?m=2027-01',pathname:'/tools/fishing-calendar/'};
  const nav={
    share:async data=>{shareCalls.push(data);},
    clipboard:{writeText:async text=>{copied.push(text);}}
  };
  require('node:vm').runInNewContext(fs.readFileSync(path.join(__dirname,'../public/assets/app.js'),'utf8'),{
    document,
    window:{location,open:(url,target,feats)=>opened.push({url,target,feats})},
    navigator:nav,
    setTimeout:()=>{},
    clearTimeout:()=>{}
  });
  const mkBtn=(kind,label)=>({dataset:{cwShare:kind},textContent:label,closest:s=>s==='[data-cw-share]'?btn:null});
  let btn=mkBtn('link','Share result / Copy link');
  clickHandler({target:btn});
  await Promise.resolve();
  assert.equal(shareCalls.length,1);
  assert.equal(shareCalls[0].url,'https://castward.app/tools/fishing-calendar/?m=2027-01');

  nav.share=undefined;
  btn=mkBtn('link','Share result / Copy link');
  clickHandler({target:btn});
  await Promise.resolve();
  assert.equal(copied[0],'https://castward.app/tools/fishing-calendar/?m=2027-01');

  btn=mkBtn('reddit','Share on Reddit');
  clickHandler({target:btn});
  assert.match(opened[0].url,/^https:\/\/www\.reddit\.com\/submit\?url=/);
  assert.equal(opened[0].feats,'noopener,noreferrer');

  btn=mkBtn('x','Share on X');
  clickHandler({target:btn});
  assert.match(opened[1].url,/^https:\/\/x\.com\/intent\/tweet\?text=/);

  btn=mkBtn('cite','Copy citation');
  clickHandler({target:btn});
  await Promise.resolve();
  assert.match(copied[1],/Castward\. "Fishing Calendar 2026–2027: Lunar Moon Phases & Tides\." Castward Fishing Reference, \d{4}, https:\/\/castward\.app\/tools\/fishing-calendar\/\./);
  assert.doesNotMatch(copied[1],/editorial|representative|research pending|not verified|image notes|the customer/i);
});

test('unknown destination and incompatible style are normalized',()=>{const p=E.normalize({destination:'not-real',style:'flats'},D);assert.equal(p.destination,'yakutat');assert.equal(p.style,'river');});
test('date is checked for actual calendar validity',()=>{assert.equal(E.normalize({date:'2026-02-30'},D).date,'');assert.equal(E.normalize({date:'2028-02-29'},D).date,'2028-02-29');assert.equal(E.normalize({date:'<script>'},D).date,'');});
test('trip length and party size are bounded',()=>{const p=E.normalize({days:999,party:-4},D);assert.equal(p.days,30);assert.equal(p.party,1);assert.equal(E.normalize({days:'NaN'},D).days,7);});
test('unknown gear and unsupported states are discarded',()=>{const p=E.normalize({statuses:{shell:'owned',fake:'provided',rod:'paid'},packed:{fake:true,shell:true}},D);assert.deepEqual(p.statuses,{shell:'owned'});assert.deepEqual(p.packed,{shell:true});});
test('river trips have conditional wading gear, boats do not',()=>{const river=E.requirements({destination:'yakutat',style:'river'},D);const boat=E.requirements({destination:'yakutat',style:'boat'},D);assert(river.some(x=>x.id==='waders'));assert(!boat.some(x=>x.id==='waders'));assert(boat.some(x=>x.id==='boatshoes'));});
test('tropical plan excludes default insulating system',()=>{const g=E.requirements({destination:'florida-keys',style:'flats'},D);assert(g.some(x=>x.id==='sunshirt'));assert(!g.some(x=>x.id==='base'));assert(!g.some(x=>x.id==='beanie'));});
test('duration and laundry change clothing quantities, per angler',()=>{const find=(p,id)=>E.requirements(p,D).find(g=>g.id===id).quantity;assert.equal(find({destination:'yakutat',days:7,laundry:false},'socks'),8);assert.equal(find({destination:'yakutat',days:7,laundry:true},'socks'),3);assert.equal(find({destination:'yakutat',days:1},'socks'),2);});
test('owned and confirmed provisions are removed from shopping needs',()=>{const before=E.summarize(E.requirements({},D));const after=E.summarize(E.requirements({statuses:{shell:'owned',bottle:'provided'}},D));assert.equal(after.covered,2);assert.equal(after.toShop,before.toShop-2);});
test('packing an item removes it from purchase count without asserting suitability',()=>{const before=E.summarize(E.requirements({},D));const after=E.summarize(E.requirements({packed:{shell:true,rod:true}},D));assert.equal(after.toShop,before.toShop-1);assert.equal(after.toConfirm,before.toConfirm);assert.equal(after.packed,2);});
test('essentials filtering does not erase extra-item status',()=>{const p=E.normalize({essentialOnly:true,statuses:{powerbank:'owned'}},D);assert(!E.requirements(p,D).some(x=>x.id==='powerbank'));assert(E.requirements({...p,essentialOnly:false},D).some(x=>x.id==='powerbank'&&x.status==='owned'));});
test('technical items never fabricate a retail recommendation',()=>{assert.equal(E.shoppingUrl(D.gear.find(g=>g.id==='rod'),'test-20'),null);});
test('shopping URL is untagged by default and configurable',()=>{const item=D.gear.find(g=>g.id==='shell');const plain=new URL(E.shoppingUrl(item));const tagged=new URL(E.shoppingUrl(item,'example-20'));assert.equal(plain.hostname,'www.amazon.com');assert(!plain.searchParams.has('tag'));assert.equal(tagged.searchParams.get('tag'),'example-20');assert.equal(tagged.searchParams.get('k'),item.query);assert(!new URL(E.shoppingUrl(item,'<script>')).searchParams.has('tag'));});
test('attribution is allowlisted, bounded and sanitized',()=>{const a=E.attribution(new URLSearchParams('utm_source=%3Cscript%3E&email=person@example.com&utm_campaign='+('a'.repeat(500))));assert.equal(a.utm_source,'script');assert(!('email'in a));assert.equal(a.utm_campaign.length,120);});
test('source data is consistent',()=>{const ids=new Set(D.destinations.map(d=>d.id));for(const s of D.species)assert(ids.has(s.destination));for(const d of D.destinations){assert(d.styles.includes(d.defaultStyle));for(const k of d.sourceIds)assert(D.sources[k]);assert(new URL(d.operator.url).protocol==='https:');}});
