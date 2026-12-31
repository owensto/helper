"""Search and answer-engine upgrades that use only records already in the repo.

1. Species pages without an FAQ get a short answer box and a visible FAQ with matching FAQPage JSON-LD.
2. Two single-topic CSV files: US state licence fees and the fish species reference. Each has Dataset JSON-LD.
3. Internal links: national licence pages to recorded species, and same-genus pages to high-demand guides.
4. The fishing calendar gets an answer box. The calendar and the visitor licence calculator get a gear card at the result.
5. Embeddable tools hide site chrome, shopping links and the cookie banner when another site frames them.

No title, H1, canonical or robots value changes here.
"""
import csv
import io
import json
import re
from collections import Counter
from html import escape as E
from urllib.parse import urlencode

from index_recovery_links import _existing_hrefs, _is_kept
from max_extras import add_faq_schema, ld

DATE = '2026-12-27'
ORIGIN = 'https://castward.app'
STATE_CSV = '/data/castward-2026-us-state-fishing-license-fees.csv'
SPECIES_CSV = '/data/castward-fish-species-reference.csv'
CC_BY = 'https://creativecommons.org/licenses/by/4.0/'
PRICES = '/fishing-licenses/non-resident-prices/'
CALENDAR = '/tools/fishing-calendar/'
# Pages with Google clicks in the 2026-12-27 report, and the California target: no extra outbound link block.
NO_SPECIES_BLOCK = {'/fishing-licenses/' + x + '/' for x in ('mz', 'ph', 'lk', 'us-california')}

POPULAR = [
    ('/data/2026-2030-fishing-and-marine-timeline/', '2026–2030 U.S. fishing, FFS & marine timeline (open dataset)'),
    ('/tools/tide-moon-bite-predictor/', 'Tide, moon & current bite predictor (0–100 score)'),
    ('/tools/angler-iq-quiz/', 'Angler IQ 60-second fishing physics quiz'),
    ('/fishing-licenses/us-california/', 'California fishing license costs'),
    ('/trip-types/buoy-10-salmon/', 'Buoy 10 salmon season, tides and limits'),
    ('/species/gray-rockfish/', 'Kuromenuke (gray rockfish) size and range'),
    ('/species/copper-shark/', 'Copper shark (bronze whaler) identification'),
    ('/species/gummy-shark/', 'Gummy shark size and bag limits'),
    ('/species/giant-trevally/', 'Giant trevally size and local names'),
    ('/species/little-tunny/', 'Little tunny (false albacore) identification'),
    (CALENDAR, 'Fishing calendar 2026 and 2027'),
]
POPULAR_HUBS = ('/species/', '/trips/', '/guides/', '/fishing-licenses/', '/tools/')

# Top-impression species & licence winners that receive concise in-body angler-voiced bridges
# to Castward's 2026–2030 open marine timeline, bite predictor, and physics quiz.
FLAGSHIP_BRIDGE_SPECIES = (
    '/species/largemouth-bass/',
    '/species/smallmouth-bass/',
    '/species/rainbow-trout/',
    '/species/walleye/',
    '/species/red-drum/',
    '/species/striped-bass/',
    '/species/gray-rockfish/',
    '/species/copper-shark/',
    '/species/gummy-shark/',
    '/species/giant-trevally/',
    '/species/little-tunny/',
    '/species/common-snook/',
    '/species/tarpon/',
    '/species/chinook-salmon/',
    '/species/mahi-mahi/',
)
FLAGSHIP_BRIDGE_LICENCES = (
    '/fishing-licenses/us-california/',
    '/fishing-licenses/us-florida/',
    '/fishing-licenses/us-texas/',
    '/fishing-licenses/us-alaska/',
    '/fishing-licenses/us-michigan/',
    '/fishing-licenses/us-minnesota/',
    '/fishing-licenses/non-resident-prices/',
    '/fishing-licenses/free-fishing-days/',
)

