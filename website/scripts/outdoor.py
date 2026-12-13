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
        + '<span class="hero-eyebrow">CASTWARD FISHING ATLAS</span>'
        + '<h1><span class="line-mask"><span>Out there.</span></span><span class="line-mask"><span>On the water.</span></span></h1>'
        + '<p>Find a place to fish, check tides and weather, and pack only what the water requires.</p>'
        + '<div class="hero-actions">'
        + '<a class="quiet-button solid" href="/near-me/">Fish near me <span aria-hidden="true">→</span></a>'
        + '<a class="quiet-button" href="/atlas/">Open the world atlas <span aria-hidden="true">↗</span></a>'
        + '</div>'
        + '<nav class="hero-quick-links" aria-label="Quick tools">'
        + '<a href="/tides/">Tide charts</a>'
        + '<a href="/tools/weather/">Weather</a>'
        + '<a href="/tools/fishing-calendar/">Fishing calendar</a>'
        + '<a href="/fishing-licenses/">Licences</a>'
        + '<a href="/plan/">Packing planner</a>'
        + '</nav>'
        + '</div></section>'
    )
    # Section 1: Plan a trip / core tools
    tools_items = [
        ('/near-me/', 'TRIP FINDER', 'Fish near me', 'Pick a town, water type, and target fish for a local plan and 7-day forecast.'),
        ('/tides/', 'NOAA CO-OPS', 'Tide charts', '45-day high and low tide tables for 73 coastal stations plus live lookup.'),
        ('/tools/weather/', '7-DAY FORECAST', 'Fishing weather', 'Hourly wind, gusts, rain, barometric pressure, and sunrise times.'),
        ('/tools/fishing-calendar/', 'NASA MOON DATA', 'Fishing calendar', '2026–2027 moon phases, spring tides, and neap tides in your time zone.'),
        ('/fishing-licenses/', 'OFFICIAL RULES', 'Fishing licences', 'Direct state, province, and country licence fees, permits, and official links.'),
    ]
    home += (
        '<section class="section home-tools"><div class="wrap">'
        + '<div class="section-head"><div><span class="eyebrow">FIELD TOOLS</span><h2>Plan your day on the water.</h2></div><a class="link" href="/plan/">Build a packing checklist ↗</a></div>'
        + '<div class="home-tool-grid">'
        + ''.join(f'<a class="home-tool-card" href="{url}"><span class="eyebrow">{tag}</span><h3>{title}</h3><p>{desc}</p><span class="card-arrow" aria-hidden="true">Open ↗</span></a>' for url, tag, title, desc in tools_items)
        + '</div></div></section>'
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
