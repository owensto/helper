"""Upgrades for existing pages with fewer than 5 Google impressions a week (GSC pages, week to 2027-01-01).

1. Species pages: a circle-hook rule table from the agency page, a short answer, FAQ and Dataset markup, and a gear card.
2. US state licence pages: Dataset markup and a copy-and-paste embed for the authored trip table already on the page.
3. Tool pages: a gear card directly after the calculator, with products already listed lower on the same page.
4. Contextual links from weak pages to five target pages.

No new URL, and no title, H1, canonical or robots change.
"""
import json
import re
from html import escape as E

from growth_sprint import CC_BY, ORIGIN, gear_card
from index_recovery_links import _existing_hrefs, _is_kept
from max_extras import add_faq_schema, ld

DATE = '2027-01-01'
CHECKED = '1 January 2027'

# States with 5 or more impressions in the week. Their licence pages are left alone.
STRONG_STATES = {'california', 'florida', 'kansas', 'louisiana', 'texas', 'washington', 'west-virginia'}

FWC = ('Florida FWC: reef fish gear rules', 'https://myfwc.com/fishing/saltwater/recreational/gear-rules/')
ASMFC = ('ASMFC: Atlantic striped bass', 'https://asmfc.org/species/atlantic-striped-bass/')
VMRC = ('Virginia VMRC: recreational fishing rules', 'https://webapps.mrc.virginia.gov/public/reports/swrecfishingrules.php')
HMS = ('NOAA Fisheries: Atlantic HMS tournaments',
       'https://www.fisheries.noaa.gov/atlantic-highly-migratory-species/atlantic-highly-migratory-species-tournaments')

REEF = ['northern-red-snapper', 'gag', 'red-grouper', 'grey-snapper', 'mutton-snapper', 'lane-snapper', 'cubera-snapper',
        'yellowtail-snapper', 'red-porgy', 'lesser-amberjack', 'snowy-grouper', 'yellowedge-grouper']
BILLFISH = ['blue-marlin', 'atlantic-white-marlin', 'atlantic-sailfish']
STRIPED = ['striped-bass']

_GEAR = 'Dehooking device; descending device or venting tool, rigged and ready'
_ATLANTIC_HOOKS = ('North of 28° N: non-stainless, non-offset circle hooks. '
                   'South of 28° N: non-stainless hooks.')
REEF_ROWS = [
    ('Gulf, state waters', 'Non-stainless, non-offset circle hooks', _GEAR),
    ('Gulf, federal waters', 'Non-stainless circle hooks', _GEAR),
    ('Atlantic, state waters', _ATLANTIC_HOOKS, _GEAR),
    ('Atlantic, federal waters', _ATLANTIC_HOOKS, 'Dehooking device; descending device on board and readily available'),
]
BILLFISH_ROWS = [
    ('Natural bait', 'Non-offset circle hooks only'),
    ('Natural and artificial bait together', 'Non-offset circle hooks only'),
    ('Artificial lures', 'J-hooks are allowed'),
]
STRIPED_ROWS = [
    ('Atlantic coast, ASMFC Addendum VI', 'Circle hooks when fishing with bait'),
    ('Virginia marine waters, 4 VAC 20-252-50', 'Non-offset, corrodible, non-stainless steel circle hooks with live or chunk bait'),
]

HOOKS = ('Non-offset circle hooks', 'non offset circle hooks non stainless saltwater', 'circle-hooks')
DEHOOKER = ('Dehookers', 'saltwater fish dehooker tool', 'dehooker')
DESCENDER = ('Descending devices', 'fish descending device reef fishing', 'descending-device')