# Each fact is on the target page with its source.
GENUS_TARGETS = {
    'Sebastes': ('/species/gray-rockfish/', 'kuromenuke (gray rockfish)', 'The {link} is the same genus. It has 14 dorsal spines and reaches 50 cm standard length.'),
    'Carcharhinus': ('/species/copper-shark/', 'copper shark (bronze whaler)', 'The {link} is the same genus. It usually has no ridge between the dorsal fins.'),
    'Mustelus': ('/species/gummy-shark/', 'gummy shark', 'The {link} is the same genus. It has flat teeth that crush its food.'),
    'Caranx': ('/species/giant-trevally/', 'giant trevally', 'The {link} is the same genus. Compare the names and the size before you identify your fish.'),
    'Euthynnus': ('/species/little-tunny/', 'little tunny (false albacore)', 'The {link} is the same genus. Compare the back pattern and the spots.'),
    'Thunnus': ('/species/little-tunny/', 'little tunny (false albacore)', 'Small tunas look alike. Compare the {link} before you identify your fish.'),
}

# Licence-record country names that differ from the FishBase country names.
FISHBASE_COUNTRY = {
    'Bosnia and Herzegovina': 'Bosnia Herzego.', 'Cook Islands': 'Cook Is.', 'Dominican Republic': 'Dominican Rep.',
    'Federated States of Micronesia': 'Micronesia', 'Saint Lucia': 'St Lucia', 'Solomon Islands': 'Solomon Is.',
    'South Korea': 'Korea (South)', 'Turkey': 'Türkiye', 'United Arab Emirates': 'Un. Arab Emir.', 'Vietnam': 'Viet Nam',
}


def a(path, label):
    return '<a href="' + E(path, quote=True) + '">' + E(label) + '</a>'


def join(items):
    items = list(items)
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]


# Country names that take "the" in a sentence.
TAKES_THE = {'United States', 'United Kingdom', 'Bahamas', 'Philippines', 'Netherlands', 'Maldives', 'Seychelles', 'Gambia'}


def in_sentence(names):
    return ['the ' + n if n in TAKES_THE else n for n in names]


def clean_regions(s):
    return [r for r in s['regions'] if not re.search(r'[.\[/(]', r)]


def english_aliases(s):
    out, seen = [], {s['name'].casefold()}
    for n in s['localNames']:
        key = n['name'].casefold()
        if n.get('language') == 'English' and key not in seen:
            seen.add(key)
            out.append(n)
    return out


def species_answer(s, relatives):
    """Return (answer text, FAQ list). Every value comes from the species catalogue record."""
    name, sci, genus = s['name'], s['scientificName'], s['scientificName'].split(' ')[0]
    water = join(w.lower() for w in s['waterTypes'])
    regions, total = clean_regions(s), len(s['regions'])
    aliases = english_aliases(s)
    answer = f'{name} ({sci}) is a {water} species in the genus {genus}.'
    where = ''
    if regions:
        if total == 1:
            where = f'FishBase records it in {in_sentence(regions)[0]}.'
        else:
            shown = in_sentence(regions[:4])
            where = f'FishBase records it in {total} countries or territories, including {join(shown)}.' if total > len(shown) else f'FishBase records it in {join(shown)}.'
        answer += ' ' + where
    if aliases:
        answer += ' English local names include ' + join(n['name'] for n in aliases[:3]) + '.'
    answer += ' Check the local size limit, bag limit and season before you keep one.'
    faq = [{'q': f'What is the scientific name of {name}?',
            'a': f'The scientific name is {sci}. FishBase lists the species as record {s["fishbaseId"]}. Use the scientific name when you check a rule, because one local name can mean different fish.'}]
    if where:
        faq.append({'q': f'Where does {name} live?',
                    'a': f'{name} lives in {water} habitats. {where} A country record does not show that fishing is open there.'})
    if aliases:
        faq.append({'q': f'What other names do anglers use for {name}?',
                    'a': 'English names in the source records include ' + join(n['name'] + (f' ({n["region"]})' if n['region'] != 'Global' else '') for n in aliases[:6]) + '.'})
    if relatives:
        faq.append({'q': f'Which fish are in the same genus as {name}?',
                    'a': f'The Castward guide lists {join(relatives[:5])} in the genus {genus}. Compare the pages before you identify your fish.'})
    return answer, faq


