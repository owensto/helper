"""Authoritative /tools/ hub indexing all 21 Castward fishing calculators, charts, and field tools."""
import json
from html import escape as E

PATH = '/tools/'
MODIFIED = '2026-12-11'
TITLE = 'Fishing Calculators, Charts & Field Tools | Castward'
DESC = 'Browse 21 free fishing calculators, safety charts, tide tools, and licence finders built from NOAA, USCG, FDA, FAO, and state DNR data.'

TOOLS = [
    # (path, category, name, summary, units, source_label, source_url)
    ('/tools/tides/', 'conditions', 'Live Tide Lookup',
     'Check 3-day NOAA station predictions where available, or a labelled modelled sea-level estimate elsewhere. Check the source shown in each result.',
     'Feet / metres (MLLW), local clock', 'NOAA CO-OPS', 'https://tidesandcurrents.noaa.gov/'),
    ('/tools/weather/', 'conditions', 'Fishing Weather Forecast',
     'Read 7-day hourly wind speed, gusts, rain, sunrise/sunset, and NWS regional Small Craft Advisory thresholds.',
     'kt / mph, °F / °C, inHg / hPa', 'National Weather Service', 'https://www.weather.gov/'),
    ('/tools/fishing-calendar/', 'conditions', 'Fishing Calendar (2026–2027)',
     'View NASA new moon, full moon, spring tide, and neap tide dates converted into your local time zone.',
     'Local date/time, lunar phase', 'NASA / NOAA Ocean Service', 'https://oceanservice.noaa.gov/facts/springtide.html'),
    ('/tools/barometric-pressure-fishing-chart/', 'conditions', 'Barometric Pressure Chart & Converter',
     'Convert inHg, hPa/mb, and kPa against the 29.92 inHg (1013.25 hPa) standard and check NWS coastal wind warnings.',
     'inHg, hPa / mb, kPa, knots', 'NOAA JetStream & NWS', 'https://www.noaa.gov/jetstream/atmosphere/air-pressure'),
    ('/tools/fishing-knots/', 'tackle', 'Essential Fishing Knots Guide',
     'Filter 6 agency-sourced knots (Palomar, Improved Clinch, Uni, Double Uni, Blood, Surgeon’s Loop) with SVG steps.',
     'Mono, fluoro, braid, tippet', 'Utah DWR / NYSDEC / USFWS', 'https://dec.ny.gov/things-to-do/freshwater-fishing/learn-to-fish/fishing-knots'),
    ('/tools/fishing-rigs-chart/', 'tackle', 'Fishing Rigs Chart & Selector',
     'Compare 8 core freshwater and saltwater rigs (Texas, Carolina, Drop Shot, Fish-Finder, Slip Bobber, Bottom) with diagrams.',
     'Hook size, sinker oz, leader lb', 'TPWD / NYSDEC / FWC', 'https://tpwd.texas.gov/fishboat/fish/programs/fishrecords/'),
    ('/tools/fishing-hook-size-chart/', 'tackle', 'Fishing Hook Size Chart & Circle-Hook Rules',
     'Match #16 to 10/0 hook sizes to target species and check non-offset circle-hook regulations.',
     'Standard #16 to 10/0, mm gap', 'ASMFC / FWC / NOAA HMS', 'https://www.fisheries.noaa.gov/atlantic-highly-migratory-species/atlantic-highly-migratory-species-recreational-compliance-guides'),
    ('/tools/fishing-line-spool-calculator/', 'tackle', 'Fishing Line Spool Capacity Calculator',
     'Calculate reel spool capacity, braid-to-mono backing yardage, and IGFA 5-meter line-class compliance.',
     'Yards / metres, lb-test, mm', 'IGFA / Florida FWC', 'https://igfa.org/international-angling-rules/'),
    ('/tools/fishing-line-diameter-chart/', 'tackle', 'Fishing Line Diameter & Braid-to-Mono Chart',
     'Compare monofilament, fluorocarbon, and braided line diameters with exact NIST 25.4 mm/in conversions.',
     'in, mm, lb-test, IGFA kg', 'NIST / IGFA', 'https://www.nist.gov/pml/owm/metric-si/unit-conversion'),
    ('/tools/fishing-drag-calculator/', 'tackle', 'Fishing Reel Drag Calculator',
     'Compute 20%–33% breaking-strength drag tension at full and half spool in pounds, ounces, and kilograms.',
     'lb, oz, kg, % line rating', 'IGFA / NIST', 'https://www.nist.gov/pml/owm/metric-si/unit-conversion'),
    ('/tools/fishing-rod-power-action-chart/', 'tackle', 'Fishing Rod Power & Action Chart',
     'Match ultralight to heavy rod power and fast to slow action to lure weights, line classes, and species.',
     'Power (UL–XH), action, oz / lb', 'Minnesota DNR / NYSDEC', 'https://www.dnr.state.mn.us/fishing/index.html'),
    ('/tools/fishing-sinker-weight-chart/', 'tackle', 'Fishing Sinker Weight & Lead-Law Converter',
     'Convert split-shot sizes and sinker ounces to grams and grains, plus check state lead-tackle bans.',
     'oz, grams, grains, split-shot #', 'NIST / NH RSA 211:13-b / ME', 'https://www.wildlife.nh.gov/fishing-new-hampshire/lead-fishing-tackle-law'),
    ('/tools/fly-line-weight-chart/', 'tackle', 'Fly Line Weight & Tippet Size Chart',
     'Look up AFFTA 1-wt through 12-wt first-30-foot grain weights and 0X–8X tippet diameters for fly fishing.',
     'AFFTA wt, grains, 0X–8X, mm', 'PFBC / TPWD / NYSDEC', 'https://www.pa.gov/agencies/fishandboat/fishing/learn-to-fish.html'),
    ('/tools/fish-weight-calculator/', 'fish', 'Fish Weight Calculator (Length & Girth)',
     'Estimate catch-and-release fish weight from length and girth using Wisconsin DNR, SCDNR, and TPWD formulas.',
     'Inches / cm, pounds / kg', 'WI DNR / SCDNR / TPWD', 'https://dnr.wisconsin.gov/topic/Fishing/questions/weight.html'),
    ('/tools/how-to-measure-a-fish/', 'fish', 'How to Measure a Fish & Slot Checker',
     'Check Total Length, Fork Length, Lower Jaw Fork Length, and Curved Fork Length against legal slot limits.',
     'Inches, cm, mm (25.4 mm/in)', 'FWC / TPWD / 50 CFR 635.2', 'https://myfwc.com/fishing/saltwater/recreational/measuring/'),
    ('/tools/fish-fillet-yield-calculator/', 'fish', 'Fish Fillet Yield & Cooler Care Calculator',
     'Estimate skinless fillet and edible weight across 15 species from FAO Technical Paper 309 plus FDA safe storage.',
     'lb / kg, % yield, °F / hours', 'FAO Paper 309 & US FDA', 'https://www.fda.gov/food/buy-store-serve-safe-food/selecting-and-serving-fresh-and-frozen-seafood-safely'),
    ('/tools/fish-mercury-safe-eating-chart/', 'fish', 'FDA Fish Mercury Safe-Eating Chart',
     'Filter 62 FDA/EPA Best, Good, and Avoid seafood choices and calculate weekly raw serving portions by age.',
     'oz raw / week, servings', 'US FDA & US EPA', 'https://www.fda.gov/food/consumers/advice-about-eating-fish'),
    ('/tools/fish-water-temperature-chart/', 'fish', 'Fish Water Temperature Chart',
     'Compare spawning and active feeding temperature bands for freshwater species plus Montana Hoot Owl closures.',
     '°F / °C water temperature', 'FWC / MN DNR / MDC / MT FWP', 'https://fwp.mt.gov/news/current-closures-restrictions/waterbody-closures'),
    ('/tools/fish-barotrauma-descending-guide/', 'fish', 'Fish Barotrauma Depth & Descending Guide',
     'Calculate Boyle’s Law pressure expansion by capture depth and review federal/state descending-device laws.',
     'Feet / fathoms, atm pressure', '50 CFR 622 / FWC / ODFW', 'https://www.fisheries.noaa.gov/southeast/recreational-fishing/descending-devices'),
    ('/tools/ice-thickness-safety-chart/', 'safety', 'Safe Ice Thickness Chart & Checker',
     'Check Minnesota DNR clear-ice load thresholds, doubled white-ice adjustments, and cold-water safety gear.',
     'Inches / cm clear vs white ice', 'Minnesota DNR', 'https://www.dnr.state.mn.us/safety/ice/thickness.html'),
    ('/tools/fishing-boat-safety-checklist/', 'safety', 'USCG Fishing Boat Safety Checklist',
     'Build a federal safety equipment checklist by boat length (<16 to 65 ft), waterway, fuel system, and model year.',
     'Feet / metres, USCG CFR rules', 'USCG 33 CFR 175 / 46 USC 4312', 'https://uscgboating.org/recreational-boaters/federal-requirements-for-recreational-boats.php'),
]

