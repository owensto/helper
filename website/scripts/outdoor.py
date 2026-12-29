"""Outdoor editorial presentation; route and evidence records stay with the atlas."""
from photography import photo, credits, water_photo, trip_photo, trip_metadata, preview_photo
from urllib.parse import urlencode
from preview_images import PREVIEWS, available

def install(pages, root, header, footer, brand, featured, trip_card, trips):
    header=f'''<a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap header-inner">{brand}<nav class="nav" id="site-nav" aria-label="Main navigation"><a href="/trips/">Trips</a><a href="/species/">Species</a><a href="/tides/">Tides</a><a href="/fishing-licenses/">Licences</a><a href="/tools/">Tools</a><a href="/guides/">Guides</a></nav><div class="header-action"><button class="search-toggle" type="button" aria-label="Search species, licences, knots, and calculators (⌘K or /)" aria-haspopup="dialog" aria-keyshortcuts="/ Meta+K Control+K"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5.5 5.5"/></svg><span class="search-toggle-label">Search</span><kbd class="cw-kbd" aria-hidden="true">⌘K</kbd></button><button class="mobile-menu" type="button" aria-label="Toggle navigation" aria-expanded="false" aria-controls="site-nav" data-action="menu">☰</button></div></div></header><dialog id="search-dialog" aria-labelledby="search-title"><button class="search-close" aria-label="Close search" type="button">✕</button><p id="search-title" class="search-dialog-title">Jump to any fish, licence, knot, or tool</p><form action="/search/" method="get"><label for="header-search">Instant search across species, 50-state licences, NOAA tides, and 21 calculators</label><div><input id="header-search" name="q" type="search" placeholder="Try California license, Palomar knot, drag calculator, or tarpon" autocomplete="off"><button class="btn" type="submit">Search</button></div></form></dialog>'''
    old=pages['/']['body']
    strip_at=old.find('<section class="wrap section shorts-strip"')
    raw_shorts=old[strip_at:] if strip_at>=0 else ''
    # Convert outer <section> of shorts strip into a <div> so the closing band stays one cohesive <section>.
    shorts_inner = raw_shorts.replace('<section class="wrap section shorts-strip" data-seo-skip aria-label="As seen on YouTube">', '<div class="home-shorts-block" data-seo-skip>', 1)
    if shorts_inner.endswith('</section>'):
        shorts_inner = shorts_inner[:-len('</section>')] + '</div>'
    # Authority UX homepage: strictly 5 breathable sections (Hero + Intent Funnel, Instant Trip Finder + Field Access, 4-Tab Field Tools, Waters/Species/Guides Discovery, Shorts + Field Answers).
    home = (
        '<section class="outdoor-hero home-hero">'
        + photo('hero', eager=True)
        + '<div class="hero-shade"></div>'
        + '<div class="wrap outdoor-hero-copy">'
        + '<span class="hero-eyebrow">CASTWARD · GLOBAL FISHING ATLAS</span>'
        + '<h1><span class="line-mask"><span>Out there.</span></span><span class="line-mask"><span>On the water.</span></span></h1>'
        + '<p>Location-specific fishing trips, agency-sourced licences, 45-day NOAA tides, and 21 free angler tools.</p>'
        + '<form class="hero-finder" action="/search/" method="get" role="search" aria-label="Search fishing trips, species, tides, and tools">'
        + '<label class="sr-only" for="hero-water-search">Search state, fish, ZIP, or water</label>'
        + '<input id="hero-water-search" name="q" type="search" placeholder="Search state, fish, ZIP, or water…">'
        + '<button class="hero-finder-btn" type="submit">Find Water →</button>'
        + '</form>'
        + '<nav class="hero-funnel-bar" aria-label="Start by fishing task">'
        + '<a class="hero-funnel-pill primary" href="/trips/">Trip Guides</a>'
        + '<a class="hero-funnel-pill" href="/species/">Fish Species</a>'
        + '<a class="hero-funnel-pill" href="/tides/">NOAA Tides</a>'
        + '<a class="hero-funnel-pill" href="/fishing-licenses/">State Licences</a>'
        + '<a class="hero-funnel-pill" href="/tools/">21 Field Tools</a>'
        + '</nav>'
        + '<div class="hero-proof-inline" aria-label="Castward verified fishing data">'
        + '<span><b>804</b> verified trips</span>'
        + '<span><b>759</b> species profiles</span>'
        + '<span><b>272</b> NOAA tide stations</span>'
        + '<span><b>191</b> licence jurisdictions</span>'
        + '</div>'
        + '</div></section>'
        + '<section class="section home-command" id="instant-trip-finder" aria-label="Instant Trip Finder and Live Water Access">'
        + '<div class="wrap home-command-grid">'
        + '<div class="home-finder-panel">'
        + '<div class="home-cmd-head"><div><span class="eyebrow">INSTANT TRIP FINDER · 804 VERIFIED WATERS</span><h2>Filter real trips by species, water &amp; month.</h2></div>'
        + '<span class="home-finder-count" id="cw-tf-count">804 trips ready</span></div>'
        + '<div class="home-finder-controls">'
        + '<label><span>Species</span><select id="cw-tf-species"><option value="">All species</option><option value="Rainbow trout">Rainbow trout</option><option value="Walleye">Walleye</option><option value="Largemouth bass">Largemouth bass</option><option value="Smallmouth bass">Smallmouth bass</option><option value="Northern pike">Northern pike</option><option value="Brown trout">Brown trout</option><option value="Red drum">Red drum</option><option value="Striped bass">Striped bass</option><option value="Tarpon">Tarpon</option><option value="Chinook salmon">Chinook salmon</option><option value="Coho salmon">Coho salmon</option><option value="Lake trout">Lake trout</option><option value="Spotted seatrout">Spotted seatrout</option><option value="Bonefish">Bonefish</option></select></label>'
        + '<label><span>Water type</span><select id="cw-tf-water"><option value="">All waters</option><option value="river">River &amp; stream</option><option value="lake">Lake &amp; reservoir</option><option value="inshore">Inshore &amp; flats</option><option value="offshore">Offshore &amp; reef</option><option value="ice">Ice fishing</option></select></label>'
        + '<label><span>Month</span><select id="cw-tf-month"><option value="">Any month</option><option value="1">January</option><option value="2">February</option><option value="3">March</option><option value="4">April</option><option value="5">May</option><option value="6">June</option><option value="7">July</option><option value="8">August</option><option value="9">September</option><option value="10">October</option><option value="11">November</option><option value="12">December</option></select></label>'
        + '</div>'
        + '<div class="home-finder-results" id="cw-tf-results">'
        + '<a class="cw-tf-card" href="/trips/baffin-bay-texas-trophy-trout/"><b>Baffin Bay, Texas: Trophy Spotted Seatrout &amp; Redfish Flats</b><span>Inshore · Texas, USA</span><em>Trip + Gear Kit →</em></a>'
        + '<a class="cw-tf-card" href="/trips/nantucket-massachusetts-striped-bass/"><b>Nantucket, Massachusetts: Striped Bass Rips &amp; Flats</b><span>Inshore · Massachusetts, USA</span><em>Trip + Gear Kit →</em></a>'
        + '<a class="cw-tf-card" href="/trips/apalachicola-bay-florida-inshore/"><b>Apalachicola Bay, Florida: Redfish &amp; Trout Marshes</b><span>Inshore · Florida, USA</span><em>Trip + Gear Kit →</em></a>'
        + '<a class="cw-tf-card" href="/north-america/united-states/alaska/situk-river-river-salmon/"><b>Situk River, Alaska: Silver Salmon &amp; Steelhead</b><span>River · Alaska, USA</span><em>Trip + Gear Kit →</em></a>'
        + '</div>'
        + '<div class="home-finder-foot">'
        + '<a class="cw-gear-cta" id="cw-tf-gear" href="https://www.amazon.com/s?k=fishing+tackle+kit+rod+reel+combo&amp;tag=mediaatlas08-20&amp;ascsubtag=castward_home_tackle-kit" data-amz-product="tackle-kit" data-track-src="amz:tackle-kit" target="_blank" rel="sponsored nofollow noopener noreferrer">Shop matched gear checklist on Amazon ↗</a>'
        + '<a class="link" href="/trips/">Browse all 804 trips ↗</a>'
        + '</div>'
        + '</div>'
        + '<aside class="home-field-panel" aria-label="Before you launch quick links">'
        + '<span class="eyebrow">BEFORE YOU LAUNCH</span>'
        + '<h2>Check conditions &amp; rules first.</h2>'
        + '<ul class="home-field-list">'
        + '<li><a href="/tools/tide-moon-bite-predictor/"><b>Tide, Moon &amp; Current Bite Predictor</b><span>0–100 physics score, lure playbook &amp; PNG card</span></a></li>'
        + '<li><a href="/data/2026-2030-fishing-and-marine-timeline/"><b>2026–2030 Fishing &amp; Marine Timeline</b><span>Open CC-BY-4.0 dataset, FFS rules &amp; 20-species matrix</span></a></li>'
        + '<li><a href="/tools/angler-iq-quiz/"><b>Angler IQ Fishing Physics Quiz</b><span>60-second 7-scenario test &amp; shareable rank badge</span></a></li>'
        + '<li><a href="/tides/"><b>45-Day NOAA Tide Charts</b><span>272 coastal stations &amp; live ZIP lookup</span></a></li>'
        + '<li><a href="/tools/weather/"><b>7-Day Fishing Weather</b><span>Hourly wind, gusts, pressure &amp; sunrise</span></a></li>'
        + '<li><a href="/near-me/"><b>Fish Near Me</b><span>Local waters, species &amp; quick trip plan</span></a></li>'
        + '<li><a href="/fishing-licenses/"><b>Official Fishing Licences</b><span>191 states, provinces &amp; countries</span></a></li>'
        + '<li><a href="/tools/fishing-calendar/"><b>2026–2027 Fishing Calendar</b><span>NASA moon phases &amp; spring/neap tides</span></a></li>'
        + '<li><a href="/play/"><b>Cast &amp; Catch Browser Game</b><span>Free 90-second Daily Derby on any device</span></a></li>'
        + '</ul>'
        + '</aside>'
        + '</div></section>'
        + '<script>(function(){'
        + 'var sSel=document.getElementById("cw-tf-species"),wSel=document.getElementById("cw-tf-water"),mSel=document.getElementById("cw-tf-month"),resEl=document.getElementById("cw-tf-results"),cntEl=document.getElementById("cw-tf-count"),gearEl=document.getElementById("cw-tf-gear");'
        + 'var rows=null;var SEASON_W={1:["ice","inshore","offshore"],2:["ice","inshore","offshore"],3:["inshore","river","lake","ice"],4:["river","lake","inshore"],5:["river","lake","inshore","offshore"],6:["river","lake","inshore","offshore"],7:["river","lake","inshore","offshore"],8:["river","lake","inshore","offshore"],9:["river","lake","inshore","offshore"],10:["river","lake","inshore"],11:["river","inshore","lake"],12:["ice","inshore","offshore"]};'
        + 'function render(){if(!rows||!resEl)return;var sp=(sSel.value||"").toLowerCase(),wt=wSel.value||"",mo=Number(mSel.value||0);'
        + 'var okW=mo?SEASON_W[mo]:null;'
        + 'var m=rows.filter(function(r){var rw=r[4]||[],rs=r[5]||[];'
        + 'if(sp&&!rs.some(function(x){return x.toLowerCase().indexOf(sp)>=0;})&&r[0].toLowerCase().indexOf(sp)<0)return false;'
        + 'if(wt&&rw.indexOf(wt)<0)return false;'
        + 'if(okW&&!wt&&rw.length&&!rw.some(function(x){return okW.indexOf(x)>=0;}))return false;'
        + 'return true;});'
        + 'if(cntEl){cntEl.textContent=m.length+" matching trips";cntEl.classList.add("is-updating");setTimeout(function(){cntEl.classList.remove("is-updating");},280);}'
        + 'var q=(sSel.value?sSel.value+" ":"")+(wt?wt+" ":"")+"fishing tackle gear kit";'
        + 'if(gearEl)gearEl.href="https://www.amazon.com/s?k="+encodeURIComponent(q.trim())+"&tag=mediaatlas08-20";'
        + 'var top=m.slice(0,4);'
        + 'resEl.classList.add("is-swapping");'
        + 'requestAnimationFrame(function(){'
        + 'resEl.innerHTML=top.length?top.map(function(r){var wlbl=(r[4]||[]).map(function(x){return x[0].toUpperCase()+x.slice(1);}).join(", ")||"Water";return "<a class=\\"cw-tf-card\\" href=\\""+r[1]+"\\"><b>"+r[0].replace(/</g,"&lt;")+"</b><span>"+wlbl+" · "+(r[2]?r[2]+", ":"")+(r[3]||"")+"</span><em>Trip + Gear Kit →</em></a>";}).join(""):"<p class=\\"note\\">No trips matched that exact combo — try All waters or Any month.</p>";'
        + 'resEl.classList.remove("is-swapping");});}'
        + 'function load(){if(rows){render();return;}fetch("/assets/plan-trips.json").then(function(r){return r.json();}).then(function(d){rows=d;render();}).catch(function(){});}'
        + '[sSel,wSel,mSel].forEach(function(el){if(el)el.addEventListener("change",load);});'
        + '})();</script>'
    )
    # Section 3: Interactive Free Field Toolkit (4 clean cards per tab, 4 balanced columns)
    toolkit_groups = [
        ('trip', 'Before you go', [
            ('/tides/', 'NOAA CO-OPS', 'Tide charts', '45-day high and low tide tables for 272 coastal stations plus live lookup.'),
            ('/tools/weather/', '7-DAY FORECAST', 'Fishing weather', 'Hourly wind, gusts, rain, barometric pressure, and sunrise times.'),
            ('/tools/fishing-calendar/', 'NASA MOON DATA', 'Fishing calendar', '2026–2027 moon phases, spring tides, and neap tides in your time zone.'),
            ('/fishing-licenses/', 'OFFICIAL RULES', 'Fishing licences', 'Direct state, province, and country licence fees, permits, and official links.'),
        ]),
        ('tackle', 'Rigging & tackle', [
            ('/tools/fishing-knots/', '3D STEPS', 'Fishing knots guide', '6 agency-sourced knots (Palomar, Improved Clinch, Uni, Double Uni, Blood, Surgeon’s Loop).'),
            ('/tools/fishing-rigs-chart/', 'RIG SELECTOR', 'Fishing rigs chart', 'Compare 8 freshwater and saltwater rigs with hook size, sinker oz, and leader rules.'),
            ('/tools/fishing-line-spool-calculator/', 'IGFA / NIST', 'Line spool calculator', 'Compute reel capacity, braid-to-mono backing yardage, and line diameters.'),
            ('/tools/fishing-drag-calculator/', '20–33% RULE', 'Reel drag calculator', 'Set accurate drag tension at full and half spool in pounds, ounces, and kg.'),
        ]),
        ('fish', 'Catch, measure & keep', [
            ('/tools/fish-weight-calculator/', 'DNR FORMULAS', 'Fish weight calculator', 'Estimate catch-and-release weight from length and girth with state DNR formulas.'),
            ('/tools/how-to-measure-a-fish/', 'SLOT CHECKER', 'How to measure a fish', 'Compare Total, Fork, and Curved Fork Length against legal slot limits.'),
            ('/tools/fish-fillet-yield-calculator/', 'FAO PAPER 309', 'Fillet yield calculator', 'Estimate skinless fillet weight across 15 species plus FDA cooler-care rules.'),
            ('/tools/fish-mercury-safe-eating-chart/', 'US FDA / EPA', 'Mercury safe-eating chart', 'Filter 62 seafood choices and weekly raw serving portions by age group.'),
        ]),
        ('safety', 'Ice & boat safety', [
            ('/tools/ice-thickness-safety-chart/', 'MINNESOTA DNR', 'Safe ice thickness checker', 'Check clear-ice load minimums, doubled white-ice rules, and cold-water gear.'),
            ('/tools/fishing-boat-safety-checklist/', 'USCG 33 CFR', 'Boat safety checklist', 'Build a federal USCG equipment checklist by boat length, water, and fuel type.'),
            ('/tools/barometric-pressure-fishing-chart/', 'NOAA / NWS', 'Barometric pressure chart', 'Convert inHg, hPa/mb, and kPa and check NWS coastal small-craft wind thresholds.'),
            ('/tools/fish-barotrauma-descending-guide/', '50 CFR 622', 'Barotrauma depth guide', 'Calculate Boyle’s Law pressure expansion by depth and descending-device rules.'),
        ]),
    ]
    tool_tabs = ''.join(
        f'<button type="button" class="home-tool-tab{" active" if i == 0 else ""}" data-home-tool-tab="{gid}" aria-pressed="{"true" if i == 0 else "false"}">{label}</button>'
        for i, (gid, label, _) in enumerate(toolkit_groups)
    )
    tool_panels = ''.join(
        f'<div class="home-tool-grid" data-home-tool-panel="{gid}"{" hidden" if i > 0 else ""}>'
        + ''.join(
            f'<a class="home-tool-card" href="{url}"><span class="eyebrow">{tag}</span><h3>{title}</h3><p>{desc}</p><span class="card-arrow" aria-hidden="true">Open ↗</span></a>'
            for url, tag, title, desc in items
        )
        + '</div>'
        for i, (gid, _, items) in enumerate(toolkit_groups)
    )
    tool_tabs_js = (
        '<script>(function(){'
        'var tabs=[].slice.call(document.querySelectorAll("[data-home-tool-tab]"));'
        'var panels=[].slice.call(document.querySelectorAll("[data-home-tool-panel]"));'
        'tabs.forEach(function(b){b.addEventListener("click",function(){'
        'var id=b.getAttribute("data-home-tool-tab");'
        'tabs.forEach(function(x){var on=x===b;x.classList.toggle("active",on);x.setAttribute("aria-pressed",String(on));});'
        'panels.forEach(function(p){p.hidden=p.getAttribute("data-home-tool-panel")!==id;});'
        '});});})();</script>'
    )
    home += (
        '<section class="section home-tools"><div class="wrap">'
        + '<div class="section-head"><div><span class="eyebrow">FREE FIELD TOOLS · NO ACCOUNT NEEDED</span><h2>Plan, rig, and check your day on the water.</h2></div>'
        + '<div class="section-links"><a class="link" href="/tools/">All 21 free tools ↗</a></div></div>'
        + '<div class="home-tool-tabs" role="group" aria-label="Switch field tools by task">' + tool_tabs + '</div>'
        + tool_panels
        + '</div></section>'
        + tool_tabs_js
    )
    # Section 4: Explore by Region, Species & Packing Guides (unified editorial discovery band)
    region_pills = [
        ('/north-america/', 'North America (557)'),
        ('/continents/europe/', 'Europe (102)'),
        ('/continents/asia/', 'Asia (44)'),
        ('/continents/oceania/', 'Oceania (36)'),
        ('/continents/africa/', 'Africa (34)'),
        ('/continents/south-america/', 'South America (31)'),
        ('/countries/', 'All Countries'),
    ]
    selected = [t for t in featured if t.get('planId') in ['US-NC-002', 'US-GA-002', 'US-FL-001']]
    top_species = [
        ('/species/largemouth-bass/', 'Largemouth bass'),
        ('/species/rainbow-trout/', 'Rainbow trout'),
        ('/species/lake-trout/', 'Lake trout'),
        ('/species/red-drum/', 'Red drum'),
        ('/species/walleye/', 'Walleye'),
        ('/species/northern-pike/', 'Northern pike'),
        ('/species/copper-shark/', 'Copper shark'),
        ('/species/gummy-shark/', 'Gummy shark'),
        ('/species/pacific-chub-mackerel/', 'Pacific chub mackerel'),
    ]
    top_guides = [
        ('/guides/alaska-fishing-packing-list/', 'ALASKA PACKING LIST', 'Alaska fishing trip packing list & gear rules'),
        ('/guides/florida-keys-fishing-packing-list/', 'FLORIDA KEYS PACKING LIST', 'Florida Keys flats & offshore packing list'),
        ('/guides/minnesota-ice-fishing-packing-list/', 'ICE FISHING PACKING LIST', 'Minnesota ice fishing shelter & cold-layer list'),
        ('/guides/one-week-fishing-trip-checklist/', 'GLOBAL TRIP CHECKLIST', 'One-week fishing trip checklist & dry-ice guide'),
    ]
    home += (
        '<section class="section home-discover"><div class="wrap">'
        + '<div class="section-head"><div><span class="eyebrow">GLOBAL TRIPS, SPECIES &amp; PACKING GUIDES</span><h2>Location-specific waters &amp; gear checklists.</h2></div>'
        + '<div class="section-links"><a class="link" href="/trips/">All 804 trips ↗</a><a class="link" href="/atlas/">World atlas ↗</a></div></div>'
        + '<div class="home-region-pills">'
        + ''.join(f'<a class="species-chip" href="{url}">{label}</a>' for url, label in region_pills)
        + '</div>'
        + '<div class="world-grid home-featured-grid">' + ''.join(trip_card(t) for t in selected) + '</div>'
        + '<div class="home-discover-grid home-discover-split">'
        + '<div class="home-discover-col"><span class="eyebrow">SPECIES &amp; LOCAL NAMES</span><h3>Start with the fish.</h3><p>Compare habitats, local names, and matching waters across 759 species.</p>'
        + '<div class="home-species-chips">'
        + ''.join(f'<a class="species-chip" href="{url}">{name}</a>' for url, name in top_species)
        + '</div>'
        + '<div class="home-inline-links"><a class="link" href="/species/">All species ↗</a><a class="link" href="/seasons/">Fishing seasons ↗</a><a class="link" href="/fishing-lingo/">Local lingo ↗</a><a class="link" href="/glossary/">Glossary ↗</a></div></div>'
        + '<div class="home-discover-col"><span class="eyebrow">FIELD &amp; GEAR GUIDES</span><h3>Pack what matters.</h3><p>Sourced checklists, clothing layers, and gear comparisons built for real trips.</p>'
        + '<ul class="home-guide-list">'
        + ''.join(f'<li><a href="{url}"><span class="eyebrow">{cat}</span><b>{title}</b></a></li>' for url, cat, title in top_guides)
        + '</ul>'
        + '<div class="home-inline-links"><a class="link" href="/guides/">All field guides ↗</a><a class="link" href="/trip-types/">Trip styles ↗</a><a class="link" href="/environments/">Waters ↗</a></div></div>'
        + '</div></div></section>'
    )
    # Section 5: Castward Shorts Strip + Visible GEO FAQ Accordion + matching JSON-LD
    home_faqs = [
        (
            'How does Castward calculate live tides and fishing weather?',
            'Castward pulls official 45-day high and low tide predictions from 272 NOAA CO-OPS coastal stations alongside 7-day Open-Meteo wind, barometric pressure, and sunrise forecasts so you can check moving water before launching.',
        ),
        (
            'Do I still need to check local state or country fishing licence rules?',
            'Yes. Castward links directly to official fisheries agencies across 191 state, provincial, and national jurisdictions, but emergency closures, slot limits, and season openings can change—always verify current regulations with the issuing agency before fishing.',
        ),
        (
            'Which free interactive tools work without creating an account?',
            'All 21 Castward field tools—including the Instant Trip Finder, 3D Step-by-Step Knot Tier, 3D Fish Weight Calculator, Line Spool & Drag Calculators, Packing Lists, and the 90-second Cast & Catch Weekly Derby—run free in your browser with zero login.',
        ),
    ]
    import json as _json
    webapp_ld = _json.dumps({
        '@context': 'https://schema.org',
        '@type': 'WebApplication',
        'name': 'Castward Instant Trip Finder & Fishing Gear Studio',
        'url': 'https://castward.app/',
        'applicationCategory': 'SportsApplication',
        'operatingSystem': 'Any (web browser)',
        'isAccessibleForFree': True,
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
        'description': 'Free global fishing atlas and field command center with Instant Trip Finder across 804 verified waters, 272 NOAA CO-OPS 45-day tide stations, 3D knot tier and fish weight calculators, official licence lookup across 191 jurisdictions, and the Cast & Catch 90s Weekly Derby.',
        'featureList': [
            '2026–2030 U.S. Fishing, Marine & Water-Telemetry Timeline open CC-BY-4.0 dataset (/data/2026-2030-fishing-and-marine-timeline/)',
            'Tide, Moon & Current Bite Predictor 0–100 physics score (/tools/tide-moon-bite-predictor/)',
            'Angler IQ 60-second fishing physics quiz (/tools/angler-iq-quiz/)',
            'Instant Trip Finder across 804 verified global waters (/trips/)',
            '45-day NOAA CO-OPS tide charts across 272 coastal stations (/tides/)',
            '7-day fishing weather, wind, and barometric pressure forecast (/tools/weather/)',
            'Interactive 3D Step-by-Step Fishing Knot Tier (/tools/fishing-knots/)',
            'Interactive 3D Fish Weight Calculator (/tools/fish-weight-calculator/)',
            'Official fishing licence verification across 191 jurisdictions (/fishing-licenses/)',
            'Cast & Catch free browser fishing game and 90s Weekly Derby (/play/)',
        ],
    }, ensure_ascii=False).replace('<', '\\u003c')
    faq_ld = _json.dumps({
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
            for q, a in home_faqs
        ],
    }, ensure_ascii=False).replace('<', '\\u003c')
    home += (
        '<section class="section home-closing" aria-labelledby="cw-home-faq-title"><div class="wrap">'
        + shorts_inner
        + '<div class="home-faq-block">'
        + '<span class="eyebrow">VERIFIED FISHING ATLAS ANSWERS</span>'
        + '<h2 id="cw-home-faq-title">Frequently asked questions</h2>'
        + '<div class="home-faq-list">'
        + ''.join(
            f'<details class="home-faq-item"{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>'
            for i, (q, a) in enumerate(home_faqs)
        )
        + '</div></div></div></section>'
        + f'<script type="application/ld+json">{webapp_ld}</script>'
        + f'<script type="application/ld+json">{faq_ld}</script>'
    )
    pages['/']['body']=home
    pages['/']['photoPreload']='<link rel="preload" as="font" href="/assets/fonts/fraunces-latin.woff2" type="font/woff2" crossorigin><link rel="preload" as="image" type="image/avif" media="(min-width: 601px)" imagesrcset="/media/scenes/hero-640.avif 640w, /media/scenes/hero-1280.avif 1280w, /media/scenes/hero-1536.avif 1536w" imagesizes="100vw" fetchpriority="high"><link rel="preload" as="image" type="image/avif" media="(max-width: 600px)" imagesrcset="/media/scenes/hero-mobile-480.avif 480w, /media/scenes/hero-mobile-800.avif 800w, /media/scenes/hero-mobile-1120.avif 1120w" imagesizes="100vw" fetchpriority="high">'
    for path,key in [
        ('/trips/','river'),('/videos/','stream'),('/guides/','ice'),
        ('/north-america/canada/quebec/','stream'),
        ('/north-america/canada/newfoundland-and-labrador/','stream'),
        ('/north-america/canada/regions/atlantic-canada/','stream'),
    ]:
        if path in pages:
            pages[path]['body']='<div class="collection-photo">'+preview_photo(path,fallback=key,eager=True)+'</div>'+pages[path]['body']
    trip_by_path={t.get('canonicalPath','/trips/'+t['id']+'/'):t for t in trips}
    def hero_for(path, trip):
        # A trip uses its own scene; any other article uses the scene made for that page, then a scene matched to its topic.
        if trip:
            return trip_photo(trip, eager=True)
        if PREVIEWS.get(path) and available(PREVIEWS[path]):
            return preview_photo(path, eager=True)
        words=path.lower()
        for needle,key in (('ice','ice'),('surf','surf-beach'),('offshore','coast'),('reef','coast'),('flat','tropical-flats'),('mangrove','inshore'),('estuar','inshore'),('salt','inshore'),('inshore','inshore'),('alpine','northern-lake'),('lake','northern-lake'),('river','stream'),('stream','stream'),('spring','stream'),('trout','stream'),('fly','stream')):
            if needle in words:
                return photo(key, eager=True)
        return photo('hero', eager=True)
    for path,p in pages.items():
        if p['kind']=='article' and not p.get('redirectTo'):
            # Use environment images as editorial context, never destination evidence.
            image='<figure class="guide-landscape">'+hero_for(path, trip_by_path.get(path))+'</figure>'
            p['body']=image+p['body']
            p.update(trip_metadata(trip_by_path.get(path, {})))
    pages['/about/']['body']+=credits().replace('<section class="section">','<section class="section" id="photo-credits">',1)
    footer=f'''<footer class="site-footer"><div class="wrap"><div class="footer-grid"><div>{brand}<p class="footer-desc">Location-specific fishing trips, packing lists, official licences, and live NOAA tides around the globe.</p></div><div class="footer-col"><h3>Explore</h3><ul><li><a href="/trips/">Trip guides</a></li><li><a href="/atlas/">World atlas</a></li><li><a href="/north-america/">North America</a></li><li><a href="/species/">Fish species</a></li><li><a href="/environments/">Waters &amp; habitats</a></li><li><a href="/directory/">Full site directory</a></li></ul></div><div class="footer-col"><h3>Tools &amp; Rules</h3><ul><li><a href="/tools/">All 21 field tools</a></li><li><a href="/tides/">45-day NOAA tides</a></li><li><a href="/tools/weather/">Fishing weather</a></li><li><a href="/tools/fishing-calendar/">Fishing calendar</a></li><li><a href="/fishing-licenses/">Fishing licences</a></li></ul></div><div class="footer-col"><h3>Guides &amp; Trust</h3><ul><li><a href="/guides/">Field &amp; packing guides</a></li><li><a href="/videos/">Videos &amp; Shorts</a></li><li><a href="/about/">About Castward</a></li><li><a href="/contact/">Contact</a></li><li><a href="/affiliate-disclosure/">Affiliate disclosure</a></li></ul></div></div></div><div class="wrap"><div class="footer-legal-bar"><p class="small">Data sourced from NOAA CO-OPS, NWS, NASA, USCG, US FDA &amp; state/national fisheries agencies. Check official local regulations before fishing.</p></div></div></footer><div id="toast" class="toast" role="status" aria-live="polite"></div>'''
    pages['/404/']['body']='<section class="lost-water">'+photo('hero',eager=True)+'<div class="wrap"><span class="eyebrow">404 · OFF THE CHART</span><h1>A little off course.</h1><p>That page is not here, but there is still good water ahead.</p><div class="hero-actions"><a class="quiet-button solid" href="/">Back to home <span aria-hidden="true">→</span></a><a class="quiet-button" href="/near-me/">Fish near me <span aria-hidden="true">↗</span></a><a class="quiet-button" href="/atlas/">Open the atlas <span aria-hidden="true">↗</span></a><a class="quiet-button" href="/search/">Search Castward <span aria-hidden="true">↗</span></a></div></div></section>'
    return header,footer