def install_species(pages, species, kept):
    genus_names = {}
    for s in species:
        if kept('/species/' + s['id'] + '/') and s.get('scientificName'):
            genus_names.setdefault(s['scientificName'].split(' ')[0], []).append(s['name'])
    count = 0
    for s in species:
        path = '/species/' + s['id'] + '/'
        if not kept(path) or s['taxonType'] != 'species' or not s.get('fishbaseId') or '"FAQPage"' in pages[path]['body']:
            continue
        page, marker, compare = pages[path], '<div class="wrap field-reference field-detail">', '<section id="compare-fish">'
        if marker not in page['body'] or compare not in page['body']:
            continue
        relatives = [n for n in genus_names[s['scientificName'].split(' ')[0]] if n != s['name']]
        answer, faq = species_answer(s, relatives)
        box = ('<div class="wrap"><div class="geo-answer-box" id="answer"><strong>Quick answer:</strong> ' + E(answer)
               + ' <span class="small"><a href="' + E(s['sourceUrls'][0], quote=True) + '">Source: FishBase</a></span></div></div>')
        block = ('<section id="species-questions"><h2>' + E(s['name']) + ' questions</h2>'
                 + ''.join('<details><summary>' + E(f['q']) + '</summary><p>' + E(f['a']) + '</p></details>' for f in faq) + '</section>')
        page['body'] = add_faq_schema(page['body'].replace(marker, box + marker, 1).replace(compare, block + compare, 1), faq)
        page['modified'] = max(page.get('modified', ''), DATE)
        count += 1
    return count


def state_fee_csv(benchmarks):
    rows = benchmarks['us_state_license_benchmarks']
    fields = [f for f in rows[0] if any(r.get(f) not in (None, '') for r in rows)]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fields, extrasaction='ignore', lineterminator='\n')
    w.writeheader()
    w.writerows({k: '' if r.get(k) is None else r.get(k) for k in fields} for r in rows)
    return buf.getvalue(), len(rows)


def species_csv(species, kept):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(['common_name', 'scientific_name', 'water_types', 'fishbase_record_id', 'source_url', 'castward_guide_url'])
    rows = sorted((s for s in species if s['taxonType'] == 'species' and s.get('fishbaseId')), key=lambda s: s['scientificName'])
    for s in rows:
        path = '/species/' + s['id'] + '/'
        w.writerow([s['name'], s['scientificName'], '; '.join(s['waterTypes']), s['fishbaseId'], s['sourceUrls'][0], ORIGIN + path if kept(path) else ''])
    return buf.getvalue(), len(rows)


def dataset_node(path, name, description, csv_path, variables, modified, **extra):
    return {'@context': 'https://schema.org', '@type': 'Dataset', '@id': ORIGIN + path + '#dataset', 'name': name, 'description': description,
            'url': ORIGIN + path, 'creator': {'@type': 'Organization', 'name': 'Castward', 'url': ORIGIN + '/'},
            'isAccessibleForFree': True, 'dateModified': modified, 'variableMeasured': variables,
            'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': ORIGIN + csv_path}], **extra}


