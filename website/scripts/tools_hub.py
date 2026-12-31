"""Authoritative /tools/ hub indexing all 23 Castward fishing calculators, charts, quizzes, and field tools."""
import json
from html import escape as E
from urllib.parse import urlencode
from affiliate_expansion import render_share_bar
from benchmarks_dataset import CSV_PATH, JSON_PATH, build_dataset

PATH = '/tools/'
MODIFIED = '2026-12-29'
TITLE = 'Fishing Calculators, Charts & Field Tools | Castward'
DESC = 'Browse 23 free fishing calculators, interactive bite predictor, physics quiz, safety charts, tide tools, and licence finders built from NOAA, USCG, FDA, FAO, and state DNR data.'

TOOLS = [
    # (path, category, name, summary, units, source_label, source_url)
    ('/play/', 'simulator', 'Cast & Catch 5.0 — Browser Fishing Simulator',
     'Play free in your browser with no download: live sonar scope, dynamic tide & barometer fronts, active lure cadences, knot & drag presets, 3-stage Angler Cup tournament, 90s Daily Derby, and 34 real species.',
     '34 species, 6 waters, live sonar', 'Castward / FishBase', 'https://castward.app/play/'),
    ('/tools/tide-moon-bite-predictor/', 'conditions', 'Tide, Moon & Current Bite Predictor (0–100)',
     'Score your 0–100 bite window (A+ to F) from moon phase, tidal flow, barometer trend, water temp, and water type—with a tactical lure playbook, embeddable widget, and 1200×630 PNG Bite Card.',
     '0–100 score, A+–F, °F/°C, PNG card', 'NOAA / NASA / FWC', 'https://oceanservice.noaa.gov/facts/springtide.html'),
    ('/tools/free-fishing-days-2027/', 'conditions', '2027 US License & Free-Fishing-Day Finder (All 50 States)',
     'Filter all 50 US states by freshwater or saltwater access, compare 2026–2027 resident and non-resident fees, check 2027 Free Fishing Days & youth/senior exemptions, and calculate 1–6 angler weekend trip costs.',
     '50 states, USD, 1–6 anglers', '50 State DNR / F&W Agencies', 'https://myfwc.com/license/recreational/freshwater-fishing/'),
    ('/tools/angler-iq-quiz/', 'tackle', 'Angler IQ Fishing Physics Quiz (0–100)',
     'Test 7 real fishing physics scenarios—12-lb drag, high-sticking, red lure depth, jumping bass, FG knots, bank sound, and half-spool torque—for a 1200×630 PNG Rank Badge.',
     '0–100 IQ, 5 ranks, PNG badge', 'IGFA / NOAA / NIST', 'https://igfa.org/international-angling-rules/'),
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
    ('all', 'All 25 tools'),
    ('simulator', 'Interactive Simulator (1)'),
    ('conditions', 'Tides, weather, licences & moon (6)'),
    ('tackle', 'Line, knots, physics & tackle (10)'),
    ('fish', 'Fish size, yield & food safety (6)'),
    ('safety', 'Ice & boat safety (2)'),
]

FAQS = [
    ('Are all 23 Castward fishing calculators and charts free to use?',
     'Yes. Every calculator, unit converter, safety chart, and reference selector on Castward is free, runs directly in your browser without an account, and includes printable tables.'),
    ('Where do the numbers and rules in Castward tools come from?',
     'Every formula, threshold, and regulation links directly to its primary agency or technical standard, including NOAA CO-OPS, the National Weather Service, NASA lunar data, the U.S. Coast Guard (33 CFR Part 175 and Part 83), US FDA/EPA seafood advice, FAO Fisheries Technical Paper 309, NIST unit definitions, and state fish and wildlife agencies.'),
    ('Do Castward fishing calculators work offline on the water?',
     'Load your chosen reference page and its scripts before leaving your connection. Local calculations can then work in that open tab. Live weather, place searches, and fresh tide requests need a connection. Offline reopening is not guaranteed; save or print the reference table you need before your trip.'),
    ('Does Castward invent astrological bite ratings on tide tables?',
     'No. NOAA tide tables and the 2026–2027 NASA moon calendar publish raw astronomical and station measurements, while our Tide, Moon & Current Bite Predictor scores transparent, deterministic physical drivers (current velocity, spring/neap tidal range, barometric pressure trend, and ectotherm water-temperature metabolism).'),
    ('Where can I check local tide tables and state fishing licences?',
     'Use the 45-day NOAA Tide Charts directory (/tides/) for 272 coastal US stations and the 50-state & international Fishing Licences hub (/fishing-licenses/) for official resident and non-resident fees.'),
]


