"""Crawl paths to "Discovered - currently not indexed" URLs, built only from data the site already verified.

1. Coastal state licence pages list that state's NOAA tide station pages.
2. Species pages with search impressions link to unindexed species that share a verified trip water.
3. Species pages with search impressions link to unindexed trip types that run on their listed waters.
4. State and province licence pages link to their trip hub.

Inputs (src/crawl-paths.json) come from Search Console; see the "recorded" date there.
"""
from html import escape
import json

from index_policy import VERIFIED
from index_recovery_links import _append_section, _clean_title, _existing_hrefs, _is_kept

DATE = '2026-12-14'
MAX_PER_SOURCE = 6
SOURCES_PER_TARGET = 3


def _section(page, heading, intro, items, marker):
    before = page.get('modified')
    _append_section(page, '<section class="wrap prose-block" data-crawl-paths="' + marker + '"><h2>' + escape(heading) + '</h2>'
                    + ('<p>' + escape(intro) + '</p>' if intro else '')
                    + '<ul class="recovery-hub-grid">' + ''.join(items) + '</ul></section>')
    if marker in ('tides', 'hub'):
        # Licence pages show the date their rules were checked. A link list is not a new check.
        if before is None:
            page.pop('modified', None)
        else:
            page['modified'] = before
    else:
        page['modified'] = max(page.get('modified', ''), DATE)


def _link(path, label):
    return '<a href="' + escape(path, quote=True) + '">' + escape(label) + '</a>'


def install(pages, root, trips, holds=(), origin=''):
    data = json.loads((root / 'src/crawl-paths.json').read_text())
    holds = set(holds)
    kept = lambda p: p in pages and _is_kept(p, pages[p], holds, origin)
    counts = {'stations': 0, 'species': 0, 'trip_types': 0, 'hubs': 0}

    # 1. Tide stations from the state licence page.
    for hub in sorted(p for p in pages if p.startswith('/tides/') and p.count('/') == 3 and kept(p)):
        slug = hub.split('/')[2]
        licence = '/fishing-licenses/us-' + slug + '/'
        if not kept(licence):
            continue
        state = pages[hub]['title'].split(' tide charts')[0]
        have = _existing_hrefs(pages[licence]['body'])
        stations = sorted((p for p in pages if p.startswith(hub) and p != hub and kept(p) and p not in have),
                          key=lambda p: pages[p]['placeName'])
        if stations:
            _section(pages[licence], 'Tide charts for ' + state + ' tidal water',
                     'Each chart uses NOAA tide predictions for one station. Open the station nearest your launch.',
                     ['<li>' + _link(p, pages[p]['placeName'] + ' tides') + '</li>' for p in stations], 'tides')
            counts['stations'] += len(stations)

    # 2 and 3. Species pages that already get impressions point to unindexed pages.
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
    for target in data['discovered']:
        if not (target.startswith('/species/') and kept(target) and target in water):
            continue
        shared = {p: sorted(set(water.get(p, {})) & set(water[target])) for p in sources if p != target}
        for source in assign(target, [p for p, places in shared.items() if places]):
            load[source].append(target)
            species_links.setdefault(source, []).append((target, shared[source][0]))
    type_links = {}
    for target in data['discovered']:
        if not (target.startswith('/trip-types/') and kept(target)):
            continue
        for source in assign(target, [p for p in sources if p in types.get(target, set())]):
            load[source].append(target)
            type_links.setdefault(source, []).append(target)

    for source in sources:
        name = _clean_title(pages[source]).split(':')[0]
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
    for hub in sorted(p for p in data['discovered'] if p.startswith('/north-america/') and p.count('/') == 4 and kept(p)):
        country, region = hub.split('/')[2:4]
        prefix = {'united-states': 'us-', 'canada': 'ca-'}.get(country)
        licence = '/fishing-licenses/' + (prefix or '') + region + '/'
        if prefix and kept(licence) and hub not in _existing_hrefs(pages[licence]['body']):
            _section(pages[licence], 'Plan the trip', '', ['<li>' + _link(hub, _clean_title(pages[hub]).split(':')[0]) + '</li>'], 'hub')
            counts['hubs'] += 1
    return counts