def rule_spec(kind, name):
    """(heading, answer, table columns, rows, sources, gear items, note) for one species."""
    if kind == 'reef':
        return (
            f'What hook do Florida rules require for {name}?',
            f'In Florida, boat anglers who fish for {name} with natural bait need non-stainless circle hooks in Gulf waters '
            f'and in Atlantic waters north of 28° N. Gulf state waters and northern Atlantic waters also require the non-offset type. '
            f'Source: Florida FWC, checked {CHECKED}.',
            ('Water', 'Hook rule with natural bait', 'Also on board'), REEF_ROWS, [FWC], [HOOKS, DESCENDER, DEHOOKER],
            'These are gear rules. They do not set the season, the size limit or the bag limit. Check FWC before you keep a fish.')
    if kind == 'billfish':
        return (
            f'What hook do US billfish tournaments require for {name}?',
            f'In US Atlantic billfish tournaments, anglers who fish for {name} with natural bait, or natural and artificial bait '
            f'together, must use non-offset circle hooks. J-hooks are allowed in these tournaments only with artificial lures. '
            f'Source: NOAA Fisheries, checked {CHECKED}.',
            ('Bait', 'Hook rule in a billfish tournament'), BILLFISH_ROWS, [HMS], [HOOKS, DEHOOKER],
            'This table covers tournament hooks only. Check the current NOAA rules for permits, size limits and reporting.')
    return (
        f'What hook do the rules require for {name} with bait?',
        f'Recreational anglers who use bait for {name} on the Atlantic coast fall under the ASMFC circle-hook rule. '
        f'Virginia marine rules require non-offset, corrodible, non-stainless steel circle hooks with live or chunk bait. '
        f'State rules can differ. Checked {CHECKED}.',
        ('Water or rule', 'Hook requirement'), STRIPED_ROWS, [ASMFC, VMRC], [HOOKS, DEHOOKER],
        'These are hook rules. They do not set the season or the size limit. Check your state agency before you fish.')


def in_sentence(name):
    return name if name.startswith('Atlantic') else name[0].lower() + name[1:]