TACKLE_CHECKLISTS = {
    'freshwater': [
        ('Fishing licence & local lake regulation summary', 'waterproof fishing license holder lanyard', 'license-holder'),
        ('8-15 lb braided mainline + 8-12 lb fluorocarbon leader', 'PowerPro braided fishing line 15 lb', 'fw-braid'),
        ('Assorted #2 to 3/0 offset worm, drop-shot & jig hooks', 'Gamakatsu offset EWG bass hook assortment', 'fw-hooks'),
        ('Split-shot & tungsten bullet sinkers (1/16-3/8 oz)', 'tungsten bullet worm weights fishing kit', 'fw-weights'),
        ('Needle-nose pliers, line nippers & hemostat', 'stainless fishing pliers line cutter lanyard', 'fw-pliers'),
        ('Digital fish scale & 24-inch bump board', 'Rapala digital fishing scale bump board', 'fw-scale'),
        ('Polarized amber/copper sunglasses & sunscreen', 'polarized fishing sunglasses copper lens', 'fw-glasses'),
    ],
    'inshore': [
        ('State saltwater licence / marine registry confirmation', 'waterproof fishing license pouch', 'inshore-license'),
        ('15-20 lb braid + 20-30 lb fluorocarbon leader spool', 'Seaguar Blue Label fluorocarbon leader 20 lb', 'inshore-leader'),
        ('Non-offset inline circle hooks (1/0-4/0) & jigheads', 'Owner Mutu Light inline circle hooks saltwater', 'inshore-circle'),
        ('Egg & pyramid sinkers (1/2-3 oz) + barrel swivels', 'saltwater pyramid egg sinker fishing rig kit', 'inshore-sinkers'),
        ('Corrosion-resistant aluminum pliers & braid cutters', 'saltwater aluminum fishing pliers braid cutter', 'inshore-pliers'),
        ('Rubber-coated landing net & dehooker tool', 'rubber mesh saltwater landing net', 'inshore-net'),
        ('Polarized blue/green mirror sunglasses & UPF sun hoody', 'polarized saltwater fishing sunglasses blue mirror', 'inshore-glasses'),
    ],
    'ice': [
        ('Ice safety picks, throw rope & spud bar (check MN DNR depth)', 'ice fishing safety picks retractable', 'ice-picks'),
        ('Ice cleat boot traction & insulated waterproof boots', 'ice fishing cleats traction crampons boots', 'ice-cleats'),
        ('4-6 lb fluorocarbon/ice line + light jigging combo', 'ice fishing rod reel combo fluorocarbon line', 'ice-combo'),
        ('Tungsten jigs (3-5 mm) & rattle spoons', 'tungsten ice fishing jig assortment kit', 'ice-jigs'),
        ('Ice scoop / skimmer & insulated bait bucket', 'stainless ice fishing skimmer scoop', 'ice-scoop'),
        ('200-250 g/m² merino base layers & windproof bib', 'merino wool 250 thermal base layer winter', 'ice-merino'),
        ('Headlamp with cold-weather spare batteries', 'waterproof LED headlamp fishing', 'ice-headlamp'),
    ],
    'offshore': [
        ('HMS / coastal reef permit & barotrauma descending device', 'SeaQualizer fish descending device barotrauma', 'offshore-descend'),
        ('50-80 lb hollow/solid braid + 60-100 lb fluoro wind-on', 'PowerPro 65 lb braided fishing line 500 yard', 'offshore-braid'),
        ('Heavy non-offset circle hooks (6/0-10/0) & crimps', 'Mustad Demon Perfect inline circle hooks 8/0', 'offshore-hooks'),
        ('Spring or digital drag scale (verify 25-33% strike drag)', '50 lb digital fishing drag scale', 'offshore-scale'),
        ('Heavy-duty crimping pliers, rigging knife & gloves', 'offshore fishing crimping pliers kit', 'offshore-crimps'),
        ('USCG Type I/II PFDs, VHF radio & visual distress signals', 'USCG approved offshore life jacket Type I', 'offshore-pfd'),
        ('Insulated fish kill bag & saltwater ice blocks', 'insulated offshore fish kill bag', 'offshore-bag'),
    ],
}


