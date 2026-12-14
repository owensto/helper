"""Crawl paths to "Discovered - currently not indexed" URLs and striking-distance GEO/tool bridges.

1. Striking-distance top-8 targets get crisp 40-word GEO answer callouts + contextual 3D tool & /play/ Daily Derby bridges.
2. High-authority hubs (/tools/tides/, /fishing-licenses/, /species/, /atlas/) and regional hubs (/north-america/*, /continents/*, /countries/)
   expose clean, categorized <details> regional/taxonomy accordions so every tide station, licence guide, species page, and all 444 Discovered URLs
   are reachable within <=2 HTML clicks with descriptive anchor text and 0px mobile overflow.
3. Coastal state licence pages list their NOAA tide station pages (including New Hampshire -> Atlantic Heights) and state tide hub.
4. Species pages with search impressions link to unindexed species that share a verified trip water and trip types.
"""
from collections import defaultdict
from html import escape
import json
import re

from index_policy import VERIFIED
from index_recovery_links import _append_section, _clean_title, _existing_hrefs, _is_kept

DATE = '2026-12-14'
MAX_PER_SOURCE = 6
SOURCES_PER_TARGET = 3

ACCORDION_STYLE = (
    '<style>'
    '.cw-hub-accordions{margin:1.25rem 0 1.75rem}'
    '.cw-hub-accordion{border:1px solid var(--line,#d5d3c6);border-radius:12px;background:var(--white,#fff);margin:.65rem 0;padding:.2rem 1rem}'
    '.cw-hub-accordion summary{cursor:pointer;font-weight:600;padding:.75rem 0;line-height:1.35}'
    '.cw-hub-accordion[open] summary{border-bottom:1px solid var(--line,#d5d3c6);margin-bottom:.75rem}'
    '.cw-hub-subhead{font-size:.82rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted,#5e7063);margin:.85rem 0 .35rem}'
    '.cw-hub-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,14.5rem),1fr));gap:.45rem 1.25rem;list-style:none;padding:0;margin:0 0 .85rem}'
    '.cw-hub-grid li{margin:0;min-width:0}'
    '.cw-hub-grid a{display:inline-block;padding:.18rem 0;line-height:1.35;overflow-wrap:anywhere}'
    '.cw-3d-bridge{margin:1.75rem auto}'
    '.cw-3d-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,14rem),1fr));gap:.85rem;margin-top:.85rem}'
    '.cw-3d-card{display:flex;flex-direction:column;gap:.3rem;border:1px solid var(--line,#d5d3c6);border-radius:12px;padding:14px 16px;background:var(--white,#fff);text-decoration:none}'
    '.cw-3d-card:hover{border-color:var(--accent,#26776d)}'
    '.cw-3d-card small{font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--accent,#26776d)}'
    '.cw-3d-card b{font-size:16px;line-height:1.25;color:var(--ink,#173a2f)}'
    '.cw-3d-card span{font-size:13.5px;line-height:1.4;color:var(--muted,#5e7063)}'
    '.cw-geo-callout{border-left:4px solid var(--accent,#26776d);padding:14px 18px;margin:14px 0 20px;background:rgba(38,119,109,.08);border-radius:0 10px 10px 0;max-width:920px}'
    '.cw-geo-callout small{display:block;font-size:11px;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:var(--accent,#26776d);margin-bottom:6px}'
    '.cw-geo-callout p{margin:0;font-size:16.5px;line-height:1.55}'
    '</style>'
)

