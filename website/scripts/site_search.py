"""One fast global discovery index, derived from final indexable routes and the canonical atlas catalog."""
import json, re
from html import unescape
from conditions import asset
from fishing_lingo import slug


TOOL_KEYWORDS = {
    '/tools/': 'calculators charts benchmark dataset csv json embed widget',
    '/tools/tides/': 'noaa tide lookup high low water coastal',
    '/tools/weather/': 'wind gusts barometric pressure forecast rain sunrise',
    '/tools/fishing-calendar/': 'moon phase solunar spring tide neap tide 2026 2027',
    '/tools/barometric-pressure-fishing-chart/': 'inhg hpa mb kpa converter small craft advisory',
    '/tools/fishing-knots/': 'palomar improved clinch uni double uni blood surgeon loop braid leader',
    '/tools/fishing-rigs-chart/': 'texas carolina drop shot slip bobber fish finder hi lo popping cork',
    '/tools/fishing-hook-size-chart/': 'circle hook offset gap size 16 10/0 ewg barbless',
    '/tools/fishing-line-spool-calculator/': 'reel capacity yardage mono backing topshot igfa',
    '/tools/fishing-line-diameter-chart/': 'braid to mono mm inch nist fluoro igfa line class',
    '/tools/fishing-drag-calculator/': 'reel drag 20 25 33 percent half spool lbs oz kg',
    '/tools/fishing-rod-power-action-chart/': 'ultralight medium heavy fast moderate slow blank lure weight',
    '/tools/fishing-sinker-weight-chart/': 'split shot oz grams grains lead tackle ban',
    '/tools/fly-line-weight-chart/': 'affta 1wt 12wt grain tippet 0x 8x',
    '/tools/fish-weight-calculator/': 'length girth formula dnr pounds catch release',
    '/tools/how-to-measure-a-fish/': 'total length fork length ljfl cfl slot limit pinched tail',
    '/tools/fish-fillet-yield-calculator/': 'fao edible weight cooler storage fda temperature',
    '/tools/fish-mercury-safe-eating-chart/': 'fda epa servings seafood safe eating pregnancy kids',
    '/tools/fish-water-temperature-chart/': 'spawn feeding trout bass walleye crappie hoot owl',
    '/tools/fish-barotrauma-descending-guide/': 'depth boyles law recompression reef snapper grouper',
    '/tools/ice-thickness-safety-chart/': 'minnesota dnr clear ice white ice snowmobiling truck walking',
    '/tools/fishing-boat-safety-checklist/': 'uscg pfd life jacket fire extinguisher flares ecos',
}