def table(columns, rows, label):
    head = ''.join(f'<th scope="col">{E(c)}</th>' for c in columns)
    body = ''.join('<tr><th scope="row">' + E(r[0]) + '</th>' + ''.join(f'<td>{E(c)}</td>' for c in r[1:]) + '</tr>' for r in rows)
    return (f'<div class="field-table-scroll" role="region" tabindex="0" aria-label="{E(label, quote=True)}">'
            f'<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def dataset(path, anchor, name, description, variables, sources, modified):
    return ld({'@context': 'https://schema.org', '@type': 'Dataset', '@id': ORIGIN + path + '#' + anchor, 'name': name,
               'description': description, 'url': ORIGIN + path + '#' + anchor,
               'creator': {'@type': 'Organization', 'name': 'Castward', 'url': ORIGIN + '/'},
               'isAccessibleForFree': True, 'license': CC_BY, 'dateModified': modified, 'isBasedOn': sources,
               'variableMeasured': [{'@type': 'PropertyValue', 'name': k, 'value': v} for k, v in variables]})


def touch(page):
    page['modified'] = max(page.get('modified', ''), DATE)


def install_rules(pages, names, kept, tag):
    done = []
    marker = '<section id="regulations">'
    for kind, ids in (('reef', REEF), ('billfish', BILLFISH), ('striped', STRIPED)):
        for sid in ids:
            path = '/species/' + sid + '/'
            if not kept(path) or marker not in pages[path]['body']:
                raise ValueError('Rule table target is missing: ' + path)
            name = names[sid]
            heading, answer, columns, rows, sources, gear, note = rule_spec(kind, in_sentence(name))
            links = '; '.join(f'<a href="{E(u, quote=True)}" target="_blank" rel="noopener noreferrer">{E(t)}</a>' for t, u in sources)
            block = (f'<section id="hook-rules" class="cw-hook-rules"><h2>{E(heading)}</h2>'
                     f'<p class="geo-answer-box"><strong>Quick answer:</strong> {E(answer)}</p>'
                     + table(columns, rows, f'Hook rules for {name}')
                     + f'<p class="small">{E(note)} Source: {links}. Checked {CHECKED}.</p>'
                     + gear_card('GEAR FOR THIS RULE', 'Rig for a clean release', 'Circle hooks and a dehooker help you release a fish you cannot keep.',
                                 gear, tag, sid)
                     + '</section>')
            block += dataset(path, 'hook-rules', f'Hook rules for {name}', answer,
                             [(r[0], '. '.join(r[1:])) for r in rows], [u for _, u in sources], DATE)
            body = pages[path]['body'].replace(marker, block + marker, 1)
            pages[path]['body'] = add_faq_schema(body, [{'q': heading, 'a': answer}])
            touch(pages[path])
            done.append(path)
    return done


COPY_SCRIPT = ('<script>document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest("[data-fee-copy]");if(!b)return;'
               'var d=b.closest("details"),t=d.querySelector("textarea"),s=d.querySelector("[role=status]");'
               'function ok(){s.textContent="Copied."}function no(){t.select();s.textContent="Select and copy the code."}'
               'if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t.value).then(ok,no);else no()})</script>')


def embed_code(record, path):
    rows = record['tripPlanning']['rows']
    sources = []
    for row in rows:
        if row.get('source') and row['source'] not in [u for u, _ in sources]:
            sources.append((row['source'], row['authority']))
    checked = max(r['checked'] for r in rows)
    cell = 'style="border:1px solid #ccc;padding:8px;text-align:left;vertical-align:top"'
    return ('<table style="border-collapse:collapse;width:100%;max-width:720px">'
            f'<caption style="text-align:left;font-weight:700;padding:8px 0">{E(record["name"])} fishing licence by trip length '
            f'(<a href="{ORIGIN + path}">Castward</a>)</caption>'
            f'<tr><th {cell}>Your trip</th><th {cell}>Licence and price</th></tr>'
            + ''.join(f'<tr><td {cell}>{E(r["trip"])}</td><td {cell}>{E(r["permit"])}</td></tr>' for r in rows)
            + '</table><p style="font-size:13px">Checked ' + checked + '. Sources: '
            + ', '.join(f'<a href="{E(u, quote=True)}">{E(n)}</a>' for u, n in sources) + '.</p>')


def install_states(pages, licences, kept):
    done = []
    marker = '<section class="lic-step"><h2>What should you check before you leave?</h2>'
    for r in licences:
        sid = r['id']
        path = '/fishing-licenses/' + sid + '/'
        if r.get('country') != 'United States' or not sid.startswith('us-') or sid == 'us-federal':
            continue
        if sid[3:] in STRONG_STATES or not r.get('tripPlanning') or not kept(path) or marker not in pages[path]['body']:
            continue
        rows = r['tripPlanning']['rows']
        box = ('<details class="prose-block cw-embed-box" id="embed-trip-table"><summary>Copy this trip table to your club or shop page</summary>'
               '<p>The code is a plain table with its sources, its check date and a link to this page. Prices change, so copy it again each season.</p>'
               f'<textarea readonly rows="4" style="width:100%;font-family:monospace;font-size:12px" aria-label="Embed code for the {E(r["name"])} trip table">'
               + E(embed_code(r, path)) + '</textarea>'
               '<p><button type="button" class="btn outline" data-fee-copy>Copy table code</button> <span class="small" role="status" aria-live="polite"></span></p></details>')
        data = dataset(path, 'trip-table', f'{r["name"]} visitor fishing licence by trip length',
                       f'Licence choice and price by trip length for {r["name"]}, with the state source and check date for each row.',
                       [(row['trip'], row['permit']) for row in rows],
                       sorted({row['source'] for row in rows if row.get('source')}), max(row['checked'] for row in rows))
        body = pages[path]['body'].replace('<section class="lic-step lic-plan">', '<section class="lic-step lic-plan" id="trip-table">', 1)
        body = body.replace(marker, box + data + marker, 1)
        pages[path]['body'] = body + COPY_SCRIPT
        touch(pages[path])
        done.append(path)
    return done


def section_end(body, start):
    """Index just after the </section> that closes the section opening at start."""
    depth = 0
    for m in re.finditer(r'<section\b|</section>', body[start:]):
        depth += -1 if m.group(0) == '</section>' else 1
        if depth == 0:
            return start + m.end()
    raise ValueError('Unclosed section')


# These calculators already draw a matched gear card inside the result with JavaScript.
RESULT_CARD_IN_SCRIPT = {'/tools/' + t + '/' for t in ('fish-weight-calculator', 'fishing-drag-calculator', 'fishing-knots',
                                                        'fishing-line-spool-calculator', 'fishing-rigs-chart')}


def install_tool_cards(pages, kept, tag):
    done = []
    for path, page in list(pages.items()):
        if (not path.startswith('/tools/') or path in ('/tools/', '/tools/fishing-calendar/')
                or path in RESULT_CARD_IN_SCRIPT or not kept(path)):
            continue
        m = re.search(r'<section\b[^>]*(?:class="(?:fw-box|fk-box|aiq-shell)[ "]|id="checklist")[^>]*>', page['body'])
        items = (page.get('affiliateItems') or [])[:2]
        if not m or not items:
            continue
        links = [(i['name'], i['query'], re.sub(r'[^a-z0-9]+', '-', i['name'].lower()).strip('-')[:31]) for i in items]
        card = ('<div class="wrap">' + gear_card('GEAR FOR THIS RESULT', 'Take the result to the water',
                                                 'Each button opens a product search. Notes on each item are lower on the page.',
                                                 links, tag, path.strip('/').split('/')[-1] + '_result') + '</div>')
        end = section_end(page['body'], m.start())
        page['body'] = page['body'][:end] + card + page['body'][end:]
        touch(page)
        done.append(path)
    return done


MZ = '/fishing-licenses/mz/'
MZ_DONORS = ['black-marlin', 'yellowfin-tuna', 'wahoo', 'indo-pacific-sailfish', 'queenfish']


def donor_links(names, licences):
    """(donor path, target path, paragraph HTML). Every fact is in the target page's record."""
    mz = next(r for r in licences if r['id'] == 'mz')
    assert '1,600 MZN per day, 3,300 MZN per week' in mz['summary'], 'Mozambique fee changed'
    nevada = next(r for r in licences if r['id'] == 'us-nevada')
    assert 'California fishing licen' in json.dumps(nevada, ensure_ascii=False), 'Nevada boundary rule changed'
    out = [('/species/' + s + '/', MZ,
            f'FishBase records {E(names[s])} in Mozambique. A foreign angler pays 1,600 MZN a day or 3,300 MZN a week for a marine licence there. '
            f'<a href="{MZ}">Check the Mozambique fishing licence fees and rules</a>.') for s in MZ_DONORS]
    buoy = '/trip-types/buoy-10-salmon/'
    out += [
        ('/tides/washington/skamokawa/', buoy,
         'The Buoy 10 salmon fishery covers the lower Columbia River estuary up to west Puget Island. '
         f'<a href="{buoy}">See Buoy 10 season dates, hook rules and tide planning</a>.'),
        ('/tools/tides/', buoy,
         f'Do you plan fall salmon at the Columbia River mouth? <a href="{buoy}">Read the Buoy 10 salmon guide</a> '
         'for dates, limits and the effect of tide and wind.'),
        ('/fishing-licenses/jp/', '/species/gray-rockfish/',
         'Do you look for kuromenuke? FishBase records gray rockfish (<i>Sebastes glaucus</i>) in Japan. '
         '<a href="/species/gray-rockfish/">Compare its size, range and names</a>.'),
        ('/fishing-licenses/us-nevada/', '/fishing-licenses/us-california/',
         'A California licence is also accepted on Lake Tahoe and Topaz Lake. '
         '<a href="/fishing-licenses/us-california/">See California fishing license costs</a>.'),
    ]
    return out


def install_links(pages, names, licences, kept):
    done = []
    for donor, target, text in donor_links(names, licences):
        if not kept(donor) or not kept(target):
            raise ValueError('Donor link page is missing: ' + donor + ' to ' + target)
        body = pages[donor]['body']
        block = '<div class="wrap"><p class="cw-field-bridge">' + text + '</p></div>'
        marker = '<section id="regulations">'
        pages[donor]['body'] = body.replace(marker, block + marker, 1) if marker in body else body + block
        touch(pages[donor])
        done.append((donor, target, target in _existing_hrefs(body)))
    return done


def llms_lines(origin):
    species = ', '.join(origin + '/species/' + s + '/#hook-rules' for s in (REEF + BILLFISH + STRIPED)[:4])
    return ('\n## Hook rules by species (checked ' + CHECKED + ')\n\n'
            f'- Florida reef fish need non-stainless circle hooks with natural bait in Gulf waters and in Atlantic waters north of 28° N (source: {FWC[1]}).\n'
            f'- US Atlantic billfish tournaments require non-offset circle hooks with natural bait (source: {HMS[1]}).\n'
            f'- Virginia requires non-offset, corrodible, non-stainless circle hooks for striped bass with bait (source: {VMRC[1]}).\n'
            f'- Species tables: {species}\n')


def install(pages, root, holds, origin, tag):
    species = json.loads((root / 'src/species-catalog.json').read_text())['species']
    licences = json.loads((root / 'src/licenses.json').read_text())['jurisdictions']
    names = {s['id']: s['name'] for s in species}
    holds = set(holds)
    kept = lambda p: p in pages and _is_kept(p, pages[p], holds, origin)
    return {
        'rule_tables': len(install_rules(pages, names, kept, tag)),
        'state_embeds': len(install_states(pages, licences, kept)),
        'tool_cards': len(install_tool_cards(pages, kept, tag)),
        'donor_links': len(install_links(pages, names, licences, kept)),
    }