STRIKING_TARGETS = {
    '/species/copper-shark/': {
        'lead': (
            'Copper shark (Carcharhinus brachyurus)—also called bronze whaler, narrowtooth shark, or bronzie—is a '
            'warm-temperate coastal shark reaching 295 cm TL (rarely 350 cm). Identify it by its bronze-grey back, '
            'narrow hooked upper teeth, and smooth back lacking a dusky shark’s interdorsal ridge.'
        ),
        'heading': 'Interactive 3D Shark Sizing, Heavy Tackle & Daily Derby',
        'cards': [
            ('/tools/fish-weight-calculator/', '3D LENGTH & GIRTH TOOL', '3D Fish Weight Calculator', 'Estimate release weight from coastal shark length and girth measurements without lifting fish ashore.'),
            ('/tools/fishing-rod-power-action-chart/', 'HEAVY SURF & BOAT RODS', 'Rod Power & Action Chart', 'Match heavy and extra-heavy fast-action surf or boat blanks to 50–80 lb braid and wire trace setups.'),
            ('/tools/fishing-knots/', '3D STEP-BY-STEP KNOTS', '3D Fishing Knots Tier', 'Tie high-strength Double Uni, Palomar, and heavy mono leader connections step by step in 3D.'),
            ('/play/', 'FREE 90S BROWSER GAME', '90-Second Daily Derby (/play/)', 'Test your drag control on coastal trophy fish in Castward’s free 90-second Cast & Catch Daily Derby.'),
        ],
    },
    '/species/gummy-shark/': {
        'lead': (
            'The gummy shark (Mustelus antarcticus), often sold as flake, is a southern Australian houndshark '
            'reaching 1.75 m and 24.8 kg with flat, pavement-like crushing teeth. Victoria and South Australia '
            'enforce a 45 cm minimum partial length (fifth gill slit to tail base).'
        ),
        'heading': 'Interactive 3D Gummy Shark Sizing, Surf Rigging & Daily Derby',
        'cards': [
            ('/tools/fish-weight-calculator/', '3D WEIGHT ESTIMATOR', '3D Fish Weight Calculator', 'Estimate gummy shark weight up to the 1.75 m / 24.8 kg AFMA benchmark from length and girth.'),
            ('/tools/fishing-rod-power-action-chart/', 'SURF & BAY BOTTOM RODS', 'Rod Power & Action Chart', 'Pair medium-heavy surf or bay bottom rods to running-sinker baits in Bass Strait and Spencer Gulf.'),
            ('/tools/fishing-knots/', '3D KNOT GUIDE', '3D Fishing Knots Tier', 'Practice Double Uni braid-to-leader and Uni terminal knots for abrasion-resistant bottom rigs.'),
            ('/play/', '90S DAILY DERBY', 'Play Cast & Catch Daily Derby', 'Jump into a 90-second coastal Daily Derby round and share a rival trophy scorecard link.'),
        ],
    },
    '/species/gray-rockfish/': {
        'lead': (
            'Kuromenuke (クロメヌケ) is the gray rockfish (Sebastes glaucus), a viviparous Northwest Pacific rockfish '
            'reaching 50.0 cm standard length (maturing at 34.0 cm) across 2–370 m depths from Iwate and Hokkaido '
            'to the Sea of Okhotsk and Bering Sea, distinguished by 14 dorsal spines.'
        ),
        'heading': 'Interactive 3D Rockfish Tools, Deep-Drop Rod Matcher & Daily Derby',
        'cards': [
            ('/tools/fish-weight-calculator/', '3D LENGTH & GIRTH MATH', '3D Fish Weight Calculator', 'Convert a 34–50 cm rockfish length and girth into estimated catch weight in grams, kg, or pounds.'),
            ('/tools/fishing-rod-power-action-chart/', 'DEEP REEF & JIGGING RODS', 'Rod Power & Action Chart', 'Compare medium to medium-heavy fast-action jigging rods built for deep 50–370 m rocky structure.'),
            ('/tools/fishing-knots/', '3D BRAID-TO-FLUORO KNOTS', '3D Fishing Knots Tier', 'Step through 3D Double Uni, Palomar, and Drop-Shot/Surgeon’s knots for snag-prone deep reefs.'),
            ('/play/', 'FREE 90S FISHING GAME', '90-Second Daily Derby (/play/)', 'Play a fast 90-second Daily Derby round right in your browser—no login or download required.'),
        ],
    },
    '/trip-types/buoy-10-salmon/': {
        'lead': None,  # Already rendered via guides.json .gr-answer
        'heading': 'Free 3D Buoy 10 Salmon Rigging Tools & 90-Second Daily Derby',
        'cards': [
            ('/tools/fish-weight-calculator/', '3D CHINOOK & COHO SIZER', '3D Fish Weight Calculator', 'Estimate Columbia River king and coho weight from fork length and girth before releasing wild fish.'),
            ('/tools/fishing-rod-power-action-chart/', 'TROLLING ROD MATCHER', 'Rod Power & Action Chart', 'Match moderate-to-medium-heavy trolling rods to 8–16 oz estuary sinkers, flashers, and braid.'),
            ('/tools/fishing-knots/', '3D BARBLESS RIG KNOTS', '3D Fishing Knots Tier', 'Master 3D Double Uni, Palomar, and Blood knots for heavy estuary current and barbless leaders.'),
            ('/play/', 'KING SALMON DERBY', '90-Second Daily Derby (/play/)', 'Run a 90-second King Salmon Daily Derby challenge and send a rival benchmark link to your crew.'),
        ],
    },
    '/fishing-licenses/ca-british-columbia/': {
        'lead': (
            'British Columbia requires two separate 2026 fishing licences (April 1–March 31): a BC freshwater '
            'licence for ages 16+ (residents CAD 41.15, seniors 65+ CAD 5.71, visitors CAD 22.86–91.44; under 16 free) '
            'and a federal DFO tidal licence at every age (juveniles $0).'
        ),
        'heading': 'Free 3D BC Trip Tools: Fish Weight, Rod Power, Knots & Daily Derby',
        'cards': [
            ('/tools/fish-weight-calculator/', '3D CATCH-AND-RELEASE SIZER', '3D Fish Weight Calculator', 'Estimate BC rainbow trout, salmon, or Fraser sturgeon weight from length and girth in cm/kg or in/lb.'),
            ('/tools/fishing-rod-power-action-chart/', 'TROUT TO SALMON RODS', 'Rod Power & Action Chart', 'Select the right rod power and action for interior BC fly/lake trout waters or tidal salmon trolling.'),
            ('/tools/fishing-knots/', '3D BARBLESS KNOT TIER', '3D Fishing Knots Tier', 'Step through 6 interactive 3D knots for single-barbless BC river and tidal salmon leaders.'),
            ('/play/', 'FREE 90S DAILY DERBY', '90-Second Daily Derby (/play/)', 'Warm up for your BC trip with a 90-second Daily Derby round across river, lake, and coastal waters.'),
        ],
    },
    '/species/mahi-mahi/': {
        'lead': (
            'Mahi-mahi, dorado, and dolphinfish are all one fast-growing pelagic fish (Coryphaena hippurus—not a '
            'marine mammal dolphin), reaching up to 88 lb and nearly 7 feet within five years. Adult males (bulls) '
            'grow steep square foreheads while females (cows) stay rounded.'
        ),
        'heading': 'Interactive 3D Mahi-Mahi Tools: Weight, Offshore Rods, Knots & Derby',
        'cards': [
            ('/tools/fish-weight-calculator/', '3D BULL & COW WEIGHT', '3D Fish Weight Calculator', 'Estimate bull or cow mahi-mahi weight from 20-inch schoolies up to 55-inch+ trophy fish.'),
            ('/tools/fishing-rod-power-action-chart/', 'PITCH-BAIT & TROLLING RODS', 'Rod Power & Action Chart', 'Pair medium-fast spinning pitch rods for weedline schoolies and heavy trolling rods for gaffer bulls.'),
            ('/tools/fishing-knots/', '3D OFFSHORE LEADER KNOTS', '3D Fishing Knots Tier', 'Tie clean 3D Uni, Double Uni, and Improved Clinch knots for fluorocarbon offshore mahi leaders.'),
            ('/play/', '90S OFFSHORE DERBY', '90-Second Daily Derby (/play/)', 'Compete in Castward’s free 90-second Daily Derby and challenge fishing buddies to beat your bag.'),
        ],
    },
    '/fishing-licenses/ph/': {
        'lead': (
            'The Philippines sells no national recreational fishing licence. Under Republic Act 10654 Section 86, '
            'non-commercial leisure fishing may be allowed, while cities and municipalities regulate waters within '
            '15 km of shore, enforce ₱20,000+ MPA sanctuary fines, and set local LGU permits.'
        ),
        'heading': 'Free 3D Tropical Rigging Tools & 90-Second Daily Derby',
        'cards': [
            ('/tools/fish-weight-calculator/', '3D TROPICAL GAMEFISH SIZER', '3D Fish Weight Calculator', 'Estimate giant trevally, mahi-mahi, and reef fish weight from length and girth in kg or lb.'),
            ('/tools/fishing-rod-power-action-chart/', 'REEF & BLUEWATER RODS', 'Rod Power & Action Chart', 'Match light shore-casting rods or heavy popping/jigging blanks to municipal and offshore waters.'),
            ('/tools/fishing-knots/', '3D BRAID-TO-LEADER KNOTS', '3D Fishing Knots Tier', 'Practice 3D Double Uni and Palomar knots for coral-reef shock leaders before heading afloat.'),
            ('/play/', 'FREE 90S DAILY DERBY', '90-Second Daily Derby (/play/)', 'Play Castward’s free 90-second Cast & Catch Daily Derby right on your phone or desktop.'),
        ],
    },
    '/north-america/united-states/maine/kennebec-river-upper-reach-river-trout-and-grayling/': {
        'lead': (
            'Upper Kennebec River fishing in Maine runs April 1–October 31 under 2026 artificial-lure rules from '
            'Indian Pond Dam to Madison’s Abenaki Dam (2 trout or landlocked salmon daily: 18-inch rainbow, '
            '14-inch brook, 12-inch brown/salmon minimums), plus fly-only East Outlet water.'
        ),
        'heading': 'Free 3D Kennebec Trout & Salmon Tools + 90-Second Daily Derby',
        'cards': [
            ('/tools/fish-weight-calculator/', '3D TROUT & SALMON SIZER', '3D Fish Weight Calculator', 'Estimate brook trout, 18-inch+ rainbow trout, and landlocked salmon weight quickly before release.'),
            ('/tools/fishing-rod-power-action-chart/', 'TAILWATER ROD MATCHER', 'Rod Power & Action Chart', 'Compare medium-light fast spinning rods and balanced river setups for dam-controlled Kennebec flows.'),
            ('/tools/fishing-knots/', '3D TIPPET & LURE KNOTS', '3D Fishing Knots Tier', 'Step through 3D Surgeon’s Loop, Blood, Improved Clinch, and Double Uni knots for clear tailwaters.'),
            ('/play/', 'RIVER TROUT DERBY', '90-Second Daily Derby (/play/)', 'Fish a 90-second river Daily Derby session and share your trophy scorecard with trip partners.'),
        ],
    },
}