CAT_LABELS = [
    ('all', 'All 21 tools'),
    ('conditions', 'Tides, weather & moon (4)'),
    ('tackle', 'Line, knots & tackle (9)'),
    ('fish', 'Fish size, yield & food safety (6)'),
    ('safety', 'Ice & boat safety (2)'),
]

FAQS = [
    ('Are all 21 Castward fishing calculators and charts free to use?',
     'Yes. Every calculator, unit converter, safety chart, and reference selector on Castward is free, runs directly in your browser without an account, and includes printable tables.'),
    ('Where do the numbers and rules in Castward tools come from?',
     'Every formula, threshold, and regulation links directly to its primary agency or technical standard, including NOAA CO-OPS, the National Weather Service, NASA lunar data, the U.S. Coast Guard (33 CFR Part 175 and Part 83), US FDA/EPA seafood advice, FAO Fisheries Technical Paper 309, NIST unit definitions, and state fish and wildlife agencies.'),
    ('Do Castward fishing calculators work offline on the water?',
     'Load your chosen reference page and its scripts before leaving your connection. Local calculations can then work in that open tab. Live weather, place searches, and fresh tide requests need a connection. Offline reopening is not guaranteed; save or print the reference table you need before your trip.'),
    ('Does Castward rate days as good or bad for fishing?',
     'No. Castward publishes measured astronomical moon phases (NASA), NOAA CO-OPS tide predictions, and National Weather Service wind and pressure thresholds without invented bite ratings or solunar scores.'),
    ('Where can I check local tide tables and state fishing licences?',
     'Use the 45-day NOAA Tide Charts directory (/tides/) for 272 coastal US stations and the 50-state & international Fishing Licences hub (/fishing-licenses/) for official resident and non-resident fees.'),
]


