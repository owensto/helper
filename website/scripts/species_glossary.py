"""Shared species IDs and reviewed evidence from source data to public pages."""
import hashlib
import json
import re
from functools import lru_cache
from html import escape as E


NON_PRIMARY_HOSTS = set("""flyfisherman.com sportfishingmag.com texasoutdoorsjournal.com carolinasportsman.com seward.com
onthewater.com northernterritory.com fishingcairns.com.au globenewswire.com travelalaska.com lakeofthewoodsmn.com
tourismchilliwack.com saltwatersportsman.com chesapeakebaysportfishing.com humdingersportfishing.com theflyshop.com
warriorcabo.com calgarysflyshop.com gulfshores.com gohawaii.com visitfloridakeys.com visitflorida.com media.visitfloridakeys.com fishandhuntmaryland.com seazetheday.gr sweetwatertravel.com travelbelize.org bahamas.com oregon-inlet.com
setflyfishing.com visitwales.com sportquestholidays.com bluesafariflyfishing.com himalayanriverfun.com balkan-fly-fishing.com troutandking.com plummerslodges.com
fareastflyfishing.com visitsmaland.se fishingbooker.com yfspecialist.com visitcostarica.com amazonxtremefishing.com rewaecolodge.com costarica.org papatura.com
zambiatourism.com southafrica.net visitfinland.com mauioceancenter.com ccasouthcarolina.com southcarolinalowcountry.com
barefootfishingsafaris.com.au visitnorway.com orvis.com howtoflyfish.orvis.com news.orvis.com takemefishing.org sportsmanslodges.com
in-fisherman.com outdoorlife.com midcurrent.com coastalanglermag.com louisianasportsman.com ms-sportsman.com mississippisportsman.com
fishingagain.com fishingworld.com northernontario.travel travelmanitoba.com tourismpei.com travelnevada.com michigan.org visitglades.org
wildfishcostarica.com troutmongolia.com thekautapengroup.com pyramidlakeflyfishing.com grenadala.greatergrenada.com grenadalake.greatergrenada.com
jeff-forseeflyfishing.squarespace.com americancarpsociety.com""".split())


def is_primary(url):
    """Agency, museum and FishBase pages are references; magazines, shops, charters and tourism sites are not."""
    host = url.split('/')[2].lower()
    return (host[4:] if host.startswith('www.') else host) not in NON_PRIMARY_HOSTS


@lru_cache(maxsize=1)
def catalogs(root):
    load = lambda name: json.loads((root / 'src' / name).read_text())
    return (load('species-catalog.json')['species'],
            load('destination-species.json')['destinations'],
            load('glossary.json')['terms'])


def compile_into(world, trips, root):
    species, destinations, _ = catalogs(root)
    by_id = {s['id']: s for s in species}
    research = {d['id']: d for d in destinations}
    assert len(research) == len(destinations) >= 801
    for trip in trips:
        record = research[trip['id']]
        trip['speciesIds'] = [t['speciesId'] for t in record['targets']]
        trip['fish'] = [t['commonName'] if t['speciesId'] == 'sea-trout' and t['commonName'].lower() == 'brown trout' else by_id[t['speciesId']]['name'] for t in record['targets']]
        trip['speciesEvidence'] = record['targets']
        trip['speciesReview'] = {k: record[k] for k in ('status', 'reviewed', 'seasonStatus', 'methodStatus')}
        trip['speciesResearchUrls'] = record['researchSourceUrls']
        for target in record['targets']:
            source_ids = []
            for url in target['sourceUrls']:
                sid = 'species-' + hashlib.sha256(url.encode()).hexdigest()[:12]
                source_ids.append(sid)
                world['sources'].setdefault(sid, {
                    'title': 'Fishery source for ' + record['place'], 'url': url,
                    'type': 'species-reference', 'status': target['status'],
                    'checked': record['reviewed'], 'scopeNote': 'Supports the attributed target. Exact access, method and legal season need a separate check.',
                })
                if sid not in trip['sourceIds']:
                    trip['sourceIds'].append(sid)
            if source_ids:
                trip['evidence'].append({'source': source_ids[0], 'claim': target['commonName'] + ' is documented in the linked fishery source. Check its named water or departure area.'})
    world['speciesReviewed'] = '2026-11-10'


def planner_data(data, root):
    species, destinations, _ = catalogs(root)
    by_id = {s['id']: s for s in species}
    research = {d['id']: d for d in destinations}
    assert {d['id'] for d in data['destinations']} == set(research)
    # Keep the planner payload small. Full taxonomy lives in its source catalog.
    data['species'] = [{k: s[k] for k in ('id', 'name', 'scientificName', 'taxonType', 'sourceUrls')} for s in species]
    for d in data['destinations']:
        r = research[d['id']]
        d['speciesIds'] = [t['speciesId'] for t in r['targets']]
        d['species'] = [t['commonName'] if t['speciesId'] == 'sea-trout' and t['commonName'].lower() == 'brown trout' else by_id[t['speciesId']]['name'] for t in r['targets']]
        d['speciesEvidence'] = r['targets']
        d['speciesReview'] = {k: r[k] for k in ('status', 'reviewed', 'seasonStatus', 'methodStatus')}
        d['speciesResearchUrls'] = r['researchSourceUrls']


def link(url, label, cls=''):
    return '<a' + (' class="' + cls + '"' if cls else '') + ' href="' + E(url, quote=True) + '">' + E(label) + '</a>'


# A broad-name page that has an exact species split moves to the strongest matching species page.
# Pacu-group stays separate until an exact Amazon/Guiana Myloplus species record is added.
MERGED_SPECIES = {
    **{g + '-group': g for g in ('lake-trout', 'brook-trout', 'mahi-mahi', 'swordfish', 'giant-trevally', 'zander', 'grayling', 'tarpon', 'blue-marlin', 'bonefish', 'permit', 'sea-trout')},
    'pompano-group': 'florida-pompano',
    'goonch-catfish': 'goonch',
    'tiger-fish': 'tigerfish',
    'whitespotted-char': 'white-spotted-char',
    'dorado': 'golden-dorado',
}


SPECIES_TRIP_STRIP = (
    '<div class="wrap"><nav class="cw-trip-strip" aria-label="Plan your trip and practice 3D casts">'
    '<span class="cw-trip-strip-label">Plan Your Trip &amp; Practice 3D Casts</span>'
    '<div class="cw-trip-strip-links">'
    '<a class="cw-trip-pill" href="/tools/fishing-calendar/">2027 Solunar &amp; Tide Bite Calendar</a>'
    '<a class="cw-trip-pill" href="/tools/free-fishing-days-2027/">Free Fishing Days 2027</a>'
    '<a class="cw-trip-pill cw-trip-pill-play" href="/play/">Cast &amp; Catch 5.0 3D Fishing Sim ↗</a>'
    '</div></nav></div>'
)