def install_datasets(pages, species, kept, dist, benchmarks):
    (dist / 'data').mkdir(parents=True, exist_ok=True)
    text, states = state_fee_csv(benchmarks)
    (dist / STATE_CSV.lstrip('/')).write_text(text)
    text, fish = species_csv(species, kept)
    (dist / SPECIES_CSV.lstrip('/')).write_text(text)
    checked = benchmarks['summary']['latest_verified_date']
    fees = (f'<section class="lic-step cw-data-download" id="dataset"><h2>Download the {states}-state licence fee table</h2>'
            f'<p>The CSV file has one row for each state: the visitor 3-day, 7-day and annual cost, the resident annual cost, the free fishing days, the agency source and the check date. You can use it with a link to Castward (<a href="{CC_BY}">CC BY 4.0</a>).</p>'
            f'<p><a class="btn" href="{STATE_CSV}" download>Download state fees (CSV) ↓</a></p></section>')
    fees += ld(dataset_node(PRICES, 'US State Fishing License Fees 2026',
                            f'Resident and non-resident recreational fishing license fees for {states} US states, with free fishing days, the state agency source and the check date for each row.',
                            STATE_CSV, ['Non-resident 3-day license cost (USD)', 'Non-resident 7-day license cost (USD)', 'Non-resident annual license cost (USD)', 'Resident annual license cost (USD)', 'Free fishing days'],
                            checked, license=CC_BY, spatialCoverage='United States', temporalCoverage='2026'))
    fish_block = (f'<section class="wrap prose-block cw-data-download" id="dataset"><h2>Download the fish species reference</h2>'
                  f'<p>The CSV file lists {fish} species with the common name, the scientific name, the water types, the FishBase record and the Castward guide. FishBase is the source of the names and has its own <a href="https://www.fishbase.se/">terms of use</a>.</p>'
                  f'<p><a class="btn" href="{SPECIES_CSV}" download>Download species list (CSV) ↓</a></p></section>')
    fish_block += ld(dataset_node('/species/', 'Castward Fish Species Reference',
                                  f'Common names, scientific names, water types and FishBase record numbers for {fish} fish species that anglers look up.',
                                  SPECIES_CSV, ['Common name', 'Scientific name', 'Water types', 'FishBase record number'], DATE, isBasedOn='https://www.fishbase.se/'))
    for path, block, marker in ((PRICES, fees, '<section class="lic-step lic-more">'), ('/species/', fish_block, None)):
        body = pages[path]['body']
        if marker:
            assert marker in body, path
            pages[path]['body'] = body.replace(marker, block + marker, 1)
        else:
            pages[path]['body'] = body + block
    pages['/fishing-licenses/']['body'] += ('<section class="wrap prose-block cw-data-download"><h2>US licence fees as a spreadsheet</h2><p>Compare all '
        + str(states) + ' states in one file, or use the ' + a(PRICES, 'visitor licence cost calculator') + '.</p>'
        + f'<p><a class="btn" href="{STATE_CSV}" download>Download state fees (CSV) ↓</a></p></section>')
    marker = '<div class="cw-dataset-downloads">'
    assert marker in pages['/tools/']['body']
    pages['/tools/']['body'] = pages['/tools/']['body'].replace(marker, marker
        + f'<a class="btn outline" href="{STATE_CSV}" download>State licence fees (CSV) ↓</a><a class="btn outline" href="{SPECIES_CSV}" download>Species list (CSV) ↓</a>', 1)
    return states, fish