def install(pages, root, add):
    cards = []
    rows = []
    item_list = []
    for i, (url, cat, name, summary, units, src_label, src_url) in enumerate(TOOLS, 1):
        cards.append(
            f'<article class="panel cw-tool-card" data-tool-cat="{E(cat)}">'
            f'<span class="eyebrow">{E(cat.upper())}</span>'
            f'<h3><a href="{E(url)}">{E(name)}</a></h3>'
            f'<p>{E(summary)}</p>'
            f'<p class="small"><b>Units:</b> {E(units)} · <b>Source:</b> <a href="{E(src_url, quote=True)}" target="_blank" rel="noopener noreferrer">{E(src_label)}</a></p>'
            f'<a class="link" href="{E(url)}">Open tool ↗</a>'
            f'</article>'
        )
        rows.append(
            f'<tr>'
            f'<th scope="row"><a href="{E(url)}">{E(name)}</a></th>'
            f'<td>{E(cat.capitalize())}</td>'
            f'<td>{E(units)}</td>'
            f'<td><a href="{E(src_url, quote=True)}" target="_blank" rel="noopener noreferrer">{E(src_label)}</a></td>'
            f'</tr>'
        )
        item_list.append({
            '@type': 'ListItem',
            'position': i,
            'name': name,
            'url': 'https://castward.app' + url,
        })

    filter_btns = ''.join(
        f'<button type="button" class="chip{" active" if cid == "all" else ""}" data-tools-filter="{E(cid)}" aria-pressed="{"true" if cid == "all" else "false"}">{E(lbl)}</button>'
        for cid, lbl in CAT_LABELS
    )
    faq_html = ''.join(
        f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>'
        for q, a in FAQS
    )

    schema = {
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'CollectionPage',
                'name': TITLE,
                'description': DESC,
                'url': 'https://castward.app' + PATH,
                'dateModified': MODIFIED,
                'mainEntity': {
                    '@type': 'ItemList',
                    'numberOfItems': len(TOOLS),
                    'itemListElement': item_list,
                },
            },
            {
                '@type': 'BreadcrumbList',
                'itemListElement': [
                    {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': 'https://castward.app/'},
                    {'@type': 'ListItem', 'position': 2, 'name': 'Fishing Tools & Calculators', 'item': 'https://castward.app/tools/'},
                ],
            },
            {
                '@type': 'FAQPage',
                'mainEntity': [
                    {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                    for q, a in FAQS
                ],
            },
        ],
    }

    inline_js = (
        '<script>(function(){'
        'const btns=[...document.querySelectorAll("[data-tools-filter]")];'
        'const cards=[...document.querySelectorAll("[data-tool-cat]")];'
        'const out=document.getElementById("tools-hub-count");'
        'const search=document.getElementById("tools-hub-search");'
        'const empty=document.getElementById("tools-hub-empty");'
        'let cat="all";'
        'function update(){let n=0;'
        'const terms=search.value.toLowerCase().trim().split(/\\s+/).filter(Boolean);'
        'cards.forEach(c=>{const show=(cat==="all"||c.dataset.toolCat===cat)&&terms.every(t=>c.textContent.toLowerCase().includes(t));c.hidden=!show;if(show)n++;});'
        'empty.hidden=n!==0;'
        'if(out)out.textContent="Showing "+n+" of "+cards.length+" fishing tools";'
        '}'
        'btns.forEach(b=>b.addEventListener("click",()=>{'
        'cat=b.dataset.toolsFilter;'
        'btns.forEach(x=>{const on=x===b;x.classList.toggle("active",on);x.setAttribute("aria-pressed",String(on));});update();}));'
        'search.addEventListener("input",update);'
        'document.getElementById("tools-hub-reset").addEventListener("click",()=>{search.value="";btns[0].click();search.focus();});'
        '})();</script>'
    )

    body = (
        '<div class="wrap breadcrumbs"><a href="/">Home</a> / Fishing Tools &amp; Calculators</div>'
        '<div class="wrap page-intro">'
        '<span class="eyebrow">FIELD CALCULATORS &amp; REFERENCE CHARTS · UPDATED 2026-12-11</span>'
        '<h1>Free Fishing Calculators, Charts &amp; Field Tools</h1>'
        '<p>Find a fishing tool by task, unit, or source. These 21 free calculators and charts cover tackle, fish measurements, tides, weather, and safety references. Compare the inputs and sources below, then open the tool you need. NOAA station predictions cover supported U.S. locations; live weather and tide requests need an internet connection.</p>'
        '</div>'
        '<section class="section" style="padding-top:8px"><div class="wrap">'
        '<h2>Find the tool for your task</h2>'
        '<div class="filter-row"><label for="tools-hub-search">Search tools, units, or sources</label>'
        '<input id="tools-hub-search" type="search" placeholder="Try braid, NOAA, or mm" aria-controls="tools-hub-results" style="width:100%;max-width:36rem;min-height:44px;margin:8px 0;padding:10px">'
        '<button id="tools-hub-reset" type="button" class="chip">Reset filters</button>'
        '<div class="chips" role="group" aria-label="Filter fishing tools by category">'
        + filter_btns +
        '</div><p id="tools-hub-count" class="small" role="status" aria-live="polite">Showing 21 of 21 fishing tools</p></div>'
        '<p id="tools-hub-empty" hidden>No matching tool. Try a shorter search or reset the filters.</p>'
        '<div id="tools-hub-results" class="grid-3 cw-tools-grid">' + ''.join(cards) + '</div>'
        '<h2>What the source data can tell you</h2>'
        '<div class="field-table-scroll" role="region" tabindex="0" aria-label="Source coverage and limits">'
        '<table><thead><tr><th scope="col">Source</th><th scope="col">Useful data</th><th scope="col">Limit</th></tr></thead><tbody>'
        '<tr><th scope="row"><a href="https://tidesandcurrents.noaa.gov/">NOAA CO-OPS</a></th><td>U.S. station tide predictions and water levels</td><td>A station prediction does not describe every coastline. Check the station and datum.</td></tr>'
        '<tr><th scope="row"><a href="https://www.nist.gov/pml/owm/metric-si/unit-conversion">NIST</a></th><td>Unit conversion factors and rounding guidance</td><td>A unit conversion does not improve the precision of your original measurement.</td></tr>'
        '<tr><th scope="row"><a href="https://www.dnr.state.mn.us/safety/ice/thickness.html">Minnesota DNR</a></th><td>Ice thickness guidelines for new, clear ice</td><td>Thickness varies across a lake. The DNR does not measure lake ice thickness.</td></tr>'
        '</tbody></table></div>'
        '</div></section>'
        '<section class="section soft"><div class="wrap">'
        '<h2>Related Planning Directories</h2>'
        '<div class="grid-3">'
        '<article class="panel"><span class="eyebrow">272 COASTAL STATIONS</span><h3><a href="/tides/">45-Day NOAA Tide Charts</a></h3><p>Static 45-day high and low tide calendars for 272 NOAA CO-OPS stations across 23 coastal states.</p><a class="link" href="/tides/">Browse tide charts ↗</a></article>'
        '<article class="panel"><span class="eyebrow">50 US STATES &amp; WORLD</span><h3><a href="/fishing-licenses/">Fishing Licence Fee Finder</a></h3><p>Compare resident and non-resident licence prices, minimum ages, free fishing days, and official state links.</p><a class="link" href="/fishing-licenses/">Check licence fees ↗</a></article>'
        '<article class="panel"><span class="eyebrow">LOCAL TRIP FINDER</span><h3><a href="/near-me/">Fish Near Me Planner</a></h3><p>Enter any town to match nearby waters, a 7-day wind and rain outlook, gear checks, and state licence links.</p><a class="link" href="/near-me/">Open Fish Near Me ↗</a></article>'
        '</div></div></section>'
        '<section class="section"><div class="wrap">'
        '<h2>All 21 Castward Fishing Tools, Units &amp; Primary Data Sources</h2>'
        '<div class="field-table-scroll" role="region" tabindex="0" aria-label="Castward fishing tools comparison table">'
        '<table><thead><tr><th>Tool</th><th>Category</th><th>Units &amp; outputs</th><th>Primary data source</th></tr></thead>'
        '<tbody>' + ''.join(rows) + '</tbody></table></div>'
        '</div></section>'
        '<section class="section soft"><div class="wrap narrow">'
        '<h2>Frequently Asked Questions</h2>' + faq_html +
        '</div></section>'
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        + inline_js
        + '<script type="application/ld+json">' + json.dumps(schema).replace('</', '<\\/') + '</script>'
    )

    add(PATH, TITLE, DESC, body, 'tool')
    pages[PATH]['modified'] = MODIFIED
    return len(TOOLS)


