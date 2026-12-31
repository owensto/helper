"""Answer blocks, sourced tables, FAQs and small tools on hub, destination and tool pages (src/page-extras.json).

Each record: {title?, description?, intro?, answer:{q,a}, paragraphs:[..], tables:[{title,headers,rows,sourceLabel,sourceUrl}],
faq:[{q,a}], sources:[{label,url}], tool?: name}. Text may hold markdown links [text](/path/ or https://...).
Also: one Article and one BreadcrumbList per page (dedupe_schema), used by build.py on the final HTML.
"""
import json, re
from html import escape as E

CHECKED = '6 Dec 2026'
MODIFIED = '2026-12-06'

# path -> (marker the answer block goes before, marker the detail block goes before; None = end of body)
PLACES = {
    '/local-classics/': ('<section class="section wrap" id="type-library">', None),
    '/trips/': ('<section class="wrap classics-row">', '<section class="wrap prose-block recovery-notes" data-recovery-crawl-links>'),
    '/atlas/': ('<section class="wrap section">', None),
    '/videos/': ('<section class="wrap section shorts-facts" aria-label="The facts behind each Short">', '<section class="wrap section watch-section" data-seo-skip aria-label="Watch">'),
    '/species/': ('<section class="wrap field-reference">', '<section class="wrap prose-block recovery-notes" data-recovery-crawl-links>'),
    '/glossary/': ('<section class="wrap field-reference">', '<section data-glossary-letter id="letter-other">'),
    '/guides/': ('<section class="section">', None),
    '/countries/': ('<section class="section library-section">', None),
    '/fishing-lingo/': ('<section class="lingo-filters"', None),
    '/play/': ('<section class="cc-how">', '<section class="cc-real">'),
    '/north-america/united-states/regions/southeast/': ('<section class="section library-section">', None),
    '/north-america/united-states/regions/northeast/': ('<section class="section library-section">', None),
    '/north-america/united-states/regions/great-lakes-upper-midwest/': ('<section class="section library-section">', None),
    '/north-america/united-states/regions/south-central-gulf/': ('<section class="section library-section">', None),
    '/north-america/united-states/regions/rockies/': ('<section class="section library-section">', None),
    '/north-america/united-states/regions/mid-atlantic/': ('<section class="section library-section">', None),
    '/north-america/united-states/regions/pacific-desert-southwest/': ('<section class="section library-section">', None),
    '/north-america/united-states/regions/alaska/': ('<section class="section library-section">', None),
    '/north-america/united-states/regions/great-plains/': ('<section class="section library-section">', None),
    '/north-america/canada/regions/central-canada/': ('<section class="section library-section">', None),
    '/north-america/canada/regions/atlantic-canada/': ('<section class="section library-section">', None),
    '/north-america/canada/regions/prairie-canada/': ('<section class="section library-section">', None),
    '/continents/': ('<section class="section library-section">', '<section class="wrap prose-block" data-recovery-hub-children>'),
    '/environments/bayous-coastal-marsh/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/ice-fishing/': ('<section class="wrap gr-glance" aria-label="At a glance">', '<section class="guide-sources" id="sources">'),
    '/north-america/united-states/massachusetts/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/canada/manitoba/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/georgia/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/alabama/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/arkansas/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/illinois/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/kentucky/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/continents/south-america/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/continents/europe/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/continents/oceania/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/continents/europe/regions/nordic-baltic/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/continents/europe/regions/balkans-eastern-europe/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/': ('<section class="section library-section">', '</section>'),
    '/north-america/canada/regions/pacific-canada/': ('<section class="section library-section">', '</section>'),
    '/north-america/canada/': ('<section class="section library-section">', '<section class="wrap prose-block" data-recovery-hub-children>'),
    '/north-america/canada/british-columbia/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/canada/ontario/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/alaska/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/michigan/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/virginia/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/': ('<section class="section library-section">', '<section class="wrap prose-block" data-recovery-hub-children>'),
    '/north-america/united-states/regions/pacific-northwest/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/regions/appalachia/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/texas/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/minnesota/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/florida/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/california/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/washington/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/montana/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/new-york/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/colorado/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/wisconsin/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/oregon/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/maine/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/ohio/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/south-dakota/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/utah/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/vermont/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/idaho/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/wyoming/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/tennessee/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/missouri/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/arizona/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/maryland/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/oklahoma/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/indiana/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/iowa/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/new-mexico/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/west-virginia/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/north-dakota/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/destinations/bozeman/': ('<div class="wrap"><div class="facts">', '<section class="wrap profile-species" id="target-species">'),
    '/destinations/yakutat/': ('<div class="wrap"><div class="facts">', '<section class="wrap profile-species" id="target-species">'),
    '/destinations/florida-keys/': ('<div class="wrap"><div class="facts">', '<section class="wrap profile-species" id="target-species">'),
    '/environments/piers-jetties-bridges/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/surf-beaches/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/kayak-fishing/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/saltwater-flats/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/offshore/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/estuaries-mangroves/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/lakes-reservoirs/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/rivers-streams/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/great-lakes/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/tailwaters/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/ponds-small-lakes/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/big-rivers/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/reef-bottom/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/alpine-lakes/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/spring-fed/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/rocky-shores-kelp/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/backcountry-small-streams/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/canals-urban-water/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/glacier-influenced/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/environments/tropical-floodplains/': ('<section class="section article-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/trip-types/remote-lodge/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/trip-types/fly-fishing/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/trip-types/offshore-bluewater/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/trip-types/river-float/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/trip-types/big-game/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/trip-types/lake-reservoir/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/trip-types/bank-wading/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/trip-types/kayak/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/trip-types/surf-pier/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/trip-types/river-fishing/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/trip-types/night-fishing/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/trip-types/inshore-flats/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/trip-types/mag-bay-bait-balls/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/mongolia-taimen-on-mouse/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/chesapeake-rockfish/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/lake-erie-walleye-charter/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/keys-grand-slam/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/louisiana-bull-reds/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/montauk-fall-run/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/texas-slam/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/miami-canal-peacock-bass/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/lake-of-the-woods-sleeper-house/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/pyramid-lake-ladder-fishing/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/lowcountry-inshore-grand-slam/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/kona-blue-marlin-grander/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/grenada-slabs/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/el-salto-lobina/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/ascension-bay-grand-slam/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/top-end-barra-run-off/': ('<section id="meaning">', '<section id="faq">'),
    '/trip-types/bottom-combo/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/trip-types/multi-species-slams/': ('<section class="wrap style-notes">', '<section class="wrap section">'),
    '/north-america/united-states/nevada/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/canada/quebec/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/canada/saskatchewan/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/canada/newfoundland-and-labrador/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/countries/norway/': ('<section class="section library-section">', '</section>'),
    '/countries/iceland/': ('<section class="section library-section">', '</section>'),
    '/countries/slovenia/': ('<section class="section library-section">', '</section>'),
    '/countries/sweden/': ('<section class="section library-section">', '</section>'),
    '/countries/australia/': ('<section class="section library-section">', '</section>'),
    '/continents/oceania/regions/australia/': ('<section class="section library-section">', '</section>'),
    '/countries/bahamas/': ('<section class="section library-section">', '</section>'),
    '/north-america/united-states/south-carolina/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/north-america/united-states/north-carolina/': ('<section class="section library-section">', '<section class="wrap prose-block" data-related-collections>'),
    '/continents/europe/regions/alpine-adriatic/': ('<section class="section library-section">', '</section>'),
    '/continents/south-america/regions/patagonia-southern-cone/': ('<section class="section library-section">', '</section>'),
    '/trip-types/': ('<section class="wrap section">', '</section>'),
    '/environments/': ('<section class="section library-section">', '<section class="wrap prose-block recovery-notes" data-recovery-crawl-links>'),
    '/near-me/': ('<div class="wrap nm-foot">', '</section>'),
    '/tides/': ('<div class="wrap tide-body">', '<section class="wrap prose-block recovery-notes" data-recovery-crawl-links>'),
    '/seasons/': ('<section class="section library-section">', '</section>'),
    '/tools/weather/': ('<section class="tool-guide">', '</section>'),
    '/tools/tides/': ('<section class="tool-guide">', '<h2>Tide questions</h2>'),
}

STYLE = ('<style>.mx-answer{border-left:4px solid var(--accent,#26776d);padding:14px 18px;margin:18px 0 26px;background:rgba(38,119,109,.07);border-radius:0 8px 8px 0;max-width:900px}'
         '.mx-answer h2{font-size:clamp(20px,2.4vw,26px);margin:0 0 8px}.mx-answer p{margin:0;font-size:17px;line-height:1.55}'
         '.mx-block{max-width:980px}.mx-block h2{margin-top:36px}.mx-block h3{margin-top:26px}.mx-block details{border-bottom:1px solid var(--line,#d5d3c6);padding:12px 0}'
         '.mx-block summary{font-weight:600;cursor:pointer}.mx-src{font-size:13px;opacity:.85;margin-top:6px}'
         '.mx-tool{border:1px solid var(--line,#d5d3c6);border-radius:10px;padding:18px;margin:22px 0;max-width:760px}.mx-tool label{display:block;font-weight:600;margin:12px 0 6px}'
         '.mx-tool select,.mx-tool input{min-height:44px;font:inherit;padding:8px 10px;border:1px solid var(--line,#b3c2a8);border-radius:6px;max-width:100%;background:var(--paper,#fff);color:inherit}'
         '.mx-tool output{display:block;margin-top:14px;padding:12px 14px;border-radius:8px;background:rgba(38,119,109,.09);line-height:1.5}'
         '@media print{.mx-tool,.conditions-search,.conditions-places,.conditions-controls,[data-conditions-output]{display:none!important}}</style>')


def inline(text):
    """Escape text, then turn [label](url) into links. Internal links stay in the tab; agency links open a new one."""
    out = E(text, quote=False)
    def link(m):
        label, url = m.group(1), m.group(2)
        if url.startswith('/'):
            return '<a href="' + E(url, quote=True) + '">' + label + '</a>'
        return '<a class="link" href="' + E(url, quote=True) + '" target="_blank" rel="noopener noreferrer">' + label + '</a>'
    return re.sub(r'\[([^\]]+)\]\((/[^)\s]*|https://[^)\s]+)\)', link, out)


def plain(text):
    return re.sub(r'\[([^\]]+)\]\((?:/[^)\s]*|https://[^)\s]+)\)', r'\1', text)


def table_html(t, checked=CHECKED):
    head = ''.join('<th scope="col">' + inline(h) + '</th>' for h in t['headers'])
    rows = ''.join('<tr><th scope="row">' + inline(r[0]) + '</th>' + ''.join('<td>' + inline(c) + '</td>' for c in r[1:]) + '</tr>' for r in t['rows'])
    src = ''
    if t.get('sourceUrl'):
        src = '<p class="mx-src">Source: <a class="link" href="' + E(t['sourceUrl'], quote=True) + '" target="_blank" rel="noopener noreferrer">' + E(t.get('sourceLabel') or t['sourceUrl']) + '</a>. Checked ' + checked + '.</p>'
    return '<h3>' + inline(t['title']) + '</h3><div class="field-table-scroll"><table><caption class="sr-only">' + E(plain(t['title'])) + '</caption><thead><tr>' + head + '</tr></thead><tbody>' + rows + '</tbody></table></div>' + src


def faq_html(faq):
    return ''.join('<details><summary>' + E(f['q']) + '</summary><p>' + inline(f['a']) + '</p></details>' for f in faq)


def faq_nodes(faq):
    return [{'@type': 'Question', 'name': f['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': plain(f['a'])}} for f in faq]


def ld(node):
    return '<script type="application/ld+json">' + json.dumps(node, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def add_faq_schema(body, faq):
    """Add questions to the FAQPage block of the page, or make the block."""
    nodes = faq_nodes(faq)
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', body, re.S):
        try:
            data = json.loads(m.group(1).replace('<\\/', '</'))
        except ValueError:
            continue
        graph = data.get('@graph', [data]) if isinstance(data, dict) else []
        for node in graph:
            if node.get('@type') == 'FAQPage':
                have = {q['name'] for q in node['mainEntity']}
                node['mainEntity'] = [n for n in nodes if n['name'] not in have][:1] + node['mainEntity'] + [n for n in nodes if n['name'] not in have][1:]
                return body[:m.start()] + ld(data) + body[m.end():]
    return body + ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': nodes})


def licence_price(p):
    return '' if p is None else 'Free ($0 USD)' if p == 0 else ('$%d USD' % p if float(p).is_integer() else '$%.2f USD' % p)


def license_finder(data, root):
    """Keep the finder data equal to src/licenses.json and build a static table of the same prices (text that a crawler reads without a click)."""
    records = json.loads((root / 'src' / 'licenses.json').read_text())['jurisdictions']
    records = {r['id']: r for r in (records.values() if isinstance(records, dict) else records)}
    rows = ''
    for s in data['states']:
        r = records[s['id']]
        s.update(summary=r.get('summary', s.get('summary')), whoNeedsOne=r.get('whoNeedsOne', s.get('whoNeedsOne')), checked=r.get('checked', s.get('checked')))
        s['options'] = [{'name': o['name'], 'who': o.get('who'), 'duration': o.get('duration', ''), 'priceText': licence_price(o.get('price'))} for o in r['options']]
        s['freeDays'] = s.get('freeDays', '').replace('.;', ';')
        def cell(who):
            items = [o['name'] + (': ' + o['priceText'].replace(' USD', '').replace('Free ($0)', 'Free') if o['priceText'] else '') for o in s['options'] if o['who'] in (who, 'any')][:6]
            return '<br>'.join(E(i) for i in items) or 'Not listed here'
        note = '<br><small>Add-on: ' + E(s['mandatoryNote']) + '</small>' if s.get('mandatoryNote') else ''
        rows += ('<tr><th scope="row"><a href="' + E(s['path'], quote=True) + '">' + E(s['name']) + ' fishing licence</a></th><td>' + cell('non-resident') + note + '</td><td>' + cell('resident') + '</td><td>'
                 + '<a href="' + E(s['authorityUrl'] or s['buyUrl'], quote=True) + '" rel="noopener">' + E(s['authorityName'] or 'State agency') + '</a><br><small>Checked ' + E(s['checked']) + '</small></td></tr>')
    title = 'Fishing licence prices in all 50 US states'
    table = ('<h3 id="us-state-prices">' + title + '</h3><p>Prices in US dollars from each state agency. The visitor column is the non-resident price. Open the state page for age rules, stamps and free fishing days.</p>'
             '<div class="field-table-scroll"><table><caption class="sr-only">' + title + '</caption><thead><tr><th>State</th><th>Visitor (non-resident) licences</th><th>Resident licences</th><th>Official source</th></tr></thead><tbody>' + rows + '</tbody></table></div>')
    return data, table


def tool_html(name, root):
    if not name:
        return ''
    data = (root / 'src' / ('tool-' + name + '.json')).read_text()
    extra = ''
    if name == 'license-finder':
        parsed, extra = license_finder(json.loads(data), root)
        data = json.dumps(parsed, ensure_ascii=False)
    return '<div class="mx-tool" data-mx-tool="' + E(name, quote=True) + '"><script type="application/json">' + data.replace('</', '<\\/') + '</script><noscript><p>This tool needs JavaScript. The table on this page has the same rules.</p></noscript></div>' + extra


# Small tools on pages that other modules build: path -> (tool name, pattern; the tool goes after the match).
TOOL_PAGES = {
    '/species/northern-pike/': ('pike-key', r'<h2[^>]*>[^<]*(?:muskie|muskellunge)[^<]*</h2>.*?</table>(?:</div>)?'),
}


def install(pages, root, asset_tag):
    path_file = root / 'src/page-extras.json'
    records = json.loads(path_file.read_text()) if path_file.exists() else {}
    done = []
    for path, x in records.items():
        page = pages[path]
        assert not page.get('redirectTo') and (not page.get('noindex') or page.get('indexAssessment', {}).get('reasons') == ['Production canonical origin is not configured']), path
        body = page['body']
        first, second = PLACES[path]
        for pattern, repl in x.get('regex', []):
            body, count = re.subn(pattern, repl, body, flags=re.S)
            assert count, (path, pattern[:60])
        answer = x['answer']
        faq = [{'q': answer['q'], 'a': answer['a']}] + [f for f in x.get('faq', []) if f['q'] != answer['q']]
        top = STYLE + '<div class="wrap"><div class="mx-answer"><h2>' + E(answer['q']) + '</h2><p>' + inline(answer['a']) + '</p></div></div>'
        if path.startswith('/tools/'):
            top = top.replace('<div class="wrap">', '<div>', 1)
        detail = '<link rel="stylesheet" href="/assets/field-reference.css">' if 'field-reference.css' not in body else ''
        detail += ''.join('<p>' + inline(p) + '</p>' for p in x.get('paragraphs', []))
        detail += ''.join(table_html(t, x.get('checked', CHECKED)) for t in x.get('tables', []))
        detail += tool_html(x.get('tool'), root)
        new_faq = faq[1:]
        if path == '/tools/tides/':
            # The page has a visible FAQ list: new questions join it.
            marker = '<h2>Tide questions</h2>'
            assert marker in body, path
            body = body.replace(marker, detail + marker + faq_html(new_faq), 1)
            detail_block = ''
        else:
            detail += '<h2>' + E(x.get('faqTitle', 'Questions and answers')) + '</h2>' + faq_html(new_faq)
            detail_block = detail
        if x.get('sources'):
            sources = '<details><summary>Sources (' + str(len(x['sources'])) + ')</summary><ul>' + ''.join('<li><a class="link" href="' + E(s['url'], quote=True) + '" target="_blank" rel="noopener noreferrer">' + E(s['label']) + '</a></li>' for s in x['sources']) + '</ul><p class="mx-src">Checked ' + x.get('checked', CHECKED) + '. The agency page is the authority when it and Castward differ.</p></details>'
            if detail_block:
                detail_block += sources
            else:
                tail = body.rfind('</section>')
                body = body[:tail] + sources + body[tail:]
        if detail_block:
            wrapped = '<div class="mx-block">' + detail_block + '</div>' if path.startswith('/tools/') else '<section class="wrap section mx-block">' + detail_block + '</section>'
            if second is None:
                body = body + wrapped
            else:
                if second == '</section>':
                    cut = body.rfind('</section>')
                else:
                    cut = body.find(second)
                assert cut >= 0, (path, second)
                body = body[:cut] + wrapped + body[cut:]
        cut = body.find(first)
        assert cut >= 0, (path, first)
        body = body[:cut] + top + body[cut:]
        for old, new in x.get('replace', []):
            assert old in body, (path, old[:60])
            body = body.replace(old, new)
        body = add_faq_schema(body, faq)
        if x.get('tool') or x.get('script'):
            body += asset_tag('max-tools.js')
        page['body'] = body
        if x.get('title'):
            page['title'] = x.get('navigationTitle', x['title'])
            if x.get('navigationTitle'):
                page['documentTitle'] = x['title']
        if x.get('description'):
            page['desc'] = x['description']
        page['modified'] = x.get('modified', MODIFIED)
        if x.get('sources'):
            page['citations'] = [s['url'] for s in x['sources']]
        done.append(path)
    tools = dict(TOOL_PAGES)
    # Tool files that name their page: src/tool-<name>.json with "page" and an optional "afterHeading" pattern.
    # The tool goes after the first table that follows the heading (or after the first paragraph when there is no table).
    for tool_file in sorted((root / 'src').glob('tool-*.json')):
        data = json.loads(tool_file.read_text())
        if not data.get('page'):
            continue
        heading = data.get('afterHeading', 'How do you tell')
        tools[data['page'] + '#' + tool_file.stem[5:]] = (tool_file.stem[5:], r'<h2[^>]*>[^<]*(?:' + heading + r')[^<]*</h2>(?:(?:(?!<h2).)*?</table>(?:</div>)?|.*?</p>)')
    for key, (name, pattern) in tools.items():
        path = key.split('#')[0]
        page = pages[path]
        assert not page.get('redirectTo') and (not page.get('noindex') or page.get('indexAssessment', {}).get('reasons') == ['Production canonical origin is not configured']), path
        m = re.search(pattern, page['body'], re.S | re.I)
        assert m, (path, name)
        script = '' if 'max-tools.js' in page['body'] else asset_tag('max-tools.js')
        style = '' if 'mx-tool{' in page['body'] else STYLE
        page['body'] = page['body'][:m.end()] + style + tool_html(name, root) + page['body'][m.end():] + script
        # A tool file may carry the date its key was added, so the sitemap lastmod moves with the content.
        tool_src = root / 'src' / ('tool-' + name + '.json')
        if tool_src.exists():
            added = json.loads(tool_src.read_text()).get('modified')
            if added:
                page['modified'] = max(page.get('modified', ''), added)
        done.append(path + ' tool ' + name)
    return done


def dedupe_schema(html):
    """One Article node and one BreadcrumbList node on a page. The later Article joins the first; the longest breadcrumb stays."""
    blocks = list(re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S))
    if len(blocks) < 2:
        return html
    parsed = []
    for m in blocks:
        try:
            parsed.append(json.loads(m.group(1).replace('<\\/', '</')))
        except ValueError:
            return html
    def nodes(data):
        return data['@graph'] if isinstance(data, dict) and '@graph' in data else [data]
    articles = [(i, n) for i, data in enumerate(parsed) for n in nodes(data) if isinstance(n, dict) and n.get('@type') == 'Article']
    webpages = [(i, n) for i, data in enumerate(parsed) for n in nodes(data) if isinstance(n, dict) and n.get('@type') == 'WebPage']
    crumbs = [(i, n) for i, data in enumerate(parsed) for n in nodes(data) if isinstance(n, dict) and n.get('@type') == 'BreadcrumbList']
    faqs = [(i, n) for i, data in enumerate(parsed) for n in nodes(data) if isinstance(n, dict) and n.get('@type') == 'FAQPage']
    drop = []
    if len(articles) > 1:
        keep = articles[0][1]
        for i, n in articles[1:]:
            for key, value in n.items():
                if key not in keep and key != '@context':
                    keep[key] = value
            if n.get('dateModified', '') > keep.get('dateModified', ''):
                keep['dateModified'] = n['dateModified']
            drop.append((i, n))
    if len(webpages) > 1:
        keep_wp = webpages[0][1]
        for i, n in webpages[1:]:
            for key, value in n.items():
                if key not in keep_wp and key != '@context':
                    keep_wp[key] = value
            drop.append((i, n))
    if len(crumbs) > 1:
        best = max(crumbs, key=lambda c: len(c[1].get('itemListElement', [])))
        drop += [c for c in crumbs if c[1] is not best[1]]
    if len(faqs) > 1:
        keep_faq = faqs[0][1]
        seen_q = {q.get('name', '').strip().casefold() for q in keep_faq.get('mainEntity', []) if isinstance(q, dict)}
        for i, n in faqs[1:]:
            for q in n.get('mainEntity', []):
                if isinstance(q, dict) and q.get('name', '').strip().casefold() not in seen_q:
                    keep_faq.setdefault('mainEntity', []).append(q)
                    seen_q.add(q.get('name', '').strip().casefold())
            drop.append((i, n))
    if not drop:
        return html
    for i, n in drop:
        data = parsed[i]
        if isinstance(data, dict) and '@graph' in data:
            data['@graph'] = [g for g in data['@graph'] if g is not n]
        else:
            parsed[i] = None
    out = html
    for m, data in reversed(list(zip(blocks, parsed))):
        new = '' if data is None or (isinstance(data, dict) and data.get('@graph') == []) else '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + '</script>'
        out = out[:m.start()] + new + out[m.end():]
    return out