def install_links(pages, species, kept, licences):
    inlinks = Counter(h for p, page in pages.items() if kept(p) for h in _existing_hrefs(page['body']) if h != p)
    added = Counter()
    countries = Counter(r['country'] for r in licences)
    for r in licences:
        path = '/fishing-licenses/' + r['id'] + '/'
        if countries[r['country']] != 1 or path in NO_SPECIES_BLOCK or not kept(path):
            continue
        country = FISHBASE_COUNTRY.get(r['country'], r['country'])
        have = _existing_hrefs(pages[path]['body'])
        fish = [s for s in species if country in s['regions'] and s['taxonType'] == 'species' and kept('/species/' + s['id'] + '/') and '/species/' + s['id'] + '/' not in have]
        # The pages with the fewest links come first.
        fish.sort(key=lambda s: (inlinks['/species/' + s['id'] + '/'], len(s['regions']), s['id']))
        fish = fish[:8]
        if not fish:
            continue
        for s in fish:
            inlinks['/species/' + s['id'] + '/'] += 1
        pages[path]['body'] += ('<section class="wrap prose-block" data-recorded-species><h2>Fish recorded in ' + E(r['name']) + '</h2>'
            '<p>FishBase has a country record for each fish below. A record does not show that the season is open or that you can keep the fish.</p><ul class="recovery-hub-grid">'
            + ''.join('<li>' + a('/species/' + s['id'] + '/', s['name']) + ' <span class="small"><i>' + E(s['scientificName']) + '</i></span></li>' for s in fish) + '</ul></section>')
        if 'recovery-hub-grid' not in pages[path].get('atlasAssets', ''):
            from index_recovery_links import GRID_STYLE
            pages[path]['atlasAssets'] = pages[path].get('atlasAssets', '') + GRID_STYLE
        added['licence_to_species'] += len(fish)
    for s in species:
        path = '/species/' + s['id'] + '/'
        rule = GENUS_TARGETS.get((s.get('scientificName') or '').split(' ')[0])
        if not rule or not kept(path) or path == rule[0] or rule[0] in _existing_hrefs(pages[path]['body']):
            continue
        marker = '<section id="regulations">'
        if marker in pages[path]['body']:
            pages[path]['body'] = pages[path]['body'].replace(marker, '<p>' + rule[2].format(link=a(rule[0], rule[1])) + '</p>' + marker, 1)
            added['genus_to_target'] += 1
    for hub in POPULAR_HUBS:
        have = _existing_hrefs(pages[hub]['body'])
        items = [(p, label) for p, label in POPULAR if p not in have and kept(p)]
        if items:
            pages[hub]['body'] += ('<section class="wrap prose-block" data-popular-guides><h2>Popular Castward guides</h2><ul class="cw-hub-grid">'
                                   + ''.join('<li>' + a(p, label) + '</li>' for p, label in items) + '</ul></section>')
            added['hub_to_target'] += len(items)
    species_bridge = (
        '<div class="wrap"><p class="cw-field-bridge"><strong>Check conditions before you cast:</strong> '
        'Compare species thermal and current windows in the <a href="/data/2026-2030-fishing-and-marine-timeline/">2026–2030 Fishing &amp; Marine Timeline</a>, '
        'score today’s tide, moon, and barometer in the <a href="/tools/tide-moon-bite-predictor/">Tide, Moon &amp; Current Bite Predictor</a>, '
        'or test your drag and knot instincts with the 60-second <a href="/tools/angler-iq-quiz/">Angler IQ Physics Quiz</a>.</p></div>'
    )
    licence_bridge = (
        '<div class="wrap"><p class="cw-field-bridge"><strong>Plan the bite once your licence is sorted:</strong> '
        'Score tidal flow, moon pull, and water temperature in the <a href="/tools/tide-moon-bite-predictor/">Tide, Moon &amp; Current Bite Predictor</a>, '
        'review 2026–2030 RBFF-to-ASA, FFS, and Hoot-Owl milestones in the <a href="/data/2026-2030-fishing-and-marine-timeline/">2026–2030 Fishing &amp; Marine Timeline</a>, '
        'or run the 60-second <a href="/tools/angler-iq-quiz/">Angler IQ Physics Quiz</a> before rigging up.</p></div>'
    )
    for path in FLAGSHIP_BRIDGE_SPECIES:
        if not kept(path) or 'cw-field-bridge' in pages[path]['body']:
            continue
        body = pages[path]['body']
        marker = '<section class="wrap section cw-context-tools"'
        if marker in body:
            pages[path]['body'] = body.replace(marker, species_bridge + marker, 1)
        else:
            pages[path]['body'] = body + species_bridge
        added['flagship_species_bridges'] += 1
    for path in FLAGSHIP_BRIDGE_LICENCES:
        if not kept(path) or 'cw-field-bridge' in pages[path]['body']:
            continue
        body = pages[path]['body']
        marker = '<section class="wrap section cw-context-tools"'
        if marker in body:
            pages[path]['body'] = body.replace(marker, licence_bridge + marker, 1)
        else:
            pages[path]['body'] = body + licence_bridge
        added['flagship_licence_bridges'] += 1
    return dict(added)