US_COAST_GROUPS = [
    ('Northeast & Mid-Atlantic Coast (ME to VA)', [
        'maine', 'new-hampshire', 'massachusetts', 'rhode-island', 'connecticut',
        'new-york', 'new-jersey', 'pennsylvania', 'delaware', 'maryland', 'virginia'
    ]),
    ('Southeast & Gulf Coast (NC to TX)', [
        'north-carolina', 'south-carolina', 'georgia', 'florida', 'alabama', 'mississippi', 'louisiana', 'texas'
    ]),
    ('Pacific Coast (CA, OR & WA)', [
        'california', 'oregon', 'washington'
    ]),
    ('Alaska & Hawaii', [
        'alaska', 'hawaii'
    ]),
]

SPECIES_TAXONOMY_GROUPS = [
    ('Coldwater Salmon, Trout, Char & Whitefish',
     lambda p, t: any(k in p for k in ('salmon', 'trout', 'char', 'grayling', 'whitefish', 'cisco', 'burbot', 'smelt', 'huchen'))),
    ('Freshwater Bass, Pike, Walleye, Carp & Panfish',
     lambda p, t: any(k in p for k in ('bass', 'pike', 'muskellunge', 'walleye', 'perch', 'crappie', 'carp', 'goldfish', 'roach', 'zander', 'gar', 'snakehead', 'catfish', 'bream', 'sunfish', 'pumpkinseed', 'dace', 'barbel'))),
    ('Inshore Flats, Drum, Snapper, Grouper & Flounder',
     lambda p, t: any(k in p for k in ('snapper', 'grouper', 'gag', 'scamp', 'flounder', 'pompano', 'permit', 'ladyfish', 'drum', 'seatrout', 'snook', 'sheepshead', 'cobia', 'roosterfish', 'barracuda', 'jack', 'seabass', 'sea-bass', 'whiting', 'barramundi', 'murray-cod', 'tarpon', 'bonefish'))),
    ('Offshore Tuna, Billfish, Mahi, Cod, Rockfish & Sharks',
     lambda p, t: any(k in p for k in ('tuna', 'albacore', 'marlin', 'sailfish', 'mahi', 'wahoo', 'swordfish', 'shark', 'spurdog', 'smooth-hound', 'cod', 'haddock', 'hake', 'lingcod', 'sablefish', 'rockfish', 'mackerel', 'amberjack', 'trevally', 'halibut', 'turbot'))),
]