def install(pages, root, add):
    catalog = json.loads(next((root/'dist/assets').glob('atlas-gl-data-*.json')).read_text())['trips']
    trips = {t['path']: t for t in catalog}
    world_trips = {
        t.get('canonicalPath', '/trips/' + t['id'] + '/'): t
        for t in json.loads((root/'src/world.json').read_text()).get('trips', [])
    }
    species = {'/species/' + s['id'] + '/': s for s in json.loads((root/'src/species-catalog.json').read_text())['species']}
    licenses = {'/fishing-licenses/' + r['id'] + '/': r for r in json.loads((root/'src/licenses.json').read_text()).get('jurisdictions', [])}
    records = []
    seen_urls = set()

    def _clean_title(page, fish=None):
        if fish:
            return fish['name'] + (' (fish group)' if fish['taxonType'] != 'species' else '')
        return page['title'].split(' | ')[0].split(' — ')[0]

    for url, page in pages.items():
        if page.get('redirectTo') or page.get('noindex') or url in seen_urls:
            continue
        kind = None
        if url in trips or url in world_trips:
            kind = 'Trips'
        elif url == '/tools/' or url.startswith('/tools/'):
            kind = 'Tools'
        elif url == '/fishing-licenses/' or url.startswith('/fishing-licenses/'):
            kind = 'Licences'
        elif url.startswith('/species/') and url != '/species/':
            kind = 'Species'
        elif url.startswith('/environments/') and url != '/environments/':
            kind = 'Waters'
        elif url.startswith('/trip-types/') and url != '/trip-types/':
            kind = 'Waters'
        elif url == '/tides/' or (url.startswith('/tides/') and url.count('/') == 3):
            kind = 'Waters'
        elif url.startswith('/guides/') and url != '/guides/':
            kind = 'Guides'
        if not kind:
            continue

        seen_urls.add(url)
        t = trips.get(url) or {}
        wt = world_trips.get(url) or {}
        fish = species.get(url) or {}
        lic = licenses.get(url) or {}
        related = next((r for r in catalog if fish.get('name') in r['species']), {}) if fish else {}
        image = re.search(r'<img[^>]*src="([^"]+)"', page['body'])

        place = (
            t.get('locationLabel')
            or wt.get('locationLabel')
            or (f"{lic.get('country', '')} · Official licence" if lic else '')
            or fish.get('scientificName')
            or ('Free field tool' if kind == 'Tools' else '')
            or ('NOAA 45-day tides' if url.startswith('/tides/') else '')
        )
        region = t.get('region') or wt.get('region') or lic.get('country') or ''
        water = t.get('waters') or wt.get('waters') or []
        months = t.get('months') or wt.get('months') or []
        coords = t.get('coordinates') or wt.get('coordinates')

        kw_parts = []
        if t:
            kw_parts += t.get('species', []) + t.get('environments', []) + t.get('styles', []) + t.get('classicNames', [])
        if wt:
            kw_parts += wt.get('species', []) + wt.get('environments', []) + wt.get('styles', [])
        if fish:
            kw_parts += [a['name'] for a in fish.get('localNames', [])]
        if lic:
            kw_parts += [
                lic.get('name', ''),
                lic.get('country', ''),
                lic.get('region', ''),
                'fishing license licence permit fees resident non-resident',
                (lic.get('authority') or {}).get('name', ''),
            ]
        elif url in ('/fishing-licenses/', '/fishing-licenses/non-resident-prices/', '/fishing-licenses/free-fishing-days/'):
            kw_parts += ['fishing license licence prices cost 50 states free fishing days non-resident out of state']
        if url in TOOL_KEYWORDS:
            kw_parts.append(TOOL_KEYWORDS[url])
        if url.startswith('/tides/'):
            kw_parts.append('tide chart noaa coastal high low tides')

        rec = {
            'title': _clean_title(page, fish or None),
            'url': url,
            'type': kind,
            'place': place,
            'region': region,
            'water': water,
            'months': months,
            'image': t.get('image') or related.get('image') or (unescape(image[1]) if image else '/media/forecast/estuary-640.webp'),
            'keywords': ' '.join(dict.fromkeys(x for x in kw_parts if x)),
        }
        if coords:
            rec['coordinates'] = coords
        records.append(rec)

    for record in records:
        thumb = re.sub(r'-(?:1200|1280|1536|1600)\.(webp|avif)$', r'-640.\1', record['image'])
        if (root/'public'/thumb.lstrip('/')).exists():
            record['image'] = thumb

    lingo = json.loads((root/'src/local-lingo.json').read_text())
    for region in lingo['regions']:
        for term in region['terms']:
            records.append({
                'title': term['term'],
                'url': '/fishing-lingo/#' + slug(region['id']) + '-' + slug(term['term']),
                'type': 'Lingo',
                'place': region['name'],
                'region': region['name'],
                'water': [],
                'months': [],
                'image': '/media/forecast/estuary-640.webp',
                'keywords': term['meaning'],
            })

    (root/'dist/assets/search-index.json').write_text(json.dumps(records, ensure_ascii=False, separators=(',', ':')))
    body = '''<section class="wrap search-page"><span class="eyebrow">A LITTLE CURIOSITY. A WHOLE LOT OF WATER.</span><h1>Find your next<br>day outside.</h1><p>Tools, state licences, species, waters, trips, and field guides — all in one fast search.</p><form class="discovery-form" action="/search/" role="search"><label class="sr-only" for="page-search">Search Castward</label><input id="page-search" name="q" type="search" placeholder="Try California license, Palomar knot, drag calculator, or tarpon…" autocomplete="off"><button class="btn">Search ↗</button></form><div class="search-filters"><label>Type<select data-filter="type"><option value="">Everything</option></select></label><label>Water<select data-filter="water"><option value="">All waters</option></select></label><label>Region<select data-filter="region"><option value="">Anywhere</option></select></label><label>Month<select data-filter="month"><option value="">Any month</option></select></label><button type="button" data-search-near>◎ Near me</button><button type="button" data-search-clear>Reset</button></div><p class="search-count" role="status"></p><div class="search-grid"></div><button class="btn outline" type="button" data-search-more hidden>More to explore ↓</button><noscript><p>Use the <a href="/trips/">trip library</a> or <a href="/tools/">tools hub</a> to browse without JavaScript.</p></noscript></section>'''
    add('/search/', 'Search | Castward', 'Search Castward fishing tools, state licences, species profiles, NOAA tides, trips, and field guides.', body, 'search', True)
    entry = '<link rel="stylesheet" href="'+asset(root, 'search.css')+'"><script src="'+asset(root, 'search.js')+'" defer></script>'
    for page in pages.values():
        page['atlasAssets'] = page.get('atlasAssets', '') + entry