def gear_card(eyebrow, title, text, items, tag, sub):
    links = ''
    for i, (label, query, slug) in enumerate(items):
        href = 'https://www.amazon.com/s?' + urlencode({'k': query, 'tag': tag, 'ascsubtag': f'castward_{sub}_{slug}'})
        links += (f'<a class="cw-calc-cta-btn{" secondary" if i else ""}" href="{E(href, quote=True)}" target="_blank" rel="sponsored nofollow noopener noreferrer" '
                  f'data-outbound="shopping" data-amz-product="{slug}" data-track-src="amz:{slug}">{E(label)} ↗</a>')
    return (f'<div class="cw-calc-cta-inline"><div class="cw-calc-cta-inline-copy"><small>{E(eyebrow)}</small><strong>{E(title)}</strong><span>{E(text)}</span></div>'
            f'<div class="cw-calc-cta-actions">{links}</div></div>')


def install_tools(pages, tag):
    body = pages[CALENDAR]['body']
    answer = ('<div class="geo-answer-box" id="answer"><strong>Quick answer:</strong> This fishing calendar lists every moon phase in 2026 and 2027 from the NASA table. '
              'The first new moon of 2027 is 7 January and the first full moon is 22 January (Universal Time). Spring tides come with new and full moons. Neap tides come with quarter moons.</div>')
    phases = re.search(r'data-cal-data>(.*?)</script>', body).group(1)
    first = {k: next(u for p, u in json.loads(phases) if p == k and u.startswith('2027')) for k in ('new', 'full')}
    assert first['new'].startswith('2027-01-07') and first['full'].startswith('2027-01-22'), first
    for marker, block, after in (
        ('<nav class="field-local-nav" aria-label="Calendar sections">', answer, False),
        ('<noscript><p>The month view needs JavaScript.', gear_card('FOR LOW-LIGHT TIDES', 'Set out before dawn or stay past dusk?', 'A headlamp keeps both hands free at the launch. A logbook records the moon, the tide and the catch.',
            [('Fishing headlamps', 'waterproof fishing headlamp red light', 'fishing-headlamp'), ('Fishing logbooks', 'waterproof fishing logbook journal weather tide', 'fishing-logbook')], tag, 'calendar'), False),
    ):
        assert marker in body, marker
        body = body.replace(marker, block + marker, 1)
    pages[CALENDAR]['body'] = body
    body = pages[PRICES]['body']
    m = re.search(r'<section class="nr-tool" id="nr-calculator".*?</section>', body, re.S)
    assert m, 'visitor licence calculator'
    pages[PRICES]['body'] = body[:m.end()] + gear_card('FOR THE TRAVELLING ANGLER', 'Do you fly or drive to another state?', 'A travel rod fits in a bag. A dry pouch keeps the licence and your phone dry.',
        [('Travel rod and reel sets', 'travel fishing rod and reel combo with case', 'travel-rod-combo'), ('Dry pouches', 'waterproof fishing license holder phone pouch', 'licence-dry-pouch')], tag, 'nonresident') + body[m.end():]
    script = ('<script>if(self!==top){document.documentElement.classList.add("cw-embedded");addEventListener("click",function(e){'
              'var l=e.target.closest&&e.target.closest("a[href]");if(l&&l.getAttribute("href")[0]!=="#")l.target="_blank"},true)}</script>')
    count = 0
    for page in pages.values():
        if 'cw-embed-box' in page['body']:
            page['atlasAssets'] = page.get('atlasAssets', '') + script
            count += 1
    return count


def install(pages, root, dist, benchmarks, holds, origin, tag):
    species = json.loads((root / 'src/species-catalog.json').read_text())['species']
    licences = json.loads((root / 'src/licenses.json').read_text())['jurisdictions']
    holds = set(holds)
    kept = lambda p: p in pages and _is_kept(p, pages[p], holds, origin)
    return {
        'species_answers': install_species(pages, species, kept),
        'dataset_rows': install_datasets(pages, species, kept, dist, benchmarks),
        'links': install_links(pages, species, kept, licences),
        'embeds': install_tools(pages, tag),
    }