def install_context_ribbons(pages, trip_paths):
    """Append a compact, task-matched Free Field Tools ribbon on species, trip, water, and licence pages."""
    species_links = [
        ('/tools/fish-weight-calculator/', '3D fish weight calculator', 'Length & girth'),
        ('/tools/fishing-rod-power-action-chart/', 'Rod power & action matcher', 'Power, action & line'),
        ('/tools/how-to-measure-a-fish/', 'Measure & slot checker', 'Total vs fork length'),
        ('/tools/fish-fillet-yield-calculator/', 'Fillet yield & cooler care', 'FAO / FDA'),
        ('/tools/fishing-knots/', '3D fishing knots guide', '6 step-by-step knots'),
        ('/tools/fishing-hook-size-chart/', 'Hook size & circle rules', '#16 to 10/0'),
    ]
    trip_base = [
        ('/tools/weather/', '7-day fishing weather', 'Wind, pressure, rain'),
        ('/tools/fishing-knots/', 'Fishing knots guide', '6 SVG knots'),
        ('/tools/fishing-rigs-chart/', 'Fishing rigs selector', '8 core rigs'),
        ('/fishing-licenses/', 'Official licence fees', '50 states & world'),
        ('/tools/', 'All 21 free tools', 'No account needed'),
    ]
    licence_links = [
        ('/near-me/', 'Fish near me planner', 'Local waters + forecast'),
        ('/tools/weather/', '7-day fishing weather', 'Wind & barometric'),
        ('/tides/', '45-day NOAA tide charts', '272 coastal stations'),
        ('/tools/how-to-measure-a-fish/', 'Measure & slot checker', 'Legal length guide'),
        ('/tools/fishing-knots/', 'Fishing knots guide', '6 SVG knots'),
        ('/tools/', 'All 21 free tools', 'Calculators & charts'),
    ]

    def _render(eyebrow, heading, links):
        items = ''.join(
            f'<a class="cw-ctx-tool" href="{E(u, quote=True)}"><b>{E(name)}</b><span>{E(meta)}</span></a>'
            for u, name, meta in links
        )
        return (
            '<section class="wrap section cw-context-tools" aria-label="Free fishing tools">'
            f'<div class="section-head"><div><span class="eyebrow">{E(eyebrow)}</span><h2>{E(heading)}</h2></div>'
            '<a class="link" href="/tools/">All 21 free tools ↗</a></div>'
            f'<div class="cw-ctx-tools-grid">{items}</div>'
            '</section>'
        )

    species_html = _render('FREE FIELD TOOLS · NO ACCOUNT', 'Free tools for this species', species_links)
    licence_html = _render('FREE FIELD TOOLS · NO ACCOUNT', 'Plan the rest of your trip free', licence_links)
    count = 0
    for path, p in pages.items():
        if p.get('redirectTo') or p.get('noindex') or 'cw-context-tools' in p.get('body', ''):
            continue
        if path.startswith('/species/') and path != '/species/':
            p['body'] += species_html
            count += 1
        elif path.startswith('/fishing-licenses/') and path != '/fishing-licenses/':
            p['body'] += licence_html
            count += 1
        elif path in trip_paths or (path.startswith('/environments/') and path != '/environments/') or (path.startswith('/trip-types/') and path != '/trip-types/'):
            low = path.lower()
            extra = (
                ('/tools/ice-thickness-safety-chart/', 'Safe ice thickness checker', 'MN DNR clear vs white ice')
                if 'ice' in low else
                ('/tools/tides/', 'Live NOAA tide lookup', 'Stations & sea level')
                if any(k in low for k in ('coast', 'offshore', 'salt', 'estuar', 'mangrove', 'flat', 'surf', 'keys', 'bay', 'sound', 'gulf', 'ocean', 'reef', 'inshore')) else
                ('/tools/fish-water-temperature-chart/', 'Fish water temp chart', 'Feeding & spawn bands')
            )
            p['body'] += _render('FREE FIELD TOOLS · NO ACCOUNT', 'Free field tools for this water', [extra] + trip_base)
            count += 1
    return count