CONTINENT_COUNTRIES = {
    '/continents/europe/': {
        'Norway', 'Sweden', 'Finland', 'Iceland', 'Denmark', 'Estonia', 'Latvia', 'Lithuania',
        'United Kingdom', 'Ireland', 'France', 'Belgium', 'Netherlands', 'Luxembourg', 'Germany',
        'Poland', 'Czechia', 'Slovakia', 'Hungary', 'Switzerland', 'Austria', 'Italy', 'Slovenia',
        'Croatia', 'Bosnia and Herzegovina', 'Serbia', 'Montenegro', 'Bulgaria', 'Romania',
        'Spain', 'Portugal', 'Andorra', 'Monaco', 'Malta', 'Greece'
    },
    '/continents/oceania/': {
        'Australia', 'New Zealand', 'Fiji', 'Papua New Guinea', 'Solomon Islands', 'Vanuatu',
        'Palau', 'Federated States of Micronesia', 'Marshall Islands', 'Kiribati',
        'Cook Islands', 'Niue', 'Samoa', 'Tonga'
    },
    '/continents/south-america/': {
        'Argentina', 'Chile', 'Uruguay', 'Brazil', 'Bolivia', 'Peru', 'Ecuador', 'Colombia', 'Guyana', 'Suriname'
    },
    '/continents/asia/': {
        'Japan', 'South Korea', 'Mongolia', 'Bhutan', 'Nepal', 'India', 'Sri Lanka',
        'Thailand', 'Malaysia', 'Indonesia', 'Singapore', 'Philippines', 'Vietnam',
        'Oman', 'United Arab Emirates', 'Qatar', 'Saudi Arabia', 'Turkey', 'Cyprus', 'Jordan', 'Maldives'
    },
    '/continents/africa/': {
        'Morocco', 'Tunisia', 'Egypt', 'Senegal', 'Gambia', 'Guinea-Bissau', 'Cameroon', 'Gabon', 'Angola',
        'Kenya', 'Tanzania', 'Uganda', 'South Africa', 'Namibia', 'Botswana', 'Lesotho', 'Zambia', 'Zimbabwe',
        'Mozambique', 'Madagascar', 'Mauritius', 'Seychelles'
    },
}


def _ensure_style(page):
    if 'cw-hub-accordion{' not in page.get('atlasAssets', ''):
        page['atlasAssets'] = page.get('atlasAssets', '') + ACCORDION_STYLE


def _append_keep_date(page, html_block, bump_date=False):
    before = page.get('modified')
    _append_section(page, html_block)
    _ensure_style(page)
    if bump_date:
        page['modified'] = max(before or '', DATE)
    else:
        if before is None:
            page.pop('modified', None)
        else:
            page['modified'] = before


def _section(page, heading, intro, items, marker):
    bump = marker not in ('tides', 'hub')
    html = (
        '<section class="wrap prose-block" data-crawl-paths="' + marker + '"><h2>' + escape(heading) + '</h2>'
        + ('<p>' + escape(intro) + '</p>' if intro else '')
        + '<ul class="recovery-hub-grid">' + ''.join(items) + '</ul></section>'
    )
    _append_keep_date(page, html, bump_date=bump)


def _link(path, label):
    return '<a href="' + escape(path, quote=True) + '">' + escape(label) + '</a>'


def _accordion(summary, inner_html):
    return '<details class="cw-hub-accordion"><summary>' + escape(summary) + '</summary>' + inner_html + '</details>'


def _grid(pairs):
    return '<ul class="cw-hub-grid">' + ''.join('<li>' + _link(p, lbl) + '</li>' for p, lbl in pairs) + '</ul>'


def _install_striking_bridges(pages):
    count = 0
    for path, cfg in STRIKING_TARGETS.items():
        page = pages.get(path)
        if not page or page.get('redirectTo'):
            continue
        _ensure_style(page)
        body = page['body']

        # 1. Prominent 40-word GEO Quick Answer Callout right near the top of the page
        if cfg.get('lead') and 'data-geo-lead' not in body:
            callout = (
                '<div class="wrap" data-geo-lead><div class="cw-geo-callout">'
                '<small>Quick Answer · Primary-Source Summary</small>'
                '<p>' + escape(cfg['lead']) + '</p></div></div>'
            )
            if path.startswith('/species/'):
                marker = '<div class="wrap field-reference'
                idx = body.find(marker)
                body = (body[:idx] + callout + body[idx:]) if idx >= 0 else (callout + body)
            elif path.startswith('/fishing-licenses/'):
                marker = '</header>'
                idx = body.find(marker)
                if idx >= 0:
                    end = idx + len(marker)
                    body = body[:end] + '<div data-geo-lead><div class="cw-geo-callout"><small>Quick Answer · 2026 Official Rules Summary</small><p>' + escape(cfg['lead']) + '</p></div></div>' + body[end:]
            else:
                marker = '<section class="wrap prose-block" id="local-water-description">'
                idx = body.find(marker)
                body = (body[:idx] + callout + body[idx:]) if idx >= 0 else (callout + body)

        # 2. Contextual 3D interactive tools + /play/ 90-second Daily Derby bridge
        if 'data-3d-tool-bridge' not in body:
            cards_html = ''.join(
                '<a class="cw-3d-card" href="' + escape(u, quote=True) + '">'
                '<small>' + escape(tag) + '</small>'
                '<b>' + escape(name) + ' ↗</b>'
                '<span>' + escape(desc) + '</span></a>'
                for u, tag, name, desc in cfg['cards']
            )
            bridge = (
                '<section class="wrap prose-block cw-3d-bridge" data-3d-tool-bridge>'
                '<span class="eyebrow">FREE INTERACTIVE 3D TOOLS &amp; DAILY DERBY</span>'
                '<h2>' + escape(cfg['heading']) + '</h2>'
                '<div class="cw-3d-grid">' + cards_html + '</div></section>'
            )
            ctx_idx = body.find('<section class="wrap section cw-context-tools"')
            if ctx_idx >= 0:
                body = body[:ctx_idx] + bridge + body[ctx_idx:]
            else:
                body += bridge

        page['body'] = body
        page['modified'] = max(page.get('modified', ''), DATE)
        count += 1
    return count