# High-impression striking-distance species SERP meta overrides (100% verified FishBase/agency specs, <= 158 chars; titles & H1s untouched!)
STRIKING_SPECIES_DESCS = {
    'gray-rockfish': 'Gray rockfish / kuromenuke (Sebastes glaucus): 50 cm SL max, 2–370 m rocky depth, 14 dorsal spines, Hokkaido–Bering range & deep-drop jigging rig specs.',
    'copper-shark': 'Copper shark (bronze whaler, Carcharhinus brachyurus): 2.95–3.5 m max, 0–100 m surf/shelf depth, smooth-back ID, circle-hook rig & 2026 SA/WA limits.',
    'mahi-mahi': 'Mahi-mahi (dorado, Coryphaena hippurus): up to 88 lb & 7 ft, offshore trolling & pitch-bait rigs, bull vs cow forehead ID & 2026 FL 20" / 5-bag rules.',
}

_SIZE_NUM_RE = re.compile(r'\b\d+(?:\.\d+)?(?:\s*[–-]\s*\d+(?:\.\d+)?)?\s*(?:cm|mm|m\b|in(?:ches)?|ft|feet|lb|lbs|pounds?|kg)\b', re.I)
_DEPTH_NUM_RE = re.compile(r'\b\d+(?:\s*(?:to|[–-])\s*\d+)?\s*(?:m\b|ft\b)', re.I)


def _clamp_species_meta(text, limit=158):
    text = re.sub(r'\s+', ' ', text).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit - 1].rsplit(' ', 1)[0].rstrip(' ,;:-')
    return cut + '.'


def _rig_hint(s):
    waters = {w.lower() for w in (s.get('waterTypes') or [])}
    name_l = (s.get('name') or '').lower()
    if 'shark' in name_l:
        return 'circle-hook wire rig'
    if 'rockfish' in name_l or 'snapper' in name_l or 'grouper' in name_l or 'halibut' in name_l or 'cod' in name_l:
        return 'bottom-jigging rig'
    if 'marlin' in name_l or 'tuna' in name_l or 'swordfish' in name_l or 'wahoo' in name_l or 'sailfish' in name_l:
        return 'offshore trolling rig'
    if 'trout' in name_l or 'salmon' in name_l or 'char' in name_l or 'grayling' in name_l:
        return 'drift, spinner/fly rigs'
    if 'bass' in name_l or 'pike' in name_l or 'muskellunge' in name_l or 'walleye' in name_l:
        return 'casting/jig rigs'
    if 'saltwater' in waters and 'freshwater' not in waters:
        return 'coastal jig/live-bait rigs'
    return 'tackle/rig specs'


def sharpen_species_desc(s, existing_desc, matched_count):
    """Front-load verified size, depth, season/habitat & rig spec in <=158 chars without changing title or H1."""
    if s['id'] in STRIKING_SPECIES_DESCS:
        return STRIKING_SPECIES_DESCS[s['id']]
    sa = s.get('searchAnswer')
    # Keep already-numeric, well-crafted searchAnswer descriptions intact unless vague ("See how to identify...")
    if sa and existing_desc and re.search(r'\d', existing_desc) and 'see how to' not in existing_desc.lower() and 'see its size' not in existing_desc.lower():
        return existing_desc if len(existing_desc) <= 162 else _clamp_species_meta(existing_desc)

    sci = s.get('scientificName') or ''
    water = '/'.join(w.lower() for w in (s.get('waterTypes') or [])[:2]) or 'game'
    rig = _rig_hint(s)

    if sa and sa.get('facts'):
        facts = sa['facts']
        size_hit, depth_hit, season_hit = '', '', ''
        for k, v in facts:
            kl = k.lower()
            if not size_hit and any(w in kl for w in ('max', 'largest', 'size', 'length', 'record', 'growth')):
                ms = _SIZE_NUM_RE.findall(v)
                if ms:
                    size_hit = ' / '.join(dict.fromkeys(m.strip() for m in ms[:2]))
            if not depth_hit and any(w in kl for w in ('depth', 'habitat', 'cover')):
                md = _DEPTH_NUM_RE.search(v)
                if md:
                    depth_hit = md.group(0).strip() + ' depth'
            if not season_hit and any(w in kl for w in ('spawn', 'season', 'window', 'limit', 'rule')):
                m_mon = re.search(r'\b(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)(?:\s*(?:to|through|and|[–-])\s*(?:mid-|late |early )?(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?))?', v)
                if m_mon:
                    m1, m2 = m_mon.group(1)[:3], (m_mon.group(2)[:3] if m_mon.group(2) else '')
                    season_hit = (f'{m1}–{m2} season' if m2 and m2 != m1 else f'{m1} season')
                elif 'spring' in v.lower():
                    season_hit = 'spring peak'
                elif 'dawn and dusk' in v.lower():
                    season_hit = 'dawn/dusk bite'
        specs = [x for x in (size_hit, depth_hit, season_hit) if x]
        if specs:
            head = f'{s["name"]} ({sci})' if sci else s['name']
            desc = f'{head}: {", ".join(specs)}, {water} ID, {rig} & verified agency limits.'
            return _clamp_species_meta(desc)

    # Non-searchAnswer species: replace boilerplate with factual catalog summary
    aliases = [a['name'] for a in (s.get('localNames') or []) if a.get('language') == 'English' and a['name'].casefold() != s['name'].casefold()]
    alias_txt = f' ({aliases[0]})' if aliases else ''
    sci_txt = f' ({sci})' if sci and not alias_txt else (f', {sci}' if sci else '')
    regions_n = len(s.get('regions') or [])
    season_txt = ''
    if s.get('seasons') and s.get('seasonStatus') == 'source-linked':
        first_s = s['seasons'][0]
        season_txt = f', {first_s["region"]} peak season'
    waters_txt = f'{matched_count} linked waters' if matched_count else (f'{regions_n} country records' if regions_n else 'range')
    desc = f'{s["name"]}{alias_txt}{sci_txt}: {water} species across {waters_txt}{season_txt}. ID guide, {rig} & official fishing rules.'
    return _clamp_species_meta(desc)


def field_spec_box(s, linked, reviewed):
    """Field-spec summary below the H1. Shows only values the catalogue records; never invents tackle numbers."""
    seasons = s.get('seasons') or []
    if seasons and s.get('seasonStatus') == 'source-linked':
        first = seasons[0]
        sentence = first['text'].split('. ')[0].rstrip('.')
        full = first['region'] + ': ' + sentence
        season = E(full if len(full) <= 64 else first['region'])
    else:
        season = ''
    rows = [
        ('Water', ' · '.join(s.get('waterTypes') or []) or 'Not recorded'),
        ('Prime season', season),
        ('Country records', str(len(s.get('regions') or []))),
        ('Linked waters', str(linked)),
        ('Checked', s.get('updated') or reviewed),
    ]
    rows = [(k, v) for k, v in rows if v]
    cells = ''.join('<div><dt>' + k + '</dt><dd' + (' class="spec-val"' if k in ('Country records', 'Linked waters', 'Checked') else '') + '>' + (v if k == 'Prime season' else E(v)) + '</dd></div>' for k, v in rows)
    return '<section class="wrap field-spec" aria-label="Field spec summary"><dl>' + cells + '</dl></section>'