def _tackle_checklist_panels():
    panels = []
    for idx, (pid, items) in enumerate(TACKLE_CHECKLISTS.items()):
        lis = []
        for i, (label, query, slug) in enumerate(items):
            href = 'https://www.amazon.com/s?' + urlencode({
                'k': query,
                'tag': 'mediaatlas08-20',
                'ascsubtag': f'castward_tools_tc_{slug}',
            })
            cid = f'cw-tc-{pid}-{i}'
            lis.append(
                '<li style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;padding:10px 12px;border:1px solid var(--line,#d8d4c8);border-radius:10px;background:#fff">'
                f'<label for="{cid}" style="display:flex;align-items:center;gap:10px;cursor:pointer;flex:1 1 220px">'
                f'<input id="{cid}" type="checkbox" style="width:18px;height:18px;accent-color:#173a2f;flex:0 0 auto">'
                f'<span class="cw-tc-name">{E(label)}</span></label>'
                f'<a class="link small" href="{E(href, quote=True)}" target="_blank" '
                f'rel="sponsored nofollow noopener noreferrer" data-outbound="shopping" '
                f'data-amz-product="tc-{E(slug, quote=True)}" data-track-src="amz:tc-{E(slug, quote=True)}">Gear options ↗</a>'
                '</li>'
            )
        hidden = '' if idx == 0 else ' hidden'
        panels.append(
            f'<ul data-tackle-panel="{E(pid)}"{hidden} style="list-style:none;margin:0;padding:0;display:grid;gap:8px">'
            + ''.join(lis) +
            '</ul>'
        )
    return ''.join(panels)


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

    benchmarks = build_dataset(root)
    bsum = benchmarks['summary']
    drag_by_lb = {r['weakest_line_lb']: r for r in benchmarks['reel_drag_benchmarks']}
    diam_by_lb = {r['lb_test']: r for r in benchmarks['line_diameter_benchmarks']}
    bench_lbs = [6, 10, 12, 15, 20, 30, 50, 80]
    line_drag_rows = []
    for lb in bench_lbs:
        dm = diam_by_lb.get(lb, {})
        dr = drag_by_lb.get(lb, {})
        mono_s = f"{dm['mono_mm']:.2f} mm" if dm.get('mono_mm') else '—'
        braid_s = f"{dm['braid_mm']:.2f} mm" if dm.get('braid_mm') else '—'
        eq_s = dm.get('braid_mono_diameter_equivalent') or '—'
        d25 = f"{dr['drag_25pct_lb']:.2f} lb" if dr else '—'
        d33 = f"{dr['drag_33pct_lb']:.2f} lb" if dr else '—'
        d50 = f"{dr['half_spool_effective_drag_at_25pct_base_lb']:.2f} lb" if dr else '—'
        line_drag_rows.append(
            f'<tr><th scope="row" class="cw-mono">{lb} lb</th>'
            f'<td class="cw-mono">{E(mono_s)}</td>'
            f'<td class="cw-mono">{E(braid_s)}</td>'
            f'<td>{E(eq_s)}</td>'
            f'<td class="cw-mono">{E(d25)}</td>'
            f'<td class="cw-mono">{E(d33)}</td>'
            f'<td class="cw-mono">{E(d50)}</td></tr>'
        )
    knot_rows = ''.join(
        f'<tr><th scope="row"><a href="/tools/fishing-knots/">{E(k["knot"])}</a></th>'
        f'<td>{E(k["line_types"])}</td>'
        f'<td>{E(k["best_use"])}</td>'
        f'<td><a href="{E(k["source_url"], quote=True)}" target="_blank" rel="noopener noreferrer">{E(k["primary_agency"])}</a></td></tr>'
        for k in benchmarks['agency_knot_benchmarks']
    )

    embed_options = [
        ('/tools/tide-moon-bite-predictor/embed/', 'Tide, Moon & Current Bite Predictor Widget (Compact 0–100)'),
        ('/tools/free-fishing-days-2027/', '2027 US Fishing License & Free-Fishing-Day Finder (50 States)'),
        ('/tools/angler-iq-quiz/', 'Angler IQ Fishing Physics Quiz (0–100 + PNG Badge)'),
        ('/tools/fishing-drag-calculator/', 'Fishing Reel Drag Calculator'),
        ('/tools/fishing-knots/', 'Essential Fishing Knots Selector & 3D Guide'),
        ('/tools/fish-weight-calculator/', 'Fish Weight Calculator (Length & Girth)'),
        ('/tools/fishing-line-spool-calculator/', 'Fishing Line Spool & Backing Calculator'),
        ('/tools/fishing-rigs-chart/', 'Fishing Rigs Chart & Selector'),
        ('/fishing-licenses/non-resident-prices/', '50-State Non-Resident License Cost Calculator'),
        ('/fishing-licenses/free-fishing-days/', 'US Free Fishing Days 2027 Finder'),
        ('/tools/fishing-calendar/', 'Fishing Calendar 2026 and 2027'),
        ('/tools/how-to-measure-a-fish/', 'Fish Measurement and Slot Checker'),
        ('/tools/fishing-line-diameter-chart/', 'Fishing Line Diameter Chart'),
        ('/tools/fishing-hook-size-chart/', 'Fishing Hook Size Chart'),
        ('/tools/ice-thickness-safety-chart/', 'Ice Thickness Safety Chart'),
    ]
    embed_select_html = ''.join(
        f'<option value="{E(u, quote=True)}">{E(lbl)}</option>'
        for u, lbl in embed_options
    )
    default_embed_url = 'https://castward.app' + embed_options[0][0]
    default_attr_url = default_embed_url.replace('/embed/', '/')
    default_embed_title = embed_options[0][1]
    default_embed_code = (
        f'<iframe src="{default_embed_url}" width="100%" height="540" '
        f'style="border:1px solid #d8d4c8;border-radius:12px;" loading="lazy" '
        f'title="{default_embed_title}"></iframe>'
        f'<p style="font-size:12px;margin-top:6px;">Powered by '
        f'<a href="{default_attr_url}">{default_embed_title} — Castward</a></p>'
    )

    hub_gear = [
        ('Rapala Touch Screen Digital Fish & Drag Scale (50 lb)', 'Rapala digital fishing scale 50 lb drag', 'Verifies reel strike drag through your rod guides and locks exact catch weights on the boat or bank.', 'digital-drag-scale'),
        ('PowerPro Spectra Braided Mainline (15–30 lb)', 'PowerPro Spectra braided fishing line 300 yard', 'Consistent thin-diameter braid for higher spool capacity and crisp Palomar or Double Uni knots.', 'braided-mainline'),
        ('Seaguar Blue Label Fluorocarbon Leader', 'Seaguar Blue Label fluorocarbon fishing leader', 'Abrasion-resistant 100% fluorocarbon leader matched to rocks, docks, and clear coastal water.', 'fluoro-leader'),
        ('Stainless Braid-Cutting Line Nippers & Pliers', 'stainless fishing pliers braid line cutter lanyard', 'Flush-cuts braided tag ends cleanly and unhooks barbless or circle hooks without bending wire.', 'braid-pliers'),
    ]
    hub_gear_cards = []
    for gname, gquery, gwhy, gslug in hub_gear:
        ghref = 'https://www.amazon.com/s?' + urlencode({
            'k': gquery,
            'tag': 'mediaatlas08-20',
            'ascsubtag': f'castward_tools_{gslug}',
        })
        hub_gear_cards.append(
            '<article class="cw-calc-cta-card">'
            f'<div><span class="eyebrow">FIELD BENCHMARK KIT</span><h3>{E(gname)}</h3><p>{E(gwhy)}</p></div>'
            f'<a class="cw-calc-cta-btn" href="{E(ghref, quote=True)}" target="_blank" '
            f'rel="sponsored nofollow noopener noreferrer" data-outbound="shopping" '
            f'data-amz-product="{E(gslug, quote=True)}" data-track-src="amz:{E(gslug, quote=True)}">Check Price on Amazon ↗</a>'
            '</article>'
        )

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
        'const eSel=document.getElementById("cw-hub-embed-select"),eCode=document.getElementById("cw-hub-embed-code"),eCopy=document.getElementById("cw-hub-embed-copy"),eStat=document.getElementById("cw-hub-embed-status");'
        'if(eSel&&eCode){'
        'function syncEmbed(){const opt=eSel.options[eSel.selectedIndex];const url="https://castward.app"+eSel.value;const attrUrl=url.replace("/embed/","/");const h=url.indexOf("/embed/")>-1?540:720;const t=opt?opt.text:"Castward Fishing Tool";'
        'eCode.textContent=\'<iframe src="\'+url+\'" width="100%" height="\'+h+\'" style="border:1px solid #d8d4c8;border-radius:12px;" loading="lazy" title="\'+t+\'"></iframe><p style="font-size:12px;margin-top:6px;">Powered by <a href="\'+attrUrl+\'">\'+t+\' — Castward</a></p>\';}'
        'eSel.addEventListener("change",syncEmbed);'
        'if(eCopy)eCopy.addEventListener("click",()=>{const txt=eCode.textContent||"";'
        'function done(){eCopy.textContent="Copied embed HTML";if(eStat)eStat.textContent="Dofollow iframe snippet copied to clipboard.";setTimeout(()=>{eCopy.textContent="Copy embed HTML";if(eStat)eStat.textContent="";},2400);}'
        'if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(done).catch(()=>{const a=document.createElement("textarea");a.value=txt;document.body.appendChild(a);a.select();document.execCommand("copy");document.body.removeChild(a);done();});}'
        'else{const a=document.createElement("textarea");a.value=txt;document.body.appendChild(a);a.select();document.execCommand("copy");document.body.removeChild(a);done();}});}'
        'const tBtns=[...document.querySelectorAll("[data-tackle-tab]")];'
        'const tLists=[...document.querySelectorAll("[data-tackle-panel]")];'
        'const tStat=document.getElementById("cw-tackle-status");'
        'const tCopy=document.getElementById("cw-tackle-copy");'
        'const tPrint=document.getElementById("cw-tackle-print");'
        'const tReset=document.getElementById("cw-tackle-reset");'
        'let activeProfile="freshwater";'
        'function syncTackle(){const p=document.querySelector(\'[data-tackle-panel="\'+activeProfile+\'"]\');if(!p)return;'
        'const cbs=[...p.querySelectorAll("input[type=checkbox]")];const done=cbs.filter(c=>c.checked).length;'
        'if(tStat)tStat.textContent=done+" of "+cbs.length+" essentials packed ("+activeProfile.replace("-"," ")+")";}'
        'tBtns.forEach(b=>b.addEventListener("click",()=>{activeProfile=b.dataset.tackleTab;'
        'tBtns.forEach(x=>{const on=x===b;x.classList.toggle("active",on);x.setAttribute("aria-pressed",String(on));});'
        'tLists.forEach(l=>{l.hidden=l.dataset.tacklePanel!==activeProfile;});syncTackle();}));'
        'tLists.forEach(l=>l.addEventListener("change",syncTackle));'
        'if(tReset)tReset.addEventListener("click",()=>{const p=document.querySelector(\'[data-tackle-panel="\'+activeProfile+\'"]\');'
        'if(p)p.querySelectorAll("input[type=checkbox]").forEach(c=>{c.checked=false;});syncTackle();});'
        'if(tCopy)tCopy.addEventListener("click",()=>{const p=document.querySelector(\'[data-tackle-panel="\'+activeProfile+\'"]\');if(!p)return;'
        'const lines=[...p.querySelectorAll("li")].map(li=>{const cb=li.querySelector("input");const lbl=li.querySelector(".cw-tc-name");return (cb&&cb.checked?"[x] ":"[ ] ")+(lbl?lbl.textContent.trim():"");});'
        'const txt="Castward Tackle Box Checklist ("+activeProfile+")\\n"+lines.join("\\n")+"\\nhttps://castward.app/tools/#tackle-checklist";'
        'function ok(){tCopy.textContent="Copied checklist";setTimeout(()=>{tCopy.textContent="Copy checklist";},2200);}'
        'if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(ok).catch(()=>{const a=document.createElement("textarea");a.value=txt;document.body.appendChild(a);a.select();document.execCommand("copy");document.body.removeChild(a);ok();});}'
        'else{const a=document.createElement("textarea");a.value=txt;document.body.appendChild(a);a.select();document.execCommand("copy");document.body.removeChild(a);ok();}});'
        'if(tPrint)tPrint.addEventListener("click",()=>window.print());'
        'syncTackle();'
        '})();</script>'
    )

    body = (
        '<div class="wrap breadcrumbs"><a href="/">Home</a> / Fishing Tools &amp; Calculators</div>'
        '<section class="section" style="padding-top:12px;padding-bottom:12px"><div class="wrap">'
        '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:24px;align-items:center;background:#fff;border:1px solid var(--line,#d8d4c8);border-radius:20px;overflow:hidden;box-shadow:0 4px 20px rgba(11,37,58,.06)">'
        '<div style="padding:28px 28px 28px 30px">'
        f'<span class="eyebrow">FIELD CALCULATORS &amp; 2026 BENCHMARKS · UPDATED {MODIFIED}</span>'
        '<h1 style="margin:10px 0 12px">Free Fishing Calculators, Charts &amp; Field Tools</h1>'
        '<div class="geo-answer-box" style="margin:0 0 16px;padding:12px 14px;background:#f7f7ef;border-left:4px solid #173a2f;border-radius:8px;font-size:.96rem;line-height:1.5">'
        '<strong>Direct answer:</strong> Castward provides 23 free browser fishing calculators, a Tide, Moon &amp; Current Bite Predictor, an interactive Angler IQ physics quiz, and reference charts built directly from NOAA CO-OPS tide data, National Weather Service marine alerts, IGFA line classes, NIST SP 811 unit conversions, USCG 33 CFR 175 rules, FDA/EPA mercury tables, and all 50 US state wildlife agencies — with downloadable 2026 CSV/JSON benchmarks and zero account walls.'
        '</div>'
        '<div class="cw-tools-jump" style="display:flex;flex-wrap:wrap;gap:10px">'
        '<a class="btn cw-cta-coral small" href="#tools-hub-results">Browse All Tools ↓</a>'
        '<a class="btn outline small" href="/play/">Play Cast &amp; Catch 5.0 ↗</a>'
        '<a class="btn outline small" href="#tackle-checklist">Tackle Checklist</a>'
        '<a class="btn outline small" href="#benchmarks-dataset">2026 CSV / JSON</a>'
        '<a class="btn outline small" href="#embed-calculator">Embed &lt;/&gt;</a>'
        '</div></div>'
        '<div style="position:relative;min-height:250px;height:100%">'
        '<img src="/media/tools-hero-coastal-rig.webp" alt="Spinning reel, moss-teal braided fishing line spool, brass compass, and crankbait on weathered cedar dock planks at dawn" width="1280" height="720" fetchpriority="high" style="width:100%;height:100%;object-fit:cover;display:block">'
        '</div></div>'
        '</div></section>'
        '<section class="section" style="padding-top:8px"><div class="wrap">'
        '<h2>Find the tool for your task</h2>'
        '<div class="filter-row"><label for="tools-hub-search">Search tools, units, or sources</label>'
        '<input id="tools-hub-search" type="search" placeholder="Try braid, NOAA, or mm" aria-controls="tools-hub-results" style="width:100%;max-width:36rem;min-height:44px;margin:8px 0;padding:10px">'
        '<button id="tools-hub-reset" type="button" class="chip">Reset filters</button>'
        '<div class="chips" role="group" aria-label="Filter fishing tools by category">'
        + filter_btns +
        '</div><p id="tools-hub-count" class="small" role="status" aria-live="polite">Showing 23 of 23 fishing tools</p></div>'
        '<p id="tools-hub-empty" hidden>No matching tool. Try a shorter search or reset the filters.</p>'
        '<div id="tools-hub-results" class="grid-3 cw-tools-grid">' + ''.join(cards) + '</div>'
        '</div></section>'
        '<section class="section soft" id="benchmarks-dataset"><div class="wrap cw-dataset-hub">'
        '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:22px;align-items:center;margin-bottom:22px">'
        '<div>'
        f'<span class="eyebrow">CITABLE SOURCE OF TRUTH · VERIFIED {E(bsum["latest_verified_date"])}</span>'
        '<h2 style="margin:8px 0 10px">Castward 2026 Fishing Benchmarks Dataset (CSV &amp; JSON)</h2>'
        '<p style="margin:0 0 16px">Primary-sourced reference figures compiled directly from all 50 US state fish &amp; wildlife agencies, IGFA line-class rules, NIST SP 811 unit standards, and state/federal knot guides. Free to cite and download under CC BY 4.0.</p>'
        '<div class="cw-dataset-downloads">'
        f'<a class="btn cw-cta-coral" href="{CSV_PATH}" download>Download CSV Dataset ↓</a>'
        f'<a class="btn outline" href="{JSON_PATH}" download>Download JSON Dataset ↓</a>'
        '<a class="btn outline" href="/data/2026-2030-fishing-and-marine-timeline/">2026–2030 Marine &amp; Telemetry Timeline ↗</a>'
        '<a class="btn outline" href="https://github.com/owensto/fishing-line-knot-and-drag-reference-data" target="_blank" rel="noopener">GitHub Open Data (CC0) ↗</a>'
        '</div></div>'
        '<figure style="margin:0;border-radius:16px;overflow:hidden;border:1px solid var(--line,#d8d4c8);background:#0b253a">'
        '<img src="/media/tools-bass-underwater.webp" alt="Crystal-clear underwater view of a largemouth bass cruising submerged timber in sunlit spring water" width="1280" height="720" loading="lazy" style="width:100%;height:220px;object-fit:cover;display:block">'
        '</figure></div>'
        '<div class="cw-dataset-metrics">'
        f'<div class="cw-metric-tile"><span>US States Covered</span><strong class="cw-mono">{bsum["us_states_count"]}</strong><small>Official state DNR schedules</small></div>'
        f'<div class="cw-metric-tile"><span>3-Day Non-Resident Median</span><strong class="cw-mono">${bsum["nonresident_3day_median_usd"]:.2f}</strong><small>Range ${bsum["nonresident_3day_min_usd"]:.2f} ({E(bsum["nonresident_3day_min_state"])}) – ${bsum["nonresident_3day_max_usd"]:.2f} ({E(bsum["nonresident_3day_max_state"])})</small></div>'
        f'<div class="cw-metric-tile"><span>7-Day Non-Resident Median</span><strong class="cw-mono">${bsum["nonresident_7day_median_usd"]:.2f}</strong><small>Range ${bsum["nonresident_7day_min_usd"]:.2f} – ${bsum["nonresident_7day_max_usd"]:.2f}</small></div>'
        f'<div class="cw-metric-tile"><span>Annual Non-Resident Median</span><strong class="cw-mono">${bsum["nonresident_annual_median_usd"]:.2f}</strong><small>{bsum["free_fishing_day_states_count"]} states hold free fishing days</small></div>'
        '</div>'
        '<h3>US 50-State Non-Resident License Fee Summary (2026)</h3>'
        '<p class="small">Full 50-state row-by-row agency schedule and interactive comparator: <a class="link" href="/fishing-licenses/non-resident-prices/">50-State Non-Resident License Prices ↗</a> · <a class="link" href="/fishing-licenses/free-fishing-days/">Free Fishing Days 2027 ↗</a></p>'
        '<div class="field-table-scroll" role="region" tabindex="0" aria-label="US 50-state non-resident fishing license benchmark summary">'
        '<table><thead><tr><th scope="col">Trip Term</th><th scope="col">Lowest State</th><th scope="col">50-State Median</th><th scope="col">Highest State</th><th scope="col">Primary Source</th></tr></thead><tbody>'
        f'<tr><th scope="row">3-Day Weekend</th><td class="cw-mono">${bsum["nonresident_3day_min_usd"]:.2f} ({E(bsum["nonresident_3day_min_state"])})</td><td class="cw-mono">${bsum["nonresident_3day_median_usd"]:.2f}</td><td class="cw-mono">${bsum["nonresident_3day_max_usd"]:.2f} ({E(bsum["nonresident_3day_max_state"])})</td><td>State fish &amp; wildlife agencies</td></tr>'
        f'<tr><th scope="row">7-Day Week</th><td class="cw-mono">${bsum["nonresident_7day_min_usd"]:.2f} ({E(bsum["nonresident_7day_min_state"])})</td><td class="cw-mono">${bsum["nonresident_7day_median_usd"]:.2f}</td><td class="cw-mono">${bsum["nonresident_7day_max_usd"]:.2f} ({E(bsum["nonresident_7day_max_state"])})</td><td>State fish &amp; wildlife agencies</td></tr>'
        f'<tr><th scope="row">Full Year (Annual)</th><td class="cw-mono">${bsum["nonresident_annual_min_usd"]:.2f} ({E(bsum["nonresident_annual_min_state"])})</td><td class="cw-mono">${bsum["nonresident_annual_median_usd"]:.2f}</td><td class="cw-mono">${bsum["nonresident_annual_max_usd"]:.2f} ({E(bsum["nonresident_annual_max_state"])})</td><td>State fish &amp; wildlife agencies</td></tr>'
        '</tbody></table></div>'
        '<details style="margin-top:16px;background:#fff;border:1px solid var(--line,#d8d4c8);border-radius:14px;padding:14px 18px">'
        '<summary style="cursor:pointer;font-weight:700;font-size:1rem">Line Diameter, Braid-to-Mono &amp; Strike Drag Benchmarks (IGFA / NIST SP 811)</summary>'
        '<div class="field-table-scroll" role="region" tabindex="0" aria-label="Line diameter and strike drag benchmarks" style="margin-top:12px">'
        '<table><thead><tr><th scope="col">Line Rating</th><th scope="col">Mono (mm)</th><th scope="col">Braid (mm)</th><th scope="col">Braid = Mono Equiv.</th><th scope="col">25% Drag</th><th scope="col">33% Drag</th><th scope="col">Half-Spool (25% Base)</th></tr></thead><tbody>'
        + ''.join(line_drag_rows) +
        '</tbody></table></div></details>'
        '<details style="margin-top:12px;background:#fff;border:1px solid var(--line,#d8d4c8);border-radius:14px;padding:14px 18px">'
        '<summary style="cursor:pointer;font-weight:700;font-size:1rem">Agency-Verified Core Fishing Knots (Utah DWR, USFWS, NJDEP, Iowa DNR, NYSDEC)</summary>'
        '<div class="field-table-scroll" role="region" tabindex="0" aria-label="Agency verified fishing knots" style="margin-top:12px">'
        '<table><thead><tr><th scope="col">Knot</th><th scope="col">Line Compatibility</th><th scope="col">Primary Application</th><th scope="col">Primary Agency Guides</th></tr></thead><tbody>'
        + knot_rows +
        '</tbody></table></div></details>'
        '</div></section>'
        '<section class="section" id="embed-calculator"><div class="wrap">'
        + render_share_bar(PATH, TITLE) +
        '<div class="cw-hub-embed">'
        '<span class="eyebrow">FREE EMBEDDABLE WIDGET · DOFOLLOW ATTRIBUTION</span>'
        '<h2>Embed a Castward fishing calculator on your site or club page</h2>'
        '<p>Select any free Castward calculator below and copy the responsive iframe snippet for your fishing blog, charter page, marina site, or angler forum.</p>'
        '<div class="cw-hub-embed-bar">'
        '<label for="cw-hub-embed-select" style="max-width:100%;min-width:0;flex:1 1 240px">Choose calculator<select id="cw-hub-embed-select" style="max-width:100%;width:100%">' + embed_select_html + '</select></label>'
        '<button id="cw-hub-embed-copy" type="button" class="btn cw-cta-coral">Copy embed HTML</button>'
        '<span id="cw-hub-embed-status" class="small" role="status" aria-live="polite"></span>'
        '</div>'
        '<pre class="cw-hub-embed-code"><code id="cw-hub-embed-code">' + E(default_embed_code) + '</code></pre>'
        '</div>'
        '<div class="cw-calc-cta" data-affiliate-items="" style="margin-top:32px">'
        '<div class="section-head"><div><span class="eyebrow">MATCHED TACKLE &amp; RIGGING ESSENTIALS</span><h2>Field gear paired with our calculators</h2></div>'
        '<a class="link" href="/guides/fishing-gear-quality-tiers/">Compare gear tiers ↗</a></div>'
        '<div class="cw-calc-cta-grid">' + ''.join(hub_gear_cards) + '</div>'
        '</div>'
        '<div class="panel" id="tackle-checklist" style="margin-top:32px;padding:24px;border-radius:16px">'
        '<span class="eyebrow">1-TAP TAKE-HOME UTILITY · COPY OR PRINT</span>'
        '<h2 style="margin:8px 0 8px">Interactive Tackle Box Checklist by Trip Type</h2>'
        '<p class="small" style="margin:0 0 14px">Pick your water below, tick off gear as you pack, then copy or print your list before launching.</p>'
        '<div class="chips" role="group" aria-label="Choose trip profile for tackle checklist" style="margin-bottom:12px">'
        '<button type="button" class="chip active" data-tackle-tab="freshwater" aria-pressed="true">Freshwater Bass &amp; Trout</button>'
        '<button type="button" class="chip" data-tackle-tab="inshore" aria-pressed="false">Inshore Saltwater &amp; Surf</button>'
        '<button type="button" class="chip" data-tackle-tab="ice" aria-pressed="false">Ice &amp; Cold-Water</button>'
        '<button type="button" class="chip" data-tackle-tab="offshore" aria-pressed="false">Offshore &amp; Big Game</button>'
        '</div>'
        '<div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:14px">'
        '<span id="cw-tackle-status" class="small" role="status" aria-live="polite" style="font-weight:700;color:#173a2f">0 of 7 essentials packed (freshwater)</span>'
        '<button id="cw-tackle-copy" type="button" class="btn cw-cta-coral small">Copy checklist</button>'
        '<button id="cw-tackle-print" type="button" class="btn outline small">Print checklist</button>'
        '<button id="cw-tackle-reset" type="button" class="chip">Reset</button>'
        '</div>'
        + _tackle_checklist_panels() +
        '</div>'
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
        '</div>'
        '<div class="panel" id="coastal-tide-states" style="margin-top:20px;padding:20px 22px;border-radius:16px">'
        '<span class="eyebrow">NOAA CO-OPS STATIC TIDE TABLES · 23 COASTAL STATES</span>'
        '<h3 style="margin:6px 0 8px">Browse 45-Day Tide Charts by Coastal State</h3>'
        '<p class="small" style="margin:0 0 12px">Jump straight from our calculators to your state’s NOAA tide station directory for 45-day high and low tide predictions:</p>'
        '<div class="chips" role="navigation" aria-label="Coastal state NOAA tide chart hubs">'
        '<a class="chip" href="/tides/alabama/">Alabama Tides</a>'
        '<a class="chip" href="/tides/alaska/">Alaska Tides</a>'
        '<a class="chip" href="/tides/california/">California Tides</a>'
        '<a class="chip" href="/tides/connecticut/">Connecticut Tides</a>'
        '<a class="chip" href="/tides/delaware/">Delaware Tides</a>'
        '<a class="chip" href="/tides/florida/">Florida Tides</a>'
        '<a class="chip" href="/tides/georgia/">Georgia Tides</a>'
        '<a class="chip" href="/tides/hawaii/">Hawaii Tides</a>'
        '<a class="chip" href="/tides/louisiana/">Louisiana Tides</a>'
        '<a class="chip" href="/tides/maine/">Maine Tides</a>'
        '<a class="chip" href="/tides/maryland/">Maryland Tides</a>'
        '<a class="chip" href="/tides/massachusetts/">Massachusetts Tides</a>'
        '<a class="chip" href="/tides/mississippi/">Mississippi Tides</a>'
        '<a class="chip" href="/tides/new-jersey/">New Jersey Tides</a>'
        '<a class="chip" href="/tides/new-york/">New York Tides</a>'
        '<a class="chip" href="/tides/north-carolina/">North Carolina Tides</a>'
        '<a class="chip" href="/tides/oregon/">Oregon Tides</a>'
        '<a class="chip" href="/tides/pennsylvania/">Pennsylvania Tides</a>'
        '<a class="chip" href="/tides/rhode-island/">Rhode Island Tides</a>'
        '<a class="chip" href="/tides/south-carolina/">South Carolina Tides</a>'
        '<a class="chip" href="/tides/texas/">Texas Tides</a>'
        '<a class="chip" href="/tides/virginia/">Virginia Tides</a>'
        '<a class="chip" href="/tides/washington/">Washington Tides</a>'
        '</div></div>'
        '</div></section>'
        '<section class="section"><div class="wrap">'
        '<h2>All 23 Castward Fishing Tools, Units &amp; Primary Data Sources</h2>'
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
        ('/tools/', 'All 23 free tools', 'No account needed'),
    ]
    licence_links = [
        ('/near-me/', 'Fish near me planner', 'Local waters + forecast'),
        ('/tools/weather/', '7-day fishing weather', 'Wind & barometric'),
        ('/tides/', '45-day NOAA tide charts', '272 coastal stations'),
        ('/tools/how-to-measure-a-fish/', 'Measure & slot checker', 'Legal length guide'),
        ('/tools/fishing-knots/', 'Fishing knots guide', '6 SVG knots'),
        ('/tools/', 'All 23 free tools', 'Calculators & charts'),
    ]

    def _render(eyebrow, heading, links):
        items = ''.join(
            f'<a class="cw-ctx-tool" href="{E(u, quote=True)}"><b>{E(name)}</b><span>{E(meta)}</span></a>'
            for u, name, meta in links
        )
        return (
            '<section class="wrap section cw-context-tools" aria-label="Free fishing tools">'
            f'<div class="section-head"><div><span class="eyebrow">{E(eyebrow)}</span><h2>{E(heading)}</h2></div>'
            '<a class="link" href="/tools/">All 23 free tools ↗</a></div>'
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
