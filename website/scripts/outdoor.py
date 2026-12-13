"""Outdoor editorial presentation; route and evidence records stay with the atlas."""
from photography import photo, credits, water_photo, trip_photo, trip_metadata, preview_photo
from urllib.parse import urlencode
from preview_images import PREVIEWS, available

def install(pages, root, header, footer, brand, featured, trip_card, trips):
    header=f'''<a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap header-inner">{brand}<nav class="nav" id="site-nav" aria-label="Main navigation"><a href="/trips/">Trips</a><a href="/atlas/">Atlas</a><a href="/environments/">Waters</a><a href="/species/">Species</a><a href="/guides/">Field guides</a><a href="/play/">Play game</a><a href="/videos/">Videos</a><details class="tools-nav"><summary>Tools</summary><div><a href="/tools/">All 21 tools &amp; charts</a><a href="/near-me/">Fish near me</a><a href="/tides/">Tide charts</a><a href="/tools/tides/">Live tide lookup</a><a href="/tools/weather/">Fishing weather</a><a href="/tools/fishing-calendar/">Fishing calendar</a><a href="/fishing-licenses/">Fishing licences</a><a href="/trip-types/">Trip styles</a><a href="/play/">Cast &amp; Catch game</a></div></details><a class="plan-link" href="/plan/" rel="nofollow">My plan</a></nav><div class="header-action"><button class="search-toggle" type="button" aria-label="Search fishing trips and guides" aria-haspopup="dialog"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="10" cy="10" r="6.5"/><path d="m15 15 6 6"/></svg></button><button class="mobile-menu" type="button" aria-label="Toggle navigation" aria-expanded="false" aria-controls="site-nav" data-action="menu">☰</button></div></div></header><dialog id="search-dialog" aria-labelledby="search-title"><button class="search-close" aria-label="Close search" type="button">✕</button><p id="search-title" class="search-dialog-title">Where do you want to fish?</p><form action="/search/" method="get"><label for="header-search">Search by place, fish, or water</label><div><input id="header-search" name="q" type="search" placeholder="Try Minnesota, crappie, or ice"><button class="btn" type="submit">Search</button></div></form></dialog>'''
    old=pages['/']['body']
    strip_at=old.find('<section class="wrap section shorts-strip"')
    shorts=old[strip_at:] if strip_at>=0 else ''
    # Concise, utility-first homepage: Hero + 4 compact sections (Tools, Waters & Trips, Species & Guides, 4-Short Strip).
    home = (
        '<section class="outdoor-hero home-hero">'
        + photo('hero', eager=True)
        + '<div class="hero-shade"></div>'
        + '<div class="wrap outdoor-hero-copy">'
        + '<span class="hero-eyebrow">CASTWARD FISHING ATLAS · FREE ANGLER COMMAND CENTER</span>'
        + '<h1><span class="line-mask"><span>Out there.</span></span><span class="line-mask"><span>On the water.</span></span></h1>'
        + '<p>Find verified waters, check live NOAA tides and 7-day wind, match knots and rigs, and check official state licences — free, zero account.</p>'
        + '<form class="hero-finder" action="/search/" method="get" role="search" aria-label="Search fishing trips, species, tides, and tools">'
        + '<label class="sr-only" for="hero-water-search">Search by state, river, lake, or fish species</label>'
        + '<input id="hero-water-search" name="q" type="search" placeholder="Search any state, fish, or water (e.g. Lake Erie walleye, California licence, red drum)...">'
        + '<button class="hero-finder-btn" type="submit">Find Water →</button>'
        + '</form>'
        + '<div class="hero-actions">'
        + '<a class="quiet-button solid" href="/near-me/">Fish near me <span aria-hidden="true">→</span></a>'
        + '<a class="quiet-button" href="/tools/">21 free tools <span aria-hidden="true">↗</span></a>'
        + '<a class="quiet-button" href="/tides/">272 NOAA tide charts <span aria-hidden="true">↗</span></a>'
        + '<a class="quiet-button" href="/atlas/">World atlas <span aria-hidden="true">↗</span></a>'
        + '</div>'
        + '<nav class="hero-quick-links" aria-label="Quick tools">'
        + '<a href="/tools/weather/">7-day weather</a>'
        + '<a href="/tools/fishing-knots/">SVG knots</a>'
        + '<a href="/tools/fishing-rigs-chart/">Rigs selector</a>'
        + '<a href="/tools/fish-weight-calculator/">Fish weight</a>'
        + '<a href="/tools/fishing-calendar/">Moon calendar</a>'
        + '<a href="/fishing-licenses/">State licences</a>'
        + '<a href="/plan/">Packing planner</a>'
        + '</nav>'
        + '</div></section>'
        + '<section class="home-proof-bar" aria-label="Castward verified fishing data">'
        + '<div class="wrap home-proof-grid">'
        + '<a class="proof-stat" href="/trips/"><b>804</b><span>Verified trip guides</span></a>'
        + '<a class="proof-stat" href="/species/"><b>759</b><span>Fish species profiles</span></a>'
        + '<a class="proof-stat" href="/tides/"><b>272</b><span>NOAA tide stations</span></a>'
        + '<a class="proof-stat" href="/fishing-licenses/"><b>191</b><span>Licence jurisdictions</span></a>'
        + '<a class="proof-stat" href="/tools/"><b>21</b><span>Free field calculators</span></a>'
        + '</div></section>'
    )
    # Section 1: Interactive Free Field Toolkit (all 4 angler moments, zero account)
    toolkit_groups = [
        ('trip', 'Before you go', [
            ('/near-me/', 'TRIP FINDER', 'Fish near me', 'Pick a town, water type, and target fish for a local plan and 7-day forecast.'),
            ('/tides/', 'NOAA CO-OPS', 'Tide charts', '45-day high and low tide tables for 272 coastal stations plus live lookup.'),
            ('/tools/weather/', '7-DAY FORECAST', 'Fishing weather', 'Hourly wind, gusts, rain, barometric pressure, and sunrise times.'),
            ('/tools/fishing-calendar/', 'NASA MOON DATA', 'Fishing calendar', '2026–2027 moon phases, spring tides, and neap tides in your time zone.'),
            ('/fishing-licenses/', 'OFFICIAL RULES', 'Fishing licences', 'Direct state, province, and country licence fees, permits, and official links.'),
        ]),
        ('tackle', 'Rigging & tackle', [
            ('/tools/fishing-knots/', 'SVG STEPS', 'Fishing knots guide', '6 agency-sourced knots (Palomar, Improved Clinch, Uni, Double Uni, Blood, Surgeon’s Loop).'),
            ('/tools/fishing-rigs-chart/', 'RIG SELECTOR', 'Fishing rigs chart', 'Compare 8 freshwater and saltwater rigs with hook size, sinker oz, and leader rules.'),
            ('/tools/fishing-hook-size-chart/', 'CIRCLE HOOKS', 'Hook size chart', 'Match #16 to 10/0 hook gaps to target species and non-offset circle-hook rules.'),
            ('/tools/fishing-line-spool-calculator/', 'IGFA / NIST', 'Line spool calculator', 'Compute reel capacity, braid-to-mono backing yardage, and line diameters.'),
            ('/tools/fishing-drag-calculator/', '20–33% RULE', 'Reel drag calculator', 'Set accurate drag tension at full and half spool in pounds, ounces, and kg.'),
        ]),
        ('fish', 'Catch, measure & keep', [
            ('/tools/fish-weight-calculator/', 'DNR FORMULAS', 'Fish weight calculator', 'Estimate catch-and-release weight from length and girth with state DNR formulas.'),
            ('/tools/how-to-measure-a-fish/', 'SLOT CHECKER', 'How to measure a fish', 'Compare Total, Fork, and Curved Fork Length against legal slot limits.'),
            ('/tools/fish-fillet-yield-calculator/', 'FAO PAPER 309', 'Fillet yield calculator', 'Estimate skinless fillet weight across 15 species plus FDA cooler-care rules.'),
            ('/tools/fish-mercury-safe-eating-chart/', 'US FDA / EPA', 'Mercury safe-eating chart', 'Filter 62 seafood choices and weekly raw serving portions by age group.'),
            ('/tools/fish-water-temperature-chart/', 'SPAWN BANDS', 'Water temperature chart', 'Compare active feeding and spawning temperature bands plus thermal closures.'),
        ]),
        ('safety', 'Ice & boat safety', [
            ('/tools/ice-thickness-safety-chart/', 'MINNESOTA DNR', 'Safe ice thickness checker', 'Check clear-ice load minimums, doubled white-ice rules, and cold-water gear.'),
            ('/tools/fishing-boat-safety-checklist/', 'USCG 33 CFR', 'Boat safety checklist', 'Build a federal USCG equipment checklist by boat length, water, and fuel type.'),
            ('/tools/barometric-pressure-fishing-chart/', 'NOAA / NWS', 'Barometric pressure chart', 'Convert inHg, hPa/mb, and kPa and check NWS coastal small-craft wind thresholds.'),
            ('/tools/fish-barotrauma-descending-guide/', '50 CFR 622', 'Barotrauma depth guide', 'Calculate Boyle’s Law pressure expansion by depth and descending-device rules.'),
            ('/tools/', 'ALL 21 TOOLS', 'Full field toolkit', 'Search and filter every free Castward calculator, unit converter, and agency chart.'),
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
        + '<div class="section-links"><a class="link" href="/tools/">All 21 free tools ↗</a><a class="link" href="/plan/">Packing checklist ↗</a></div></div>'
        + '<div class="home-tool-tabs" role="group" aria-label="Switch field tools by task">' + tool_tabs + '</div>'
        + tool_panels
        + '</div></section>'
        + tool_tabs_js
    )
    # Section 2: Waters + 3 featured trips
    water_items = [
        ('inshore', 'Inshore & flats', '/environments/estuaries-mangroves/', 'Estuaries, marshes, and shallow coastal edges.'),
        ('coast', 'Offshore', '/environments/offshore/', 'Open-water runs, reefs, and pelagic structure.'),
        ('stream', 'Rivers & streams', '/environments/rivers-streams/', 'Moving water, drift floats, and wading access.'),
        ('ice', 'Ice fishing', '/environments/ice-fishing/', 'Winter lakes, shelter setups, and cold layering.'),
    ]
    selected = [t for t in featured if t.get('planId') in ['US-NC-002', 'US-GA-002', 'US-FL-001']]
    home += (
        '<section class="section home-waters"><div class="wrap">'
        + '<div class="section-head"><div><span class="eyebrow">EXPLORE WATERS &amp; TRIPS</span><h2>Choose your water, then pick a destination.</h2></div>'
        + '<div class="section-links"><a class="link" href="/trips/">All trips ↗</a><a class="link" href="/north-america/">North America ↗</a><a class="link" href="/continents/">World atlas ↗</a></div></div>'
        + '<div class="home-habitat-strip">'
        + ''.join(f'<a class="home-habitat-tile" href="{url}"><div class="home-habitat-img">{preview_photo(url, fallback=key)}</div><div class="home-habitat-body"><h3>{title}</h3><p>{desc}</p></div></a>' for key, title, url, desc in water_items)
        + '</div>'
        + '<div class="world-grid home-featured-grid">' + ''.join(trip_card(t) for t in selected) + '</div>'
        + '</div></section>'
    )
    # Section 3: Top species + gear guides
    top_species = [
        ('/species/largemouth-bass/', 'Largemouth bass'),
        ('/species/rainbow-trout/', 'Rainbow trout'),
        ('/species/lake-trout/', 'Lake trout'),
        ('/species/brook-trout/', 'Brook trout'),
        ('/species/red-drum/', 'Red drum'),
        ('/species/walleye/', 'Walleye'),
        ('/species/northern-pike/', 'Northern pike'),
        ('/species/tarpon/', 'Tarpon'),
    ]
    top_guides = [
        ('/guides/fishing-gear-quality-tiers/', 'GEAR BUYING', 'Fishing gear tiers: what is worth the upgrade?'),
        ('/guides/alaska-fishing-packing-list/', 'PACKING LIST', 'Alaska fishing trip packing list'),
        ('/guides/florida-keys-fishing-packing-list/', 'PACKING LIST', 'Florida Keys fishing packing list'),
    ]
    home += (
        '<section class="section home-discover"><div class="wrap home-discover-grid">'
        + '<div class="home-discover-col"><span class="eyebrow">SPECIES &amp; LOCAL NAMES</span><h2>Start with the fish.</h2><p>Compare habitats, local names, and matching waters across 759 species.</p>'
        + '<div class="home-species-chips">'
        + ''.join(f'<a class="species-chip" href="{url}">{name}</a>' for url, name in top_species)
        + '</div>'
        + '<div class="home-inline-links"><a class="link" href="/species/">All species ↗</a><a class="link" href="/seasons/">Fishing seasons ↗</a><a class="link" href="/fishing-lingo/">Local lingo ↗</a><a class="link" href="/glossary/">Glossary ↗</a></div></div>'
        + '<div class="home-discover-col"><span class="eyebrow">FIELD &amp; GEAR GUIDES</span><h2>Pack what matters.</h2><p>Sourced checklists, clothing layers, and gear comparisons built for real trips.</p>'
        + '<ul class="home-guide-list">'
        + ''.join(f'<li><a href="{url}"><span class="eyebrow">{cat}</span><b>{title}</b></a></li>' for url, cat, title in top_guides)
        + '</ul>'
        + '<div class="home-inline-links"><a class="link" href="/guides/">All field guides ↗</a><a class="link" href="/trip-types/">Trip styles ↗</a></div></div>'
        + '</div></section>'
    )
    # Section 4: ONE compact video strip (max 4 Shorts) linking to /videos/
    home += shorts
    pages['/']['body']=home
    pages['/']['photoPreload']='<link rel="preload" as="font" href="/assets/fonts/fraunces-latin.woff2" type="font/woff2" crossorigin><link rel="preload" as="font" href="/assets/fonts/source-sans-3-latin.woff2" type="font/woff2" crossorigin><link rel="preload" as="image" type="image/avif" media="(min-width: 601px)" imagesrcset="/media/scenes/hero-640.avif 640w, /media/scenes/hero-1280.avif 1280w, /media/scenes/hero-1536.avif 1536w" imagesizes="100vw" fetchpriority="high"><link rel="preload" as="image" type="image/avif" media="(max-width: 600px)" imagesrcset="/media/scenes/hero-mobile-480.avif 480w, /media/scenes/hero-mobile-800.avif 800w, /media/scenes/hero-mobile-1120.avif 1120w" imagesizes="100vw" fetchpriority="high">'
    for path,key in [('/trips/','river'),('/videos/','stream'),('/guides/','ice')]:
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
    footer=f'''<footer class="site-footer"><div class="wrap"><div class="footer-grid"><div>{brand}<p class="footer-desc">Choose your water, check local tides and licences, and pack only what the trip requires.</p></div><div class="footer-col"><h3>Explore</h3><ul><li><a href="/trips/">All trips</a></li><li><a href="/atlas/">World atlas</a></li><li><a href="/environments/">Waters</a></li><li><a href="/species/">Fish species</a></li><li><a href="/trip-types/">Trip styles</a></li><li><a href="/local-classics/">Local classics</a></li><li><a href="/north-america/">North America</a></li><li><a href="/continents/">Continents</a></li><li><a href="/countries/">Countries</a></li></ul></div><div class="footer-col"><h3>Tools</h3><ul><li><a href="/tools/">All 21 tools &amp; charts</a></li><li><a href="/near-me/">Fish near me</a></li><li><a href="/tides/">Tide charts</a></li><li><a href="/tools/tides/">Live tide lookup</a></li><li><a href="/tools/weather/">Fishing weather</a></li><li><a href="/tools/fishing-calendar/">Fishing calendar</a></li><li><a href="/fishing-licenses/">Fishing licences</a></li><li><a href="/play/">Cast &amp; Catch game</a></li></ul></div><div class="footer-col"><h3>Field Guides</h3><ul><li><a href="/guides/">All field guides</a></li><li><a href="/videos/">Videos &amp; Shorts</a></li><li><a href="https://www.youtube.com/@castwardapp" target="_blank" rel="noopener">YouTube (@castwardapp)</a></li><li><a href="/seasons/">Fishing seasons</a></li><li><a href="/fishing-lingo/">Local lingo</a></li><li><a href="/glossary/">Local glossary</a></li><li><a href="/for-guides/">For operators</a></li><li><a href="/tools/fishing-knots/">Fishing knots guide</a></li><li><a href="/tools/fish-weight-calculator/">Fish weight calculator</a></li></ul></div></div></div><div class="wrap"><div class="footer-legal-bar"><nav class="footer-legal-links" aria-label="Sister sites"><span>More free tools:</span><a href="https://needlenook.app/" rel="noopener">NeedleNook</a><a href="https://bakedai.app/" rel="noopener">BakedAI</a><a href="https://mydrinkai.app/" rel="noopener">MyDrinkAI</a><a href="https://www.homeessentialgadgets.com/" rel="noopener">Home Essential Gadgets</a><a href="https://checkmyhabits.com/" rel="noopener">CheckMyHabits</a><a href="https://bizaistart.com/" rel="noopener">BizAIStart</a><a href="https://www.buzzingmoney.com/" rel="noopener">BuzzingMoney</a></nav></div></div></footer><div id="toast" class="toast" role="status" aria-live="polite"></div>'''
    pages['/404/']['body']='<section class="lost-water">'+photo('hero',eager=True)+'<div class="wrap"><span class="eyebrow">404 · OFF THE CHART</span><h1>A little off course.</h1><p>That page is not here, but there is still good water ahead.</p><div class="hero-actions"><a class="quiet-button solid" href="/">Back to home <span aria-hidden="true">→</span></a><a class="quiet-button" href="/near-me/">Fish near me <span aria-hidden="true">↗</span></a><a class="quiet-button" href="/atlas/">Open the atlas <span aria-hidden="true">↗</span></a><a class="quiet-button" href="/search/">Search Castward <span aria-hidden="true">↗</span></a></div></div></section>'
    return header,footer