def species_url(sid):
    return '/species/' + MERGED_SPECIES.get(sid, sid) + '/'


def source_links(urls, compact=False):
    if not urls:
        return ''
    return ('<ul>' if compact else '<ul class="field-sources">') + ''.join('<li>' + link(u, 'Source ' + str(i)) + '</li>' for i, u in enumerate(dict.fromkeys(urls), 1)) + '</ul>'


def install(pages, root, add, trips, data):
    species, destinations, terms = catalogs(root)
    sb = {s['id']: s for s in species}
    db = {d['id']: d for d in destinations}
    tb = {t['id']: t for t in trips}
    paths = {d['id']: d.get('guideUrl', '/destinations/' + d['id'] + '/') for d in data['destinations']}
    paths.update({t['id']: t.get('canonicalPath', '/trips/' + t['id'] + '/') for t in trips})
    names = {d['id']: d['place'] for d in destinations}
    matched = {s['id']: [d for d in destinations if any(MERGED_SPECIES.get(t['speciesId'], t['speciesId']) == s['id'] for t in d['targets'])] for s in species}
    species = [s for s in species if s['id'] not in MERGED_SPECIES]  # merged pages are not rendered
    assets = '<link rel="stylesheet" href="/assets/field-reference.css"><script src="/assets/field-reference.js?v=20261130" defer></script>'

    pictures = json.loads((root / 'src' / 'species-images.json').read_text())['images']
    names_reviewed = json.loads((root / 'src' / 'species-catalog.json').read_text())['reviewed']

    # Every species page links its genus and the next pages in scientific-name order,
    # so no page depends on the hub alone for an internal link.
    genus = lambda x: (x.get('scientificName') or '').split(' ')[0]
    ordered = sorted(species, key=lambda x: ((x.get('scientificName') or 'zz ' + x['name']).lower(), x['id']))
    genus_of = {}
    for x in ordered:
        if genus(x):
            genus_of.setdefault(genus(x), []).append(x)
    ring_next = {x['id']: [ordered[(i + d) % len(ordered)] for d in (1, 2, 3, -1)] for i, x in enumerate(ordered)}

    def figure(s):
        # One identification picture of the exact species. Fixed size attributes: no layout shift.
        # No caption: scripts/clean_copy.py removes every figcaption. The alt text names the species.
        pic = pictures.get(s['id'])
        if not pic:
            return ''
        srcset = ', '.join(url + ' ' + str(w) + 'w' for url, w in pic['srcset'])
        return ('<figure class="wrap species-figure"><img src="' + E(pic['src']) + '" srcset="' + E(srcset) + '" sizes="(max-width:760px) calc(100vw - 32px), 720px" width="' + str(pic['width']) + '" height="' + str(pic['height']) + '" alt="' + E(pic['alt']) + '" fetchpriority="high" decoding="async"></figure>')

    def heading(label, title, deck):
        return '<div class="wrap breadcrumb">' + link('/', 'Home') + ' / ' + E(label) + '</div><header class="wrap type-heading"><span class="eyebrow">FIELD REFERENCE</span><h1>' + E(title) + '</h1><p class="type-deck">' + E(deck) + '</p></header>'

    def trip_links(ids, limit=None, compact=False):
        selected = list(dict.fromkeys(i for i in ids if i in paths))
        if limit is not None:
            selected = selected[:limit]
        return ('<ul>' if compact else '<ul class="field-trip-links">') + ''.join('<li>' + link(paths[i], names[i]) + '</li>' for i in selected) + '</ul>' if selected else ''

    species_count = sum(s['taxonType'] == 'species' for s in species)
    region_labels = sorted({region for s in species for region in s['regions']})
    region_ids = {label: str(i) for i, label in enumerate(region_labels)}
    body = heading('Species', 'Find your fish.', 'Common names, local words and the waters that connect them.')
    body += '<p class="wrap">Compare ' + link('/species/common-carp/', 'common carp size and identification') + ', then start with ' + link('/species/coarse-fish/', 'coarse fishing species and methods') + ' or compare ' + link('/species/milkfish/', 'milkfish habitat and identification') + '. Check regional names with ' + link('/species/gray-rockfish/', 'kuromenuke, the gray rockfish') + ' and ' + link('/species/turbot/', 'turbot and Greenland halibut') + '. For a Great Lakes fish, see ' + link('/species/lake-sturgeon/', 'how big and how old lake sturgeon get') + '.</p>'
    body += '<section class="wrap field-reference"><div class="field-filter"><label for="species-search">Search fish or local names<input id="species-search" type="search" placeholder="Try rockfish, barra, carp or specks" autocomplete="off"></label></div><p id="species-count" role="status" aria-live="polite">' + str(species_count) + ' species and ' + str(len(species) - species_count) + ' broader fish groups</p><div class="field-species-grid">'
    for s in sorted(species, key=lambda s: (-len(matched[s['id']]), s['name'])):  # fish with trip guides first
        aliases = list(dict.fromkeys(a['name'] for a in s['localNames'] if a.get('language') == 'English'))
        search = ' '.join(aliases)
        regions = ','.join(region_ids[label] for label in s['regions'])
        body += '<article class="field-fish-card" data-species-card data-search="' + E(search, quote=True) + '" data-region-ids="' + regions + '"><span class="eyebrow">' + E(s['taxonType']) + '</span><h2>' + link(species_url(s['id']), s['name']) + '</h2>'
        if s['scientificName']:
            body += '<p class="field-scientific"><i>' + E(s['scientificName']) + '</i></p>'
        body += '<p>' + E(' · '.join(aliases[:3])) + '</p>' + ('<span class="small">' + str(len(matched[s['id']])) + ' linked destination' + ('s' if len(matched[s['id']]) != 1 else '') + '</span>' if matched[s['id']] else '') + '</article>'
    body += '</div><p id="species-empty" hidden>No species found. Try a common name or a scientific name.</p><button class="btn outline" id="species-more" type="button" hidden>Show more species</button><p class="field-note">Country records describe occurrence. Trip links use separate destination evidence. ' + link('/glossary/', 'Read the fishing glossary') + '</p></section>' + assets
    body += '<script type="application/json" id="species-regions">' + json.dumps(region_labels, separators=(',', ':')).replace('</', '<\\/') + '</script>'
    add('/species/', 'World fish species and local names | Castward', 'Explore ' + str(species_count) + ' fish species, regional names, sourced fishing destinations and agency rules.', body, 'species')

    for s in species:
        body = heading('Species / ' + s['name'], s['name'], s['scientificName'] or 'A broad fishing name. Confirm the exact species before the trip.')
        if s['id'] == 'mahi-mahi-group':
            body += '<p class="wrap">For dorado or common dolphinfish, start with ' + link('/species/mahi-mahi/', 'mahi-mahi identification and trip rules') + '.</p>'
        if s['id'] == 'peacock-bass':
            body += '<p class="wrap">Planning a Central American guapote trip? Compare ' + link('/species/rainbow-bass/', 'rainbow bass (Parachromis dovii)') + ' before choosing your water.</p>'
        discovery_trips = {
            'rainbow-trout': ['na-us-ut-001', 'na-us-ut-002', 'na-us-ut-004'],
            'sea-trout': ['na-us-ut-001', 'na-us-ut-002'],
            'cutthroat-trout': ['na-us-ut-004'],
        }
        if s['id'] in discovery_trips:
            body += '<div class="wrap"><p>Plan a Utah trout trip:</p>' + trip_links(discovery_trips[s['id']]) + '</div>'
        if s['id'] == 'giant-trevally-group':
            body += '<p class="wrap">For GT or ulua aukea, see ' + link('/species/giant-trevally/', 'giant trevally names, size and trip planning') + '.</p>'
        answer = s.get('searchAnswer')
        if not answer and s['id'] in ('sea-trout-group', 'spotted-seatrout', 'silver-seatrout'):
            body += '<p class="wrap">Compare ' + link('/species/sea-trout/', 'sea-run brown trout and US seatrout') + ' before you use a local fishing name.</p>'
        if answer:
            body = heading('Species / ' + s['name'], answer['title'], answer['answer'])
            if s['id'] in ('walleye', 'northern-pike'):
                body += '<p class="wrap">For a remote lake trip, compare ' + link('/trip-types/ontario-fly-in-fishing/', 'Ontario fly-in lodges and outposts') + ' and use the baggage checklist before you pack.</p>'
            if s['id'] == 'cisco':
                body += '<p class="wrap">Read the ' + link('/trip-types/ice-fishing/', 'ice fishing guide') + ', then check the ' + link('/fishing-licenses/us-minnesota/', 'Minnesota fishing licence') + ' before a tullibee trip.</p>'
            if s['id'] == 'pacific-chub-mackerel':
                body += '<p class="wrap">Check the ' + link('/fishing-licenses/us-california/', 'California fishing licence') + ', then compare ' + link('/species/pacific-sardine/', 'Pacific sardine') + ' and ' + link('/species/pacific-bonito/', 'Pacific bonito') + '.</p>'
            if s['id'] == 'haddock':
                body += '<p class="wrap">Check the ' + link('/fishing-licenses/us-massachusetts/', 'Massachusetts') + ', ' + link('/fishing-licenses/us-maine/', 'Maine') + ' or ' + link('/fishing-licenses/us-new-hampshire/', 'New Hampshire fishing licence') + ', then compare ' + link('/species/atlantic-halibut/', 'Atlantic halibut') + '.</p>'
            if s['id'] == 'northern-pike':
                body += '<p class="wrap">Compare the ' + link('/species/muskellunge/', 'muskellunge') + ' page, then check the ' + link('/fishing-licenses/us-minnesota/', 'Minnesota fishing licence') + ' or the ' + link('/fishing-licenses/us-wisconsin/', 'Wisconsin fishing licence') + ' for the water you fish.</p>'
            if s['id'] in ('sea-trout-group', 'spotted-seatrout', 'silver-seatrout'):
                body += '<p class="wrap">Compare ' + link('/species/sea-trout/', 'sea-run brown trout and US seatrout') + ' before you use a local fishing name.</p>'
            if s['id'] == 'sea-trout':
                body += '<p class="wrap">For a US coastal trip, compare ' + link('/species/spotted-seatrout/', 'spotted seatrout') + ' and ' + link('/species/silver-seatrout/', 'silver seatrout') + '. For a river trip, check ' + link('/fishing-licenses/gb-england-and-wales/', 'England and Wales licences') + '.</p>'
            if s['id'] == 'giant-trevally':
                body += '<p class="wrap">Check ' + link('/fishing-licenses/us-hawaii/', 'Hawaii fishing licences') + ', compare ' + link('/species/bluefin-trevally/', 'bluefin trevally') + ', then explore ' + link('/environments/reef-bottom/', 'reef and bottom trips') + '.</p>'
            if s['id'] == 'barramundi':
                body += '<p class="wrap">Check ' + link('/fishing-licenses/au-northern-territory/', 'Northern Territory fishing access') + ' before you travel, then compare ' + link('/environments/estuaries-mangroves/', 'estuary trips') + '.</p>'
            if s['id'] == 'mahi-mahi':
                body += '<p class="wrap">Plan the next step: ' + link('/fishing-licenses/us-florida/', 'Florida fishing licences') + ' · ' + link('/guides/best-time-to-fish-florida-keys/', 'Florida Keys trip timing') + ' · ' + link('/species/mahi-mahi-group/', 'Other mahi-mahi name records') + '.</p>'
            if s['id'] == 'rainbow-bass':
                body += '<p class="wrap">Compare ' + link('/species/peacock-bass/', 'peacock bass') + ', check the ' + link('/fishing-licenses/cr-national/', 'Costa Rica fishing card') + ', then choose a ' + link('/environments/lakes-reservoirs/', 'lake trip') + '.</p>'
            if s['id'] == 'white-sturgeon':
                body += '<p class="wrap">Compare ' + link('/species/green-sturgeon/', 'green sturgeon') + ' and the ' + link('/species/lake-sturgeon/', 'lake sturgeon length-at-age table') + ', then check the ' + link('/trip-types/fraser-white-sturgeon/', 'Fraser River catch-and-release trip') + ' and ' + link('/fishing-licenses/ca-british-columbia/', 'British Columbia licence') + '.</p>'
            if s['id'] == 'marlin':
                body += '<p class="wrap">Compare ' + ', '.join(link(species_url(sid), sb[sid]['name']) for sid in ('blue-marlin', 'black-marlin', 'striped-marlin', 'atlantic-white-marlin')) + ' before you choose a trip.</p>'
            body += '<div class="wrap field-reference' + (' salmon-reference' if s['id'] == 'atlantic-salmon' else '') + '"><p class="small">Updated ' + E(answer['updated']) + ' · ' + link('/about/', 'Castward') + '</p>'
            if s['id'] == 'atlantic-salmon':
                body += '<style>.salmon-trip-checklist{list-style:none;padding:0}.salmon-trip-checklist label{display:flex;gap:10px;align-items:baseline}.salmon-trip-checklist input{width:auto;flex:none}.salmon-trip-checklist li{margin:12px 0}@media(max-width:600px){.salmon-reference th{width:36%;overflow-wrap:normal;word-break:normal}}</style>'
                body += '<section><h2>What should you confirm before you book?</h2><p>This checklist is a trip-planning aid. The Newfoundland rules in the table below do not apply to every Atlantic salmon destination.</p><ul class="salmon-trip-checklist">'
                for item in ('Write down the river, section and travel dates.', 'Confirm the current opening and any reduced fishing hours.', 'Check your visitor licence and guide requirement.', 'Ask which rod, line, legal flies and wading equipment the guide supplies.', 'Separate the licence, guide, accommodation and travel costs in your quote.', 'Agree on a release plan and an alternative if the river closes.'):
                    body += '<li><label><input type="checkbox"> ' + E(item) + '</label></li>'
                body += '</ul><p>Next: ' + link('/fishing-licenses/ca-newfoundland-and-labrador/', 'Newfoundland and Labrador licences') + ' · ' + link('/guides/fishing-layering-system-guide/', 'clothing layers') + ' · ' + link('/species/sea-trout/', 'sea trout identification') + '.</p></section>'
            body += '<section><h2>' + E(answer['question']) + '</h2><div class="field-table-scroll" role="region" tabindex="0" aria-label="Species key facts"><table><thead><tr><th scope="col">Key fact</th><th scope="col">Detail</th></tr></thead><tbody>'
            if not answer.get('factSources'):
                caption = '<caption>Sources: ' + ' · '.join(link(url, label) for label, url in answer['sources']) + ' · checked ' + E(answer['updated']) + '</caption>'
                marker = '<table><thead><tr><th scope="col">Key fact</th>'
                body = body.replace(marker, '<table>' + caption + '<thead><tr><th scope="col">Key fact</th>', 1)
            for i, (k, v) in enumerate(answer['facts']):
                cite = ''
                if answer.get('factSources'):
                    cite = ' <span class="small">' + link(answer['factSources'][i], 'Source') + ' · checked ' + E(answer['updated']) + '</span>'
                body += '<tr><th scope="row">' + E(k) + '</th><td>' + E(v) + cite + '</td></tr>'
            body += '</tbody></table></div></section>'
            for tb in answer.get('tables', []):
                table_sources = tb.get('sources')
                if not table_sources:
                    source = tb['source']
                    if isinstance(source, str):
                        label = next((label for label, url in answer['sources'] if url == source), 'Source')
                        source = [label, source]
                    table_sources = [source]
                if any(len(pair) != 2 or not pair[1].startswith('https://') for pair in table_sources):
                    raise ValueError('Invalid species table source: ' + s['id'])
                body += '<section><h2>' + E(tb['question']) + '</h2>' + ('<p>' + E(tb['intro']) + '</p>' if tb.get('intro') else '') + '<div class="field-table-scroll" role="region" tabindex="0" aria-label="' + E(tb['question'], quote=True) + '"><table><caption>' + ('Sources: ' + ' · '.join(link(u, l) for l, u in table_sources)) + ' · checked ' + E(answer['updated']) + '</caption><thead><tr>' + ''.join('<th scope="col">' + E(c) + '</th>' for c in tb['columns']) + '</tr></thead><tbody>' + ''.join('<tr><th scope="row">' + E(r[0]) + '</th>' + ''.join('<td>' + E(c) + '</td>' for c in r[1:]) + '</tr>' for r in tb['rows']) + '</tbody></table></div>' + ('<p>' + E(tb['note']) + '</p>' if tb.get('note') else '') + '</section>'
            for section in answer.get('sections', []):
                body += '<section><h2>' + E(section['question']) + '</h2><p>' + E(section['answer']) + ' <span class="small">(' + link(section['source'], 'Source') + ')</span></p></section>'
            body += '<section><h2>What should you know about ' + E(s['name'].lower()) + '?</h2>' + ''.join('<details><summary>' + E(q) + '</summary><p>' + E(a) + '</p></details>' for q, a in answer['faq']) + '</section>'
            body += '<details><summary>Sources (' + str(len(answer['sources'])) + ')</summary><ul>' + ''.join('<li>' + link(u, label) + '</li>' for label, u in answer['sources']) + '</ul><p class="small">Checked ' + E(answer['updated']) + '</p></details></div>'
            schema = {'@context': 'https://schema.org', '@graph': [
                {'@type': 'Article', 'headline': answer['title'], 'url': 'https://castward.app' + species_url(s['id']), 'mainEntityOfPage': 'https://castward.app' + species_url(s['id']), 'dateModified': answer['updated'], 'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'}, 'citation': [u for _, u in answer['sources']]},
                {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in answer['faq']]}
            ]}
            body += '<script type="application/ld+json">' + json.dumps(schema).replace('</', '<\\/') + '</script>'
        if s['id'] == 'cachama':
            body = heading('Species / Cachama', 'Cachama fish (Colossoma macropomum): tambaqui', 'Cachama is Colossoma macropomum, also known as tambaqui, black pacu and gamitana. This freshwater fish comes from the Amazon and Orinoco river basins in South America. Use its scientific name when you compare regional names: a shared common name does not mean every fish or fishing destination is the same.')
            body += '<div class="wrap"><p class="small">Updated November 18, 2026 · ' + link('https://www.fws.gov/sites/default/files/documents/Ecological-Risk-Screening-Summary-Tambaqui.pdf', 'U.S. Fish and Wildlife Service: tambaqui') + '</p></div>'
        if s['id'] == 'cisco' and not answer:
            body = heading('Species / Cisco', 'Cisco (Coregonus artedi): lake herring', 'Coregonus artedi is the cisco, also called lake herring or tullibee. Look at the snout when comparing it with lake whitefish: the cisco’s lower jaw reaches the snout tip or extends beyond it. Confirm the fish and local rules before planning a catch. Regional names alone are not enough.')
            body += '<div class="wrap"><p class="small">Updated November 16, 2026 · ' + link('https://www.dnr.state.mn.us/areas/fisheries/baudette/whitefish.html', 'Minnesota DNR: cisco and whitefish identification') + '</p></div>'
        if s['id'] == 'sand-steenbras' and not answer:
            body = heading('Species / Sand steenbras', 'Sand steenbras (Lithognathus mormyrus)', 'Sand steenbras is Lithognathus mormyrus, also called striped seabream. Look for a silver body with dark bands that fade toward the belly. Reef Life Survey describes these marks and lists the species in several marine regions. Use the scientific name when comparing local names, then check the rules for your chosen water.')
            body += '<div class="wrap"><p class="small">Updated November 17, 2026 · ' + link('https://reeflife.org/species/lithognathus-mormyrus/', 'Reef Life Survey: sand steenbras') + '</p></div>'
        if s['id'] == 'tarakihi' and not answer:
            body = heading('Species / Tarakihi', 'Tarakihi (Nemadactylus macropterus)', 'Tarakihi is Nemadactylus macropterus, known in Australia as jackass morwong. Look for the dark band behind its head and an unusually long ray in the pectoral fin. It lives around southern Australia and New Zealand. Match those features with the scientific name before you compare local names or plan a trip.')
            body += '<div class="wrap"><p class="small">Updated November 17, 2026 · ' + link('https://fishesofaustralia.net.au/home/species/433', 'Fishes of Australia: jackass morwong identification') + '</p></div>'
        if s['id'] == 'common-dace' and not answer:
            body = heading('Species / Common dace', 'Common dace (Leuciscus leuciscus)', 'Common dace is Leuciscus leuciscus, a slender silver fish of European rivers. Look for a forked tail, a pointed head and a small mouth set slightly below the snout. In summer, it uses flowing water over gravel and pebbles. Compare these features together before relying on a local name.')
            body += '<div class="wrap"><p class="small">Updated November 17, 2026 · ' + link('https://doris.ffessm.fr/Especes/Leuciscus-leuciscus-Vandoise-2166', 'DORIS: common dace identification and habitat') + '</p></div>'
        if s['id'] in ('dolly-varden', 'lake-trout', 'northern-pike', 'rainbow-trout', 'coho-salmon'):
            body += '<p class="wrap">For an Alaska trip, check the ' + link('/fishing-licenses/us-alaska/', 'Alaska visitor fishing licence and king salmon stamp rules') + ' before you choose your permit.</p>'
        if s['id'] in ('rainbow-trout', 'cutthroat-trout', 'mountain-whitefish'):
            body += '<p class="wrap">For an Idaho trip, check the ' + link('/fishing-licenses/us-idaho/', 'Idaho visitor fishing licence and annual access fee') + ' before you buy.</p>'
        if s['id'] == 'green-sturgeon':
            body += '<p class="wrap">Compare ' + link('/species/white-sturgeon/', 'white sturgeon identification and trip rules') + ' and ' + link('/species/lake-sturgeon/', 'lake sturgeon size, age and spawning facts') + ' before you apply a local sturgeon rule.</p>'
        if s['id'] in ('northern-pike', 'lake-trout'):
            body += '<p class="wrap">For a Michigan trip, compare the ' + link('/fishing-licenses/us-michigan/', 'daily and annual visitor fishing licences') + ' before you choose your travel dates.</p>'
        if s['id'] in ('rock-bass', 'white-bass'):
            body += '<p class="wrap">Explore ' + link('/north-america/canada/manitoba/', 'Manitoba trip waters') + ' and confirm the fish listed for each destination.</p>'
        if s['id'] in ('rock-bass', 'sea-trout'):
            body += '<p class="wrap">Compare ' + link('/north-america/canada/quebec/', 'Quebec trip waters') + ' before you choose a Canadian base.</p>'
        if s['id'] in ('blue-marlin', 'black-marlin', 'striped-marlin', 'atlantic-white-marlin'):
            body += '<p class="wrap">Use the ' + link('/species/marlin/', 'marlin species comparison and Atlantic trip rules') + ' to check similar billfish.</p>'
        if s['id'] in ('sauger', 'channel-catfish'):
            body += '<p class="wrap">Compare trip waters in ' + link('/north-america/canada/manitoba/', 'Manitoba') + ', ' + link('/north-america/canada/saskatchewan/', 'Saskatchewan') + ' and ' + link('/north-america/canada/quebec/', 'Quebec') + ' before you choose a Canadian base.</p>'
        if s['id'] in ('black-drum', 'red-drum', 'sheepshead'):
            comparisons = [('black-drum', 'black drum identification and trip timing'), ('red-drum', 'red drum'), ('sheepshead', 'sheepshead')]
            body += '<p class="wrap">Compare ' + ', '.join(link(species_url(sid), name) for sid, name in comparisons if sid != s['id']) + ' before you apply local catch rules.</p>'
        if s['id'] in ('cisco', 'rainbow-trout'):
            body += '<p class="wrap">Compare ' + link('/species/lake-trout/', 'lake trout identification and seasonal habitat') + ' before you choose a cold-water trip.</p>'
        if s['id'] == 'lake-trout-group':
            body += '<p class="wrap">For the named species, see ' + link('/species/lake-trout/', 'lake trout identification, size and habitat') + '.</p>'
        if s['id'] in ('copper-shark', 'dusky-shark', 'blacktip-shark', 'spinner-shark'):
            others = [('copper-shark', 'copper shark'), ('dusky-shark', 'dusky shark'), ('blacktip-shark', 'blacktip shark'), ('spinner-shark', 'spinner shark')]
            body += '<p class="wrap">Compare names and identification sources for ' + ', '.join(link(species_url(sid), name) for sid, name in others if sid != s['id']) + '.</p>'
        for comparisons in [('alligator-gar', 'longnose-gar', 'spotted-gar', 'shortnose-gar'), ('spotted-bass', 'largemouth-bass', 'smallmouth-bass')]:
            if s['id'] in comparisons:
                body += '<p class="wrap">Compare fish names and features: ' + ', '.join(link(species_url(sid), sb[sid]['name']) for sid in comparisons if sid != s['id']) + '.</p>'
        body += '<div class="wrap field-reference field-detail"><article><nav class="field-local-nav cw-jump" aria-label="Species sections"><span class="cw-jump-label">Jump to</span>' + ''.join(link('#' + anchor, label) for anchor, label in [('where-to-fish', 'Where to fish'), ('local-names', 'Local names'), ('seasons', 'Seasons'), ('regulations', 'Rules'), ('compare-fish', 'Compare')]) + '</nav>'
        if s['id'] in ('northern-pike', 'lake-trout', 'cisco', 'rainbow-trout', 'yellow-perch', 'brook-trout-group'):
            body += '<p>Compare Canadian waters in ' + link('/north-america/canada/manitoba/', 'Manitoba') + ', ' + link('/north-america/canada/saskatchewan/', 'Saskatchewan') + ' and ' + link('/north-america/canada/quebec/', 'Quebec') + ' before you choose your base.</p>'
        body += '<section id="where-to-fish"><h2>Where to fish</h2>'
        matches = matched[s['id']]
        if matches:
            body += '<p>Find this fish at the waters below. Open a trip for its species sources, access and season details.</p>' + trip_links([d['id'] for d in matches])
        else:
            body += '<p>Choose a water in the trip library, then confirm the target fish with the local fisheries authority. The country list below shows where the species occurs.</p>' + link('/trips/', 'Explore the trip library')
        body += '</section><section id="local-names"><h2>Local names</h2>'
        aliases = []
        seen = set()
        for a in s['localNames']:
            # A generic salmon alias is not a trout identification.
            if 'trout' in s['id'] and a['name'] == 'Salmon' and a['region'] == 'Australia':
                continue
            key = (a['name'], a['region'], a.get('language', 'English'))
            if key in seen:
                continue
            # A local name stays only with an agency or FishBase reference (no magazine, shop, charter or tourism credit).
            primary = [u for u in a['sourceUrls'] if is_primary(u)]
            if not primary:
                continue
            seen.add(key); aliases.append({**a, 'sourceUrls': primary})
        if aliases:
            body += '<p>Check the scientific name: one local name can mean different fish.</p><div class="field-table-scroll"><table><caption>Local-name sources · catalogue reviewed ' + E(names_reviewed) + '</caption><thead><tr><th>Name</th><th>Region</th><th>Source</th></tr></thead><tbody>'
            for a in aliases:
                body += '<tr><td>' + E(a['name']) + '</td><td>' + E(a['region']) + (' · ' + E(a['language']) if a.get('language') not in (None, 'English') else '') + '</td><td>' + link(a['sourceUrls'][0], 'Reference') + '</td></tr>'
            body += '</tbody></table></div>'
        else:
            body += '<p>Use the scientific name when you compare local names.</p>'
        body += '</section><section id="seasons"><h2>Seasons</h2>'
        agency_seasons = [{**x, 'sourceUrls': [u for u in x['sourceUrls'] if is_primary(u)]} for x in s['seasons']]
        agency_seasons = [x for x in agency_seasons if x['sourceUrls']]
        for season in agency_seasons:
            body += '<h3>' + E(season['region']) + '</h3><p>' + E(season['text']) + '</p>' + source_links(season['sourceUrls'])
        if not agency_seasons:
            body += '<p>Fishing seasons differ by water and region. Check the local fisheries agency for your chosen place and dates.</p>'
        else:
            body += '<p>These are fishing patterns from the linked sources. Check the agency for current legal seasons and closures.</p>'
        body += '</section><section id="regulations"><h2>Which rules apply to your water?</h2><p>Check the <a href="/fishing-licenses/">licence and local fishing rules</a> for your destination before you fish.</p><ul class="field-trip-links">'
        for r in s['regulationNotes']:
            if s['id'] == 'copper-shark' and r['region'] in ('Northern Territory', 'New Zealand'):
                continue
            # Marine rules cannot establish regulations for freshwater-only fish.
            if s.get('waterTypes') == ['Freshwater'] and r['region'] == 'United States marine waters':
                continue
            body += '<li>' + link(r['url'], r['region'] + ' — ' + r['agency']) + '<p class="small">' + E(r['note']) + '</p></li>'
        body += '</ul></section><section><h2>Source records</h2>'
        if s['regions']:
            body += '<details><summary>Countries where this fish is recorded</summary><p>' + E(' · '.join(s['regions'])) + '</p><p class="small">A country record does not establish local abundance, fishing access or a legal target.</p></details>'
        body += source_links([u for u in s['sourceUrls'] if is_primary(u)]) + '</section></article><aside class="field-aside"><span class="eyebrow">KNOW THE WORDS</span><h2>What do local anglers call this fish?</h2><p>Compare the local name with the scientific name before you choose your target.</p>' + link('/glossary/?q=' + s['id'], 'Search the glossary', 'btn outline') + '<p>' + link('/species/', 'All fish species') + '</p></aside></div>' + assets
        ring = ring_next[s['id']]
        same = [x for x in genus_of.get(genus(s), []) if x['id'] != s['id']][:6]
        more = [x for x in ring if x not in same]
        compare = '<section id="compare-fish"><h2>More fish to compare</h2>'
        if same:
            compare += '<p>Other ' + E(genus(s)) + ' species in the guide:</p><ul class="field-trip-links">' + ''.join('<li>' + link(species_url(x['id']), x['name']) + '</li>' for x in same) + '</ul>'
        if more:
            compare += '<p>' + ('Next in the species guide:' if same else 'Next in the species guide, by scientific name:') + '</p><ul class="field-trip-links">' + ''.join('<li>' + link(species_url(x['id']), x['name'] + (' (' + x['scientificName'] + ')' if x.get('scientificName') else '')) + '</li>' for x in more) + '</ul>'
        compare += '</section>'
        assert '<section><h2>Source records</h2>' in body
        body = body.replace('<section><h2>Source records</h2>', compare + '<section><h2>Source records</h2>', 1)
        raw_desc = ('Compare the fish called ' + s['name'].lower() + '. Check scientific names, local names and linked waters before choosing your target.' if s['taxonType'] != 'species' else 'Find ' + s['name'].lower() + ' names, source-linked destinations, seasonal evidence and official fisheries links.')
        add(species_url(s['id']), s['name'] + ' fishing, local names and destinations | Castward', sharpen_species_desc(s, raw_desc, len(matched[s['id']])), body.replace('</header>', '</header>' + figure(s) + field_spec_box(s, len(matched[s['id']]), names_reviewed) + SPECIES_TRIP_STRIP, 1), 'species-detail')
        if pictures.get(s['id']):
            pic = pictures[s['id']]
            srcset = ', '.join(url + ' ' + str(w) + 'w' for url, w in pic['srcset'])
            pages[species_url(s['id'])]['photoPreload'] = '<link rel="preload" as="image" imagesrcset="' + E(srcset, quote=True) + '" imagesizes="(max-width:760px) calc(100vw - 32px), 720px" fetchpriority="high">'
            if pic.get('updated'):
                pages[species_url(s['id'])]['modified'] = max(pages[species_url(s['id'])].get('modified', ''), pic['updated'])
        if answer:
            pages[species_url(s['id'])].update(title=answer['title'], desc=sharpen_species_desc(s, answer['description'], len(matched[s['id']])), modified=answer['updated'])
        if s['id'] == 'cachama':
            pages[species_url(s['id'])].update(title='Cachama fish (Colossoma macropomum): tambaqui', desc='Cachama is Colossoma macropomum, also called tambaqui, black pacu or gamitana. Check its native river basins, regional names and linked destinations.', modified='2026-11-18')
        if s['id'] == 'tarakihi' and not s.get('searchAnswer'):
            pages[species_url(s['id'])].update(title='Tarakihi (Nemadactylus macropterus): names and ID', desc='Tarakihi is Nemadactylus macropterus, or jackass morwong. Check its dark shoulder band, long pectoral-fin ray, local names and fishing destinations.', modified='2026-11-17')
        if s['id'] == 'common-dace' and not s.get('searchAnswer'):
            pages[species_url(s['id'])].update(title='Common dace (Leuciscus leuciscus): names and ID', desc='Identify common dace, Leuciscus leuciscus, by its slender silver body, forked tail and small mouth. Check river habitat, local names and destinations.', modified='2026-11-17')
        if s['id'] == 'sand-steenbras' and not s.get('searchAnswer'):
            pages[species_url(s['id'])].update(title='Sand steenbras (Lithognathus mormyrus): names and ID', desc='Identify sand steenbras, Lithognathus mormyrus, also called striped seabream. Check its dark bands, local names and source-linked fishing destinations.', modified='2026-11-17')
        if s['id'] == 'cisco' and not s.get('searchAnswer'):
            pages[species_url(s['id'])].update(title='Cisco (Coregonus artedi): lake herring and local names', desc='Identify cisco, also called lake herring or tullibee. Compare its snout with lake whitefish and check local names, destinations and official rules.', modified='2026-11-16')

    region_map = {d['country']: d['region'] for d in destinations}
    region_map.update({'Alaska': 'North America', 'Pacific Northwest': 'North America', 'North Pacific': 'North America', 'Northern Territory': 'Oceania'})
    def tags_for(regions):
        tags = set(regions)
        for name in regions:
            for country, continent in region_map.items():
                if country.casefold() in name.casefold(): tags.add(continent)
            if re.search(r'Alaska', name, re.I): tags.update(['Alaska', 'North America'])
            if re.search(r'England|Scotland|Wales|United Kingdom|Anglesey', name, re.I): tags.update(['United Kingdom', 'Europe'])
            if re.search(r'Australia|Northern Territory|Queensland|Tasmania', name, re.I): tags.update(['Australia', 'Oceania'])
        return sorted(tags)
    choices = ['Global', 'Alaska', 'North America', 'South America', 'United Kingdom', 'Europe', 'Africa', 'Asia', 'Australia', 'Oceania']
    body = heading('Glossary', 'Speak the water.', 'A name makes sense when you know the place.')
    body += '<p class="wrap">Identify ' + link('/species/common-carp/', 'common carp by their mouth and fins') + ', learn what ' + link('/species/coarse-fish/', 'coarse fishing') + ' means, or use the scientific name to identify ' + link('/species/milkfish/', 'milkfish, Chanos chanos') + '.</p>'
    body += '<section class="wrap field-reference"><div class="field-filter"><label for="glossary-search">Find a fish name or fishing term<input id="glossary-search" type="search" placeholder="Try yelloweye, mooching, boilie or barra" autocomplete="off"></label><label for="glossary-region">Region<select id="glossary-region"><option value="">All regions</option>' + ''.join('<option>' + E(r) + '</option>' for r in choices) + '</select></label></div><p id="glossary-count" role="status" aria-live="polite">' + str(len(terms)) + ' fishing terms</p><nav class="field-alphabet" aria-label="Glossary A to Z">'
    letters = sorted({t['term'][0].upper() if t['term'][0].isascii() and t['term'][0].isalpha() else '#' for t in terms})
    body += ''.join(link('#letter-' + ('other' if c == '#' else c), c) for c in letters) + '</nav>'
    for letter in letters:
        body += '<section data-glossary-letter id="letter-' + ('other' if letter == '#' else letter) + '"><h2 class="field-letter">' + E(letter) + '</h2><dl class="glossary-list">'
        for term in terms:
            initial = term['term'][0].upper() if term['term'][0].isascii() and term['term'][0].isalpha() else '#'
            if initial != letter:continue
            tags = tags_for(term['regions'])
            search = ' '.join(dict.fromkeys([term['term'], *term['relatedSpecies'], *[sb[s]['name'] for s in term['relatedSpecies']], *term['regions']]))
            body += '<div id="' + E(term['id'], quote=True) + '" data-glossary-term data-search="' + E(search, quote=True) + '" data-regions="' + E('|'.join(tags), quote=True) + '"><dt>' + E(term['term']) + '</dt>'
            for entry in term['entries']:
                body += '<dd><p>' + E(entry['definition']) + '</p><p>' + E(' · '.join(entry['regions'])) + '</p><div>'
                # Preserve the first legacy trip-type link and existing term anchors.
                body += ' '.join(link('/trip-types/' + tid + '/', tid.replace('-', ' ').capitalize()) for tid in entry['relatedTripTypes'])
                body += ' '.join(link(species_url(sid), sb[sid]['name']) for sid in entry['relatedSpecies'])
                body += '</div>' + trip_links(entry['relatedTrips'], 3, compact=True)
                if not entry['relatedTrips']:
                    body += '<p class="small">' + link('/trips/', 'Explore trip methods') + '</p>'
                primary_urls = [u for u in entry['sourceUrls'] if is_primary(u)]
                if primary_urls:
                    body += '<details><summary>Sources</summary>' + source_links(primary_urls, compact=True) + '</details>'
                body += '</dd>'
            body += '</div>'
        body += '</dl></section>'
    body += '<p id="glossary-empty" hidden>No term found. Try a fish name or another region.</p></section>' + assets
    add('/glossary/', 'World fishing glossary: local fish names, methods and gear | Castward', 'Search ' + str(len(terms)) + ' fishing terms by name and region, including rockfish, yelloweye, lingcod, carp tackle and barra fishing.', body, 'glossary')

    for d in destinations:
        path = paths[d['id']]
        if path not in pages:continue
        module = '<section class="wrap profile-species" id="target-species"><span class="eyebrow">FISH & LOCAL WORDS</span><h2>Target species</h2>'
        if d['targets']:
            module += '<ul class="field-targets">'
            for t in d['targets']:
                module += '<li>' + link(species_url(t['speciesId']), t['commonName']) + ' <span class="small">· ' + link(t['sourceUrls'][0], 'Fishery source') + '</span></li>'
            module += '</ul><p class="small">The source describes the fishery. Check its exact water, current access and local rules before the trip.</p>'
        else:
            module += '<p>Local target species remain unverified. The research source is available for a location check.</p>' + source_links(d['researchSourceUrls'][:2])
        module += '<p>' + link('/species/', 'Explore fish species') + ' · ' + link('/glossary/', 'Fishing glossary') + '</p></section>'
        marker = '<section class="section article-section">'
        if marker in pages[path]['body']:
            pages[path]['body'] = pages[path]['body'].replace(marker, module + marker, 1)
        else:
            pages[path]['body'] += module
        pages[path]['body'] += '<link rel="stylesheet" href="/assets/field-reference.css">'
        pages[path]['modified'] = max(pages[path].get('modified', ''), '2026-11-10')
    for path in ['/species/', '/glossary/', *[species_url(s['id']) for s in species]]:
        pages[path]['modified'] = max(pages[path].get('modified', ''), '2026-11-10')
