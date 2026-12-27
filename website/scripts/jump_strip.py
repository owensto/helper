"""Pass 4: a Quick-Jump pill strip on guide and trip pages.

The strip only links to section ids that already exist on the page. It adds no
copy that makes a claim, and it never changes titles, H1s, canonicals or JSON-LD.
"""
import re
from html import escape as E

# (label, ids to try in order). The first id found on the page wins.
JUMPS = [
    ('Overview', ('answer', 'quick-answer', 'overview', 'local-water-description')),
    ('Waters', ('where-to-fish', 'waters', 'where')),
    ('Species', ('target-species',)),
    ('Seasons', ('seasons', 'trip-season', 'when', 'season')),
    ('Steps', ('steps', 'how')),
    ('Gear', ('gear', 'bring', 'materials', 'shopping-list')),
    ('Rules', ('rules', 'licence')),
    ('FAQ', ('faq',)),
]
MIN_PILLS = 3
GEAR_SECTION = '<section class="prose-block shopping-list cw-gear-recs"'


def _has_id(body, i):
    return re.search(r'<(?:section|div|h2|h3)\b[^>]*\bid="' + re.escape(i) + '"', body) is not None


def strip_html(body, label):
    found = []
    for name, ids in JUMPS:
        for i in ids:
            if _has_id(body, i):
                found.append((body.find('id="' + i + '"'), name, i))
                break
    # Keep each id once, in page order.
    seen, rows = set(), []
    for pos, name, i in sorted(found):
        if i not in seen:
            seen.add(i)
            rows.append((name, i))
    if len(rows) < MIN_PILLS:
        return ''
    links = ''.join('<a href="#' + E(i, quote=True) + '">' + E(n) + '</a>' for n, i in rows)
    return '<nav class="wrap cw-jump" aria-label="' + E(label, quote=True) + '"><span class="cw-jump-label">Jump to</span>' + links + '</nav>'


def _join(v, n=2):
    if isinstance(v, str):
        v = [v]
    return ' · '.join(str(x) for x in (v or [])[:n])


def trip_tiles(t):
    """Water-access summary tiles. Every value comes from the trip record; nothing is invented."""
    rows = [('Water', _join(t.get('water'))), ('Access', _join(t.get('access'))),
            ('Method', _join(t.get('methods'))), ('Habitat', _join(t.get('habitats'), 1))]
    if t.get('contentTier') != 'preparation-brief' and t.get('fish'):
        rows.append(('Target fish', str(len(t['fish']) if isinstance(t['fish'], list) else 1)))
    checked = (t.get('review') or {}).get('checked')
    if checked:
        rows.append(('Checked', str(checked)))
    rows = [(k, v) for k, v in rows if v]
    if len(rows) < 3:
        return ''
    return ('<div class="wrap trip-summary" role="group" aria-label="Water and access summary"><dl>'
            + ''.join('<div><dt>' + E(k) + '</dt><dd>' + E(v) + '</dd></div>' for k, v in rows) + '</dl></div>')


def action_bar(kind):
    """Pass 5: Copy field summary + Print field card. Handlers live in app.js. No claims, no links."""
    label = 'Trip field card actions' if kind == 'trips' else 'Guide field card actions'
    return ('<div class="wrap cw-actionbar" role="group" aria-label="' + label + '">'
            '<span class="cw-actionbar-label">Field card</span>'
            '<button type="button" class="cw-act cw-act-copy" data-cw-action="copy">Copy field summary</button>'
            '<button type="button" class="cw-act cw-act-print" data-cw-action="print">Print field card</button>'
            '<span class="cw-act-status" role="status" aria-live="polite"></span></div>')


def install(pages, trips=()):
    added = 0
    by_path = {t.get('canonicalPath', '/trips/' + t['id'] + '/'): t for t in trips}
    for path, page in pages.items():
        m = re.fullmatch(r'/(guides|trips)/[^/]+/', path)
        if not m or page.get('redirectTo') or 'cw-jump' in page.get('body', ''):
            continue
        body = page['body']
        if 'id="gear"' not in body and GEAR_SECTION in body:
            body = body.replace(GEAR_SECTION, GEAR_SECTION + ' id="gear"', 1)
        label = 'Guide sections' if m.group(1) == 'guides' else 'Trip sections'
        nav = strip_html(body, label)
        if m.group(1) == 'trips' and path in by_path and 'trip-summary' not in body:
            nav = trip_tiles(by_path[path]) + nav
        if 'cw-actionbar' not in body:
            nav += action_bar(m.group(1))
        pos = -1
        if m.group(1) == 'guides' and 'guide-hero' in body:
            hero = body.find('guide-hero')
            end = body.find('</figure>', hero)
            pos = end + 9 if end >= 0 else -1
        if pos < 0:
            intro = body.find('class="wrap page-intro"')
            pos = body.find('<section', intro) if intro >= 0 else -1
        if pos < 0:
            continue
        page['body'] = body[:pos] + nav + body[pos:]
        added += 1
    return added
