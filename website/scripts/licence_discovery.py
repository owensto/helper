"""Direct routes to existing US licences, without changing article review dates."""
import json
import re
from html import escape, unescape

PRIORITY = ('california texas florida pennsylvania illinois georgia north-carolina '
            'michigan new-jersey washington arizona tennessee indiana missouri '
            'wisconsin colorado minnesota alabama oregon connecticut utah iowa '
            'mississippi arkansas nevada kansas new-mexico nebraska idaho '
            'west-virginia hawaii new-hampshire maine montana rhode-island '
            'delaware south-dakota north-dakota alaska vermont wyoming').split()
UNDISCOVERED = set(('alabama alaska arizona california colorado connecticut federal '
                   'florida georgia hawaii idaho illinois indiana iowa michigan '
                   'minnesota mississippi missouri montana new-jersey north-carolina '
                   'oregon pennsylvania rhode-island tennessee texas utah vermont '
                   'washington wisconsin').split())


# 'Alaska pollock' or 'Florida pompano' is a fish name, not a place where this fish lives.
NOT_A_FISH_NAME = r'(?! (?:border|Bridge|Inlet|River|river|Rivers|basin|Basin|drainage|Valley|pollock|pompano|gar|bass|largemouth|cichlid|blackfish|plaice|skate|whitefish|rig|strain|stone crab|snook|paddlefish|silverside|kite|State University|Museum)\b)'

# A state whose agency is cited only for a lookalike fish (Missouri smallmouth marks on the shoal bass page).
NOT_HOME_WATER = {'/species/shoal-bass/': {'us-missouri'}, '/species/striped-bass/': {'us-hawaii'}, '/species/tarpon/': {'us-colorado'}, '/species/smallmouth-bass/': {'us-florida', 'us-louisiana'}}


def first_paragraph(body, links):
    pattern = r'(<h1\b[^>]*>.*?</h1>.*?<p\b[^>]*>)(.*?)(</p>)'
    result, count = re.subn(pattern, lambda m: m[1] + m[2] + ' Check ' + links +
                            ' before you fish.' + m[3], body, count=1, flags=re.S)
    assert count == 1, 'Missing first paragraph after H1'
    return result


def install(pages, root, trips):
    from licenses import match, page_path
    records = json.loads((root / 'src/licenses.json').read_text())['jurisdictions']
    holds = set(json.loads((root / 'scripts/search_holds.json').read_text())['paths'])
    us = {r['id']: r for r in records if r['country'] == 'United States'}
    def anchor(r, short=False):
        return '<a href="' + page_path(r) + '">' + escape(r['name']) + ('' if short else ' fishing licence') + '</a>'
    order = {state: i for i, state in enumerate(PRIORITY)}
    targets = sorted((r for r in us.values() if r['id'][3:] in UNDISCOVERED),
                     key=lambda r: order.get(r['id'][3:], 100))
    block = ('<section class="wrap prose-block" id="us-fishing-licences">'
             '<h2>Fishing licences by US state</h2>'
             '<p>Check the licence for your destination before you choose your dates. '
             'Each guide links to the agency for prices, visitor options and local rules.</p>'
             '<ul class="licence-discovery-list">' + ''.join('<li>' + anchor(r) + '</li>' for r in targets) +
             '</ul><p><a href="/fishing-licenses/">All states, provinces and countries</a></p></section>')
    for path in ('/', '/tools/fishing-calendar/'):
        pages[path]['body'] += block
        pages[path]['atlasAssets'] = pages[path].get('atlasAssets', '') + '<style>.licence-discovery-list{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,15rem),1fr));gap:.65rem 1.5rem;padding-left:1.25rem}.licence-discovery-list a{display:inline-block;padding:.25rem 0}</style>'
    by_country = {'United States': [r for r in us.values() if r['id'] != 'us-federal']}
    permits = json.loads((root / 'src/trip-permits.json').read_text()).get('trips', {})
    for trip in trips:
        path = trip['canonicalPath']
        if trip['country'] != 'United States' or path in holds or pages[path].get('redirectTo'):
            continue
        record = us.get(permits.get(trip['id'], {}).get('jurisdiction')) or match(trip, by_country)
        if record:
            pages[path]['body'] = first_paragraph(pages[path]['body'], anchor(record))
    for path, page in pages.items():
        if page['kind'] != 'species-detail' or path in holds or page.get('redirectTo'):
            continue
        # Match complete state names in visible copy, never URL or citation attributes.
        # Links to other species pages hold fish names ('Mississippi paddlefish'), not places for this fish.
        visible = re.sub(r'<a\b[^>]*href="/species/[^>]*>.*?</a>', ' ', page['body'], flags=re.S)
        text = unescape(re.sub('<[^>]+>', ' ', visible))
        # A vagrant report ('reported as far north as New York') or an institution name
        # ('University of Michigan Museum of Zoology') is not a fishery.
        text = re.sub(r'(?:as far (?:north|south|east|west) as|strays? (?:north|south) to|University of|Museum of)\s+(?:[A-Z][a-z]+ ?){1,2}', ' ', text)
        # 'Georgia' between dots in a FishBase country list is the country, not the US state.
        text = re.sub(r'·\s*Georgia\s*·', '·', text)
        matches = [r for r in us.values() if r['id'] != 'us-federal' and r['id'] not in NOT_HOME_WATER.get(path, ()) and
                   re.search(r'\b' + re.escape(r['name']) + r'\b' + NOT_A_FISH_NAME, text)]
        if matches:
            page['body'] = first_paragraph(page['body'], 'fishing licences for ' + ', '.join(anchor(r, short=True) for r in matches))