def install(pages, root, trips, holds=(), origin=''):
    data = json.loads((root / 'src/crawl-paths.json').read_text())
    lic_records = json.loads((root / 'src/licenses.json').read_text())['jurisdictions']
    species_records = {
        '/species/' + s['id'] + '/': s
        for s in json.loads((root / 'src/species-catalog.json').read_text())['species']
    }
    holds = set(holds)
    kept = lambda p: p in pages and _is_kept(p, pages[p], holds, origin)
    discovered_set = {p for p in data['discovered'] if kept(p)}
    counts = {
        'striking_upgraded': _install_striking_bridges(pages),
        'stations': 0,
        'species': 0,
        'trip_types': 0,
        'hubs': 0,
        'hub_accordions': 0,
    }

    # Build clean tide state -> stations map (including single-station New Hampshire!)
    stations_by_state = defaultdict(list)
    state_labels = {}
    for p in sorted(pages):
        if p.startswith('/tides/') and p.count('/') == 4 and kept(p):
            st_slug = p.split('/')[2]
            stations_by_state[st_slug].append(p)
    for st_slug in stations_by_state:
        hub_path = '/tides/' + st_slug + '/'
        if kept(hub_path):
            state_labels[st_slug] = pages[hub_path]['title'].split(' tide charts')[0]
        else:
            state_labels[st_slug] = ' '.join(w.capitalize() for w in st_slug.split('-'))
        stations_by_state[st_slug].sort(key=lambda p: pages[p].get('placeName', p))

    # 1. Tide stations + state tide hub from every coastal US state licence page (including New Hampshire!).
    for st_slug in sorted(stations_by_state):
        licence = '/fishing-licenses/us-' + st_slug + '/'
        if not kept(licence):
            continue
        state = state_labels[st_slug]
        have = _existing_hrefs(pages[licence]['body'])
        hub_path = '/tides/' + st_slug + '/'
        items = []
        if kept(hub_path) and hub_path not in have:
            items.append('<li>' + _link(hub_path, 'All ' + state + ' NOAA tide charts (' + str(len(stations_by_state[st_slug])) + ' stations)') + '</li>')
        for p in stations_by_state[st_slug]:
            if p not in have:
                items.append('<li>' + _link(p, pages[p].get('placeName', _clean_title(pages[p])) + ' tide chart') + '</li>')
        if items:
            _section(pages[licence], 'Tide charts for ' + state + ' tidal water',
                     'Each chart uses 45-day NOAA CO-OPS tide predictions. Open the station nearest your launch.',
                     items, 'tides')
            counts['stations'] += len(items)

    # 2 and 3. Species pages that already get impressions point to unindexed species & trip types.
    shown = lambda t: t.get('canonicalPath', '/trips/' + t['id'] + '/')
    water = {}
    types = {}
    for trip in trips:
        if not kept(shown(trip)):
            continue
        listed = {'/species/' + e['speciesId'] + '/' for e in trip.get('speciesEvidence', []) if e.get('status') in VERIFIED}
        for path in listed:
            water.setdefault(path, {})[trip['place']] = shown(trip)
        for type_id in trip.get('tripTypeIds', []):
            types.setdefault('/trip-types/' + type_id + '/', set()).update(listed)

    sources = [p for p in data['withImpressions'] if kept(p)]
    load = {p: [] for p in sources}

    def assign(target, candidates):
        have = [p for p in candidates if target not in _existing_hrefs(pages[p]['body']) and len(load[p]) < MAX_PER_SOURCE]
        return sorted(have, key=lambda p: (len(load[p]), p))[:SOURCES_PER_TARGET]

    species_links = {}
    for target in sorted(discovered_set):
        if not (target.startswith('/species/') and target in water):
            continue
        shared = {p: sorted(set(water.get(p, {})) & set(water[target])) for p in sources if p != target}
        for source in assign(target, [p for p, places in shared.items() if places]):
            load[source].append(target)
            species_links.setdefault(source, []).append((target, shared[source][0]))
    type_links = {}
    for target in sorted(discovered_set):
        if not target.startswith('/trip-types/'):
            continue
        for source in assign(target, [p for p in sources if p in types.get(target, set())]):
            load[source].append(target)
            type_links.setdefault(source, []).append(target)

    for source in sources:
        if source in species_links:
            _section(pages[source], 'Other fish listed on the same waters',
                     'These species share at least one Castward trip water with this fish.',
                     ['<li>' + _link(t, _clean_title(pages[t]).split(':')[0]) + ' <span class="small">listed at ' + escape(place) + '</span></li>'
                      for t, place in species_links[source]], 'species')
            counts['species'] += len(species_links[source])
        if source in type_links:
            _section(pages[source], 'Trip styles that list this fish', '',
                     ['<li>' + _link(t, _clean_title(pages[t]).split(':')[0]) + '</li>' for t in type_links[source]], 'trip-types')
            counts['trip_types'] += len(type_links[source])

    # 4. Licence page -> state or province trip hub.
    for hub in sorted(p for p in discovered_set if p.startswith('/north-america/') and p.count('/') == 4):
        country, region = hub.split('/')[2:4]
        prefix = {'united-states': 'us-', 'canada': 'ca-'}.get(country)
        licence = '/fishing-licenses/' + (prefix or '') + region + '/'
        if prefix and kept(licence) and hub not in _existing_hrefs(pages[licence]['body']):
            _section(pages[licence], 'Plan the trip', '', ['<li>' + _link(hub, _clean_title(pages[hub]).split(':')[0]) + '</li>'], 'hub')
            counts['hubs'] += 1

    # Helper labels for tide hubs, licences, and species
    tide_hub_pairs = []
    for st_slug in sorted(stations_by_state, key=lambda s: state_labels[s]):
        hub_p = '/tides/' + st_slug + '/'
        if kept(hub_p):
            tide_hub_pairs.append((hub_p, state_labels[st_slug] + ' NOAA tide charts (' + str(len(stations_by_state[st_slug])) + ' stations)'))
        elif stations_by_state[st_slug]:
            only_p = stations_by_state[st_slug][0]
            tide_hub_pairs.append((only_p, state_labels[st_slug] + ' — ' + pages[only_p].get('placeName', 'Atlantic Heights') + ' tide chart'))

    def species_label(sp_path):
        rec = species_records.get(sp_path)
        base = rec['name'] if rec else _clean_title(pages[sp_path]).split(':')[0]
        sci = rec.get('scientificName') if rec else None
        return f'{base} ({sci}) guide' if sci else f'{base} fishing guide'

    all_kept_species = sorted(p for p in pages if p.startswith('/species/') and p != '/species/' and kept(p))
    disc_species = sorted(p for p in discovered_set if p.startswith('/species/'))
    featured_species = list(dict.fromkeys(disc_species + [p for p in sources if p.startswith('/species/')][:28]))

    all_kept_licences = sorted(p for p in pages if p.startswith('/fishing-licenses/') and p != '/fishing-licenses/' and kept(p))
    lic_by_path = {'/fishing-licenses/' + r['id'] + '/': r for r in lic_records}

    def licence_label(lp):
        rec = lic_by_path.get(lp)
        if rec:
            return rec['name'] + ' fishing licence & rules'
        return _clean_title(pages[lp])

    # 5. /tools/tides/ -> Regional 45-Day NOAA Tide Station Accordions (all 23 state hubs + all 272 stations in 4 coastal accordions) + licence/species hub bridges.
    if kept('/tools/tides/'):
        coast_accordions = []
        for coast_title, slug_list in US_COAST_GROUPS:
            present = [s for s in slug_list if s in stations_by_state]
            if not present:
                continue
            total_st = sum(len(stations_by_state[s]) for s in present)
            inner = ''
            for s in present:
                st_name = state_labels[s]
                hub_p = '/tides/' + s + '/'
                head_html = _link(hub_p, st_name + ' tide charts (' + str(len(stations_by_state[s])) + ')') if kept(hub_p) else escape(st_name + ' tide chart')
                inner += '<p class="cw-hub-subhead">' + head_html + '</p>'
                inner += _grid([(p, pages[p].get('placeName', _clean_title(pages[p])) + ', ' + st_name + ' tide chart') for p in stations_by_state[s]])
            coast_accordions.append(_accordion(coast_title + ' — ' + str(total_st) + ' NOAA stations', inner))
        planning_acc = _accordion(
            'Coastal Species Guides & State Fishing Licence Rules',
            '<p>Pair your tide window with official saltwater licence rules and coastal gamefish guides:</p>'
            + _grid([('/tides/', 'All 272 NOAA 45-day tide charts'), ('/fishing-licenses/', 'All 191 fishing licence guides'), ('/species/', 'All 759 fish species profiles'), ('/atlas/', 'Interactive world fishing atlas')]
                    + [(p, species_label(p)) for p in disc_species[:24]])
        )
        block = (
            '<section class="wrap prose-block cw-hub-accordions" data-crawl-paths="tools-tides-directory">'
            '<h2>Browse All 272 NOAA 45-Day Tide Station Charts by Coast</h2>'
            '<p>Open a coastal region below to jump straight to any state tide hub or 45-day NOAA CO-OPS station table.</p>'
            + ''.join(coast_accordions) + planning_acc + '</section>'
        )
        _append_keep_date(pages['/tools/tides/'], block, bump_date=False)
        counts['hub_accordions'] += 1

    # 6. /fishing-licenses/ -> Coastal NOAA Tide Charts accordion + Regulated Species Rules accordion (makes all tide stations & species <=2 clicks).
    if kept('/fishing-licenses/'):
        acc1 = _accordion(
            'Coastal US State 45-Day NOAA Tide Charts (23 States)',
            '<p>Planning a tidal trip after buying your state licence? Open your state’s NOAA CO-OPS tide directory:</p>'
            + _grid([('/tides/', 'All 272 US NOAA tide station charts'), ('/tools/tides/', 'Live 3-day ZIP & town tide lookup')] + tide_hub_pairs)
        )
        acc2 = _accordion(
            'Regulated Gamefish & Shark Identification Guides',
            '<p>Verify exact species identification, size measurements, and bag-limit tables before retaining fish:</p>'
            + _grid([('/species/', 'Complete world fish species directory'), ('/tools/how-to-measure-a-fish/', 'How to measure Total, Fork & Partial Length')]
                    + [(p, species_label(p)) for p in featured_species])
        )
        block = (
            '<section class="wrap prose-block cw-hub-accordions" data-crawl-paths="licences-hub-directory">'
            '<h2>Tide Charts &amp; Species Rules for Your Licence</h2>'
            + acc1 + acc2 + '</section>'
        )
        _append_keep_date(pages['/fishing-licenses/'], block, bump_date=False)
        counts['hub_accordions'] += 1

    # 7. /species/ -> Categorized Taxonomy & Habitat Accordions (covering all 57 Discovered species + top gamefish) + Tides & Licences accordion.
    if kept('/species/'):
        assigned_sp = set()
        sp_accordions = []
        pool = list(dict.fromkeys(disc_species + [p for p in all_kept_species if p in sources]))
        for group_title, pred in SPECIES_TAXONOMY_GROUPS:
            matched_sp = [p for p in pool if p not in assigned_sp and pred(p, _clean_title(pages[p]).lower())]
            assigned_sp.update(matched_sp)
            if matched_sp:
                sp_accordions.append(_accordion(
                    group_title + ' (' + str(len(matched_sp)) + ' guides)',
                    _grid([(p, species_label(p)) for p in sorted(matched_sp)])
                ))
        leftover_sp = [p for p in pool if p not in assigned_sp]
        if leftover_sp:
            sp_accordions.append(_accordion(
                'International, Reef & Regional Gamefish (' + str(len(leftover_sp)) + ' guides)',
                _grid([(p, species_label(p)) for p in sorted(leftover_sp)])
            ))
        tides_lic_acc = _accordion(
            'Coastal NOAA Tide Charts & Official Fishing Licence Hubs',
            '<p>Check moving water and local permit requirements for your target species:</p>'
            + _grid([('/tides/', 'All 272 NOAA 45-day tide charts'), ('/tools/tides/', 'Live tide lookup tool'), ('/fishing-licenses/', 'Fishing licences by state, province & country')]
                    + tide_hub_pairs)
        )
        block = (
            '<section class="wrap prose-block cw-hub-accordions" data-crawl-paths="species-taxonomy-directory">'
            '<h2>Browse Gamefish Guides by Water, Family &amp; Coastal Tides</h2>'
            '<p>Explore species identification guides grouped by fishery, then jump directly to coastal NOAA tide charts and official licence rules.</p>'
            + ''.join(sp_accordions) + tides_lic_acc + '</section>'
        )
        _append_keep_date(pages['/species/'], block, bump_date=False)
        counts['hub_accordions'] += 1

    # 8. /atlas/ -> Complete <=2-click World Atlas Explorer (Regional Hubs, Tide Hubs, Licence Guides by Region, Species Guides).
    if kept('/atlas/'):
        regional_hubs = sorted(
            p for p in pages
            if kept(p) and (
                (p.startswith('/north-america/') and p.count('/') <= 5 and pages[p]['kind'] in ('continent', 'country', 'collection'))
                or (p.startswith('/continents/') and pages[p]['kind'] in ('continents', 'continent', 'collection'))
                or (p.startswith('/countries/') and p != '/countries/')
                or p in ('/countries/', '/local-classics/', '/trip-types/')
                or (p in discovered_set and (p.startswith('/trip-types/') or p.startswith('/trips/') or p.startswith('/guides/')))
            )
        )
        us_lics = [p for p in all_kept_licences if p.startswith('/fishing-licenses/us-') or p in ('/fishing-licenses/non-resident-prices/', '/fishing-licenses/free-fishing-days/')]
        ca_lics = [p for p in all_kept_licences if p.startswith('/fishing-licenses/ca-')]
        intl_lics = [p for p in all_kept_licences if p not in set(us_lics) and p not in set(ca_lics)]

        atlas_acc1 = _accordion(
            'North America, Canadian & International Regional Trip Hubs (' + str(len(regional_hubs)) + ' collections)',
            _grid([(p, _clean_title(pages[p])) for p in regional_hubs])
        )
        atlas_acc2 = _accordion(
            'Coastal 45-Day NOAA Tide Chart Hubs (23 US States)',
            _grid([('/tides/', 'All 272 NOAA tide station charts'), ('/tools/tides/', 'Live 3-day NOAA tide lookup')] + tide_hub_pairs)
        )
        atlas_acc3 = _accordion(
            'Official Fishing Licence Guides by Region (' + str(len(all_kept_licences)) + ' jurisdictions)',
            '<p class="cw-hub-subhead">United States &amp; Multi-State Comparisons</p>' + _grid([(p, licence_label(p)) for p in us_lics])
            + '<p class="cw-hub-subhead">Canada Provinces, Territories &amp; National Parks</p>' + _grid([(p, licence_label(p)) for p in ca_lics])
            + '<p class="cw-hub-subhead">International &amp; Country Fishing Permits</p>' + _grid([(p, licence_label(p)) for p in intl_lics])
        )
        atlas_acc4 = _accordion(
            'Target Gamefish Species Profiles (' + str(len(pool)) + ' featured guides + full species index)',
            _grid([('/species/', 'Open all 759 world fish species profiles')] + [(p, species_label(p)) for p in pool])
        )
        block = (
            '<section class="wrap prose-block cw-hub-accordions" data-crawl-paths="atlas-hub-directory">'
            '<h2>Explore Regional Trip Hubs, NOAA Tide Charts, Licences &amp; Species</h2>'
            '<p>Use these regional directories to jump from the world map into any state, provincial, or international trip collection, 45-day tide hub, or official licence guide.</p>'
            + atlas_acc1 + atlas_acc2 + atlas_acc3 + atlas_acc4 + '</section>'
        )
        _append_keep_date(pages['/atlas/'], block, bump_date=False)
        counts['hub_accordions'] += 1

    # 9. Regional Hubs (/north-america/, /north-america/canada/, coastal US state trip hubs, /continents/*/, /countries/).
    if kept('/north-america/'):
        ca_hubs = sorted(
            p for p in pages
            if p.startswith('/north-america/canada/') and p != '/north-america/canada/' and p.count('/') <= 5
            and pages[p]['kind'] in ('country', 'collection') and kept(p)
        )
        ca_lics = sorted(p for p in all_kept_licences if p.startswith('/fishing-licenses/ca-'))
        us_reg_hubs = sorted(
            p for p in pages
            if p.startswith('/north-america/united-states/') and p != '/north-america/united-states/' and p.count('/') <= 5
            and pages[p]['kind'] in ('country', 'collection') and kept(p)
        )
        na_block = (
            '<section class="wrap prose-block cw-hub-accordions" data-crawl-paths="north-america-regional-directory">'
            '<h2>State, Provincial &amp; Coastal Planning Directories</h2>'
            + _accordion(
                'Canadian Provinces, Regions & Official Licence Guides',
                '<p class="cw-hub-subhead">Province &amp; Regional Trip Collections</p>'
                + _grid([('/north-america/canada/', 'All Canada fishing trips hub')] + [(p, _clean_title(pages[p])) for p in ca_hubs])
                + '<p class="cw-hub-subhead">Provincial, Territorial &amp; National Park Licences</p>'
                + _grid([(p, licence_label(p)) for p in ca_lics])
            )
            + _accordion(
                'United States State Hubs, Licences & Coastal NOAA Tide Charts',
                '<p class="cw-hub-subhead">State &amp; Regional Trip Hubs</p>'
                + _grid([(p, _clean_title(pages[p])) for p in us_reg_hubs])
                + '<p class="cw-hub-subhead">Coastal State NOAA Tide Directories</p>'
                + _grid(tide_hub_pairs)
            )
            + '</section>'
        )
        _append_keep_date(pages['/north-america/'], na_block, bump_date=False)
        counts['hub_accordions'] += 1

    if kept('/north-america/canada/'):
        ca_lics = sorted(p for p in all_kept_licences if p.startswith('/fishing-licenses/ca-'))
        ca_hubs = sorted(
            p for p in pages
            if p.startswith('/north-america/canada/') and p != '/north-america/canada/' and p.count('/') <= 5
            and pages[p]['kind'] in ('country', 'collection') and kept(p)
        )
        ca_block = (
            '<section class="wrap prose-block cw-hub-accordions" data-crawl-paths="canada-regional-directory">'
            '<h2>Canadian Provincial Fishing Licences &amp; Regional Hubs</h2>'
            + _accordion(
                'Provincial, Territorial & National Park Fishing Licences (' + str(len(ca_lics)) + ' guides)',
                _grid([(p, licence_label(p)) for p in ca_lics])
            )
            + _accordion(
                'Provinces & Canadian Fishing Regions (' + str(len(ca_hubs)) + ' hubs)',
                _grid([(p, _clean_title(pages[p])) for p in ca_hubs])
            )
            + '</section>'
        )
        _append_keep_date(pages['/north-america/canada/'], ca_block, bump_date=False)
        counts['hub_accordions'] += 1

    # Coastal US state trip hubs -> state licence + state tide hub + all NOAA tide stations in that state!
    for st_slug, st_stations in sorted(stations_by_state.items()):
        state_trip_hub = '/north-america/united-states/' + st_slug + '/'
        if not kept(state_trip_hub):
            continue
        st_name = state_labels[st_slug]
        have = _existing_hrefs(pages[state_trip_hub]['body'])
        links = []
        lic_p = '/fishing-licenses/us-' + st_slug + '/'
        if kept(lic_p) and lic_p not in have:
            links.append((lic_p, st_name + ' fishing licence fees & rules'))
        tide_p = '/tides/' + st_slug + '/'
        if kept(tide_p) and tide_p not in have:
            links.append((tide_p, 'All ' + st_name + ' 45-day NOAA tide charts'))
        for p in st_stations:
            if p not in have:
                links.append((p, pages[p].get('placeName', _clean_title(pages[p])) + ', ' + st_name + ' 45-day tide chart'))
        if links:
            st_block = (
                '<section class="wrap prose-block cw-hub-accordions" data-crawl-paths="state-tides-directory">'
                + _accordion(
                    st_name + ' NOAA Tide Station Charts & Licence Rules (' + str(len(st_stations)) + ' stations)',
                    _grid(links)
                )
                + '</section>'
            )
            _append_keep_date(pages[state_trip_hub], st_block, bump_date=False)
            counts['hub_accordions'] += 1

    # Canadian province trip hubs -> provincial licence + Parks Canada licence
    for p in sorted(pages):
        if p.startswith('/north-america/canada/') and p.count('/') == 4 and not p.endswith('/regions/') and kept(p):
            prov_slug = p.split('/')[3]
            have = _existing_hrefs(pages[p]['body'])
            links = []
            for lp in ('/fishing-licenses/ca-' + prov_slug + '/', '/fishing-licenses/ca-national-parks/'):
                if kept(lp) and lp not in have:
                    links.append((lp, licence_label(lp)))
            if links:
                _append_keep_date(
                    pages[p],
                    '<section class="wrap prose-block" data-crawl-paths="province-licences"><h2>Official Fishing Licence Rules</h2>'
                    + _grid(links) + '</section>',
                    bump_date=False,
                )

    # Continent hubs (/continents/*/) & /countries/ -> matching international licence guides & country collections
    for cont_path, countries_set in CONTINENT_COUNTRIES.items():
        if not kept(cont_path):
            continue
        have = _existing_hrefs(pages[cont_path]['body'])
        cont_lics = [
            lp for lp in all_kept_licences
            if lic_by_path.get(lp, {}).get('country') in countries_set and lp not in have
        ]
        if cont_lics:
            cont_name = _clean_title(pages[cont_path]).split(' fishing')[0]
            cont_block = (
                '<section class="wrap prose-block cw-hub-accordions" data-crawl-paths="continent-licences">'
                + _accordion(
                    cont_name + ' Official Fishing Licence & Permit Guides (' + str(len(cont_lics)) + ' jurisdictions)',
                    _grid([(lp, licence_label(lp)) for lp in cont_lics])
                )
                + '</section>'
            )
            _append_keep_date(pages[cont_path], cont_block, bump_date=False)
            counts['hub_accordions'] += 1

    if kept('/countries/'):
        have = _existing_hrefs(pages['/countries/']['body'])
        intl_lics = [
            lp for lp in all_kept_licences
            if not lp.startswith('/fishing-licenses/us-') and lp not in ('/fishing-licenses/non-resident-prices/', '/fishing-licenses/free-fishing-days/')
            and lp not in have
        ]
        if intl_lics:
            c_block = (
                '<section class="wrap prose-block cw-hub-accordions" data-crawl-paths="countries-licences">'
                '<h2>National &amp; Provincial Fishing Licence Guides by Country</h2>'
                + _accordion(
                    'Browse Official International & Canadian Licence Guides (' + str(len(intl_lics)) + ' jurisdictions)',
                    _grid([(lp, licence_label(lp)) for lp in intl_lics])
                )
                + '</section>'
            )
            _append_keep_date(pages['/countries/'], c_block, bump_date=False)
            counts['hub_accordions'] += 1

    return counts
