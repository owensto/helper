(function(){
  'use strict';
  var STORAGE_KEY = 'castward.uscg-checklist.v1';

  function loadChecks(){
    try{ return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}') || {}; }catch(e){ return {}; }
  }
  function saveChecks(obj){
    try{ localStorage.setItem(STORAGE_KEY, JSON.stringify(obj)); }catch(e){}
  }

  function buildItems(len, water, fuel, year){
    var items = [];
    items.push({
      id: 'pfd-wearable',
      cat: 'Life Jackets (33 CFR 175.15)',
      req: '1 USCG-approved wearable PFD per person on board',
      detail: 'Must be serviceable, readily accessible, and properly sized for each person. Under federal law, children under 13 must wear a USCG-approved life jacket underway unless below deck or inside an enclosed cabin (state rules may be stricter).'
    });
    if(len !== 'under16' && fuel !== 'paddle'){
      items.push({
        id: 'pfd-throwable',
        cat: 'Throwable PFD (33 CFR 175.15)',
        req: 'At least 1 USCG-approved throwable device (Type IV)',
        detail: 'Required on all recreational boats 16 feet and longer (except canoes and kayaks). Must be immediately available—not stowed under gear.'
      });
    } else if(fuel === 'paddle'){
      items.push({
        id: 'pfd-throwable-paddle',
        cat: 'Throwable PFD Exemption',
        req: 'Throwable PFD not federally required on canoes and kayaks',
        detail: 'Canoes and kayaks are exempt from the 16-foot Type IV throwable carriage rule under federal requirements, though a wearable PFD for every paddler is still mandatory.'
      });
    }

    if(fuel === 'paddle'){
      items.push({
        id: 'fire-none',
        cat: 'Fire Extinguishers (33 CFR 175 Subpart E)',
        req: 'Not required (manually propelled vessel with no fuel system)',
        detail: 'Federal marine fire-extinguisher rules apply to motorized vessels with permanently installed fuel tanks or enclosed compartments that can trap fuel vapors.'
      });
    } else if(fuel === 'open-outboard' && (len === 'under16' || len === '16to26')){
      items.push({
        id: 'fire-exempt',
        cat: 'Fire Extinguishers (33 CFR 175.320)',
        req: 'Exempt ONLY if <26 ft open outboard with portable tank and zero enclosed fume-trapping spaces',
        detail: 'If your boat has a built-in fuel tank, closed stowage compartments, unsealed double bottom, or closed compartments under seats where portable tanks can be stored, you must carry at least one 5-B marine USCG-approved extinguisher.'
      });
    } else {
      var ratingNote = year === '2018plus'
        ? 'Model year 2018+ boats must carry UL-rated 5-B or 20-B marine extinguishers (disposable units expire 12 years from stamped manufacture date).'
        : 'Model year 1953–2017 boats may carry serviceable B-I/B-II or 5-B/20-B marine extinguishers; replace expired or unserviceable units with 5-B or 20-B.';
      var countText = 'At least 1 hand-portable 5-B marine extinguisher (0 if approved fixed machinery-space system installed)';
      if(len === '26to40'){
        countText = 'At least 2 hand-portable 5-B extinguishers OR 1 20-B extinguisher (1 5-B if fixed system installed)';
      } else if(len === '40to65'){
        countText = 'At least 3 hand-portable 5-B extinguishers OR 1 20-B + 1 5-B (2 5-B or 1 20-B if fixed system installed)';
      }
      items.push({
        id: 'fire-req',
        cat: 'Fire Extinguishers (33 CFR 175.320)',
        req: countText,
        detail: ratingNote + ' Inspect pressure gauge, tamper seal, nozzle, and 12-year manufacture stamp before launching.'
      });
    }

    if(water === 'coastal'){
      if(len === 'under16' || fuel === 'paddle'){
        items.push({
          id: 'vds-night',
          cat: 'Visual Distress Signals (33 CFR 175.101–140)',
          req: 'Night VDS required between sunset and sunrise (day signals exempt)',
          detail: 'On U.S. coastal waters, Great Lakes, territorial seas, and connected waterways >=2 nautical miles wide, vessels under 16 ft and manually propelled boats need USCG-approved night signals (e.g., 3 night/day-night flares within 42 months of manufacture, or 1 USCG electric SOS light) when out after dark.'
        });
      } else {
        items.push({
          id: 'vds-day-night',
          cat: 'Visual Distress Signals (33 CFR 175.101–140)',
          req: 'USCG-approved day AND night VDS required',
          detail: 'Carry either 3 unexpired pyrotechnic day/night flares (42-month expiration from manufacture date) OR non-pyrotechnic equivalents (1 orange distress flag for day + 1 USCG electric SOS distress light for night).'
        });
      }
    } else {
      items.push({
        id: 'vds-inland',
        cat: 'Visual Distress Signals (Inland Waters)',
        req: 'Federal coastal VDS carriage not required on enclosed inland lakes/rivers (<2 nm wide)',
        detail: 'Check your state boating agency for local signaling requirements; the USCG still recommends carrying signaling gear on all waters.'
      });
    }

    if(fuel !== 'paddle' && (len === 'under16' || len === '16to26')){
      items.push({
        id: 'ecos-req',
        cat: 'Engine Cut-Off Switch (46 U.S.C. 4312)',
        req: 'If an ECOS is installed, wear the lanyard or wireless link when on plane or above displacement speed',
        detail: 'Federal law (effective April 1, 2021) requires operators of covered powerboats <26 ft with >=3 HP to use an installed ECOS link whenever operating on plane or above displacement speed (exempt while docking, idling, or inside an enclosed helm).'
      });
    }

    items.push({
      id: 'sound-req',
      cat: 'Sound-Producing Device (33 CFR 83 Subpart D)',
      req: len === '40to65' ? 'Whistle audible to 0.5 nm (vessels 12 m / 39.4 ft and longer; a bell is required only from 20 m / 65.6 ft)' : 'Efficient sound-producing device (marine whistle or air horn)',
      detail: 'Navigation Rules require sound signals for meeting, crossing, overtaking, anchored, and restricted-visibility situations.'
    });

    items.push({
      id: 'nav-lights',
      cat: 'Navigation Lights (33 CFR 83 Subpart C)',
      req: 'Working USCG-compliant navigation lights from sunset to sunrise and in restricted visibility',
      detail: 'Verify red/green sidelights and white all-round/stern light before dawn departures, evening returns, or fog.'
    });

    if(len === '26to40' || len === '40to65'){
      items.push({
        id: 'oil-placard',
        cat: 'Pollution Placards (33 CFR 151 / 155)',
        req: '5 x 8 in "Discharge of Oil Prohibited" placard in machinery space or bilge station plus a 5 x 8 in MARPOL garbage placard',
        detail: 'Federal rules require vessels 26 feet and longer with machinery spaces to post a durable 5 x 8 inch oil-discharge placard; all boats 26 feet and longer also post a 5 x 8 inch garbage-discharge placard.'
      });
    }
    return items;
  }

  function init(){
    var selLen = document.getElementById('bs-len');
    var selWater = document.getElementById('bs-water');
    var selFuel = document.getElementById('bs-fuel');
    var selYear = document.getElementById('bs-year');
    var listEl = document.getElementById('bs-list');
    var sumEl = document.getElementById('bs-summary');
    var printBtn = document.getElementById('bs-print');
    var resetBtn = document.getElementById('bs-reset');
    if(!selLen || !selWater || !selFuel || !selYear || !listEl) return;

    function render(){
      var items = buildItems(selLen.value, selWater.value, selFuel.value, selYear.value);
      var checks = loadChecks();
      var done = 0;
      var html = '';
      for(var i=0;i<items.length;i++){
        var it = items[i];
        var checked = !!checks[it.id];
        if(checked) done++;
        html += '<li class="bs-item"><label class="bs-row"><input type="checkbox" data-bs-id="' + it.id + '"' + (checked ? ' checked' : '') + '><span><strong>' + it.cat + ':</strong> ' + it.req + '<br><span class="small">' + it.detail + '</span></span></label></li>';
      }
      listEl.innerHTML = html;
      if(sumEl){
        sumEl.textContent = 'Checklist progress: ' + done + ' of ' + items.length + ' federal checkpoints verified for your boat profile.';
      }
      var boxes = listEl.querySelectorAll('input[type="checkbox"]');
      for(var j=0;j<boxes.length;j++){
        boxes[j].addEventListener('change', function(e){
          var c = loadChecks();
          c[e.target.getAttribute('data-bs-id')] = e.target.checked;
          saveChecks(c);
          render();
        });
      }
    }

    selLen.addEventListener('change', render);
    selWater.addEventListener('change', render);
    selFuel.addEventListener('change', render);
    selYear.addEventListener('change', render);
    if(printBtn){ printBtn.addEventListener('click', function(){ window.print(); }); }
    if(resetBtn){ resetBtn.addEventListener('click', function(){ saveChecks({}); render(); }); }
    render();
  }

  if(document.readyState === 'loading'){ document.addEventListener('DOMContentLoaded', init); } else { init(); }
})();
