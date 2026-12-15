"""Indexation hygiene pass: remove crawlable ?query alternates and noindex links.

Runs at the end of scripts/build.py after search_holds.json, index_policy.py, and redirects
have finalized every page's noindex and redirectTo state. Preserves titles, meta descriptions,
core copy, JSON-LD, and lastmod dates untouched (14-day stability cooldown safe).
"""
import re


def planner_controls(markup):
    """Open the personal planner with native form controls, not crawlable links.

    One empty form outside main avoids nested forms. Fragments retain the existing
    destination/kit state without creating another query URL. No script is needed
    to open the planner; its interactive checklist still uses the existing app.
    """
    count = 0

    def replace(match):
        nonlocal count
        pre, href, post, inner = match.groups()
        if _norm_path(href) != '/plan/':
            return match.group(0)
        attrs = re.sub(r'\s+rel="[^"]*"', '', pre + post)
        class_attr = re.search(r'class="([^"]*)"', attrs)
        if class_attr:
            attrs = attrs[:class_attr.end(1)] + ' cw-planner-action' + attrs[class_attr.end(1):]
        else:
            attrs += ' class="cw-planner-action"'
        href = href.replace('/plan/?', '/plan/#', 1)
        count += 1
        return ('<button' + attrs + ' type="submit" form="cw-planner"'
                ' formaction="' + href + '">' + inner + '</button>')

    result = ANCHOR_RE.sub(replace, markup)
    if count:
        result = result.replace('</body>', '<form id="cw-planner" action="/plan/" method="get" hidden></form></body>')
    return result

QUERY_ROUTES = ('glossary', 'tools/tides', 'tools/weather', 'atlas', 'trips', 'plan')
QUERY_HREF_RE = re.compile(
    r'href="/(' + '|'.join(QUERY_ROUTES) + r')/\?([^"]+)"'
)
INTERNAL_UTM_RE = re.compile(r'href="((?:https://castward\.app)?/(?!/)[^"?#]+)\?utm_[^"]+"')
TRIP_CARD_RE = re.compile(
    r'<article\b[^>]*class="[^"]*(?:trip-card|world-card)[^"]*"[^>]*>.*?</article>',
    re.S,
)
ANCHOR_RE = re.compile(r'<a\b([^>]*)href="([^"]+)"([^>]*)>(.*?)</a>', re.S)
LI_ANCHOR_RE = re.compile(r'<li\b[^>]*>\s*<a\b[^>]*href="([^"]+)"[^>]*>.*?</a>\s*</li>', re.S)
HREF_RE = re.compile(r'href="([^"]+)"')


def _norm_path(href):
    if href.startswith('https://castward.app'):
        href = href[len('https://castward.app'):] or '/'
    if not href.startswith('/') or href.startswith('//'):
        return None
    base = href.split('#', 1)[0].split('?', 1)[0]
    return base


def _add_nofollow(attrs):
    m = re.search(r'rel="([^"]*)"', attrs)
    if m:
        rels = m.group(1).split()
        if 'nofollow' not in rels:
            rels.append('nofollow')
            return attrs[:m.start()] + 'rel="' + ' '.join(rels) + '"' + attrs[m.end():]
        return attrs
    return attrs + ' rel="nofollow"'


def install(pages):
    noindex_paths = {
        p for p, x in pages.items()
        if x.get('noindex') or x.get('redirectTo')
    }
    stats = {
        'query_rewrites': 0,
        'cards_omitted': 0,
        'list_items_omitted': 0,
        'country_cards_unlinked': 0,
        'anchors_unwrapped': 0,
        'nofollow_added': 0,
    }

    for path, page in pages.items():
        if page.get('redirectTo'):
            continue
        # Excluded pages can still be crawled. Apply the same link policy so
        # their related cards do not keep sending crawlers to other held URLs.
        body = page['body']

        # 1. Convert crawlable ?query internal links to #hash fragments (JS supports both ? and #) and strip internal ?utm_ duplicates.
        body, n_q = QUERY_HREF_RE.subn(r'href="/\1/#\2"', body)
        body, n_u = INTERNAL_UTM_RE.subn(r'href="\1"', body)
        stats['query_rewrites'] += n_q + n_u

        # 2. Omit held noindex world/trip cards so indexable pages never show dead linkless ghost cards or generic stock fallback photos.
        if 'world-card' in body or 'trip-card' in body:
            cards = list(TRIP_CARD_RE.finditer(body))
            if cards:
                def _is_held_card(html_chunk):
                    for h in HREF_RE.findall(html_chunk):
                        base = _norm_path(h)
                        if base and base in noindex_paths and base != '/plan/':
                            return True
                    return False
                held_flags = [_is_held_card(m.group(0)) for m in cards]
                if any(held_flags):
                    out_parts = []
                    pos = 0
                    for m, is_held in zip(cards, held_flags):
                        out_parts.append(body[pos:m.start()])
                        if is_held:
                            stats['cards_omitted'] += 1
                        else:
                            out_parts.append(m.group(0))
                        pos = m.end()
                    out_parts.append(body[pos:])
                    body = ''.join(out_parts)
                    if all(held_flags):
                        body = re.sub(
                            r'<div class="world-grid">\s*</div>',
                            '<p class="note"><a href="/trips/">Browse fishing trip guides ↗</a> or check <a href="/fishing-licenses/">official fishing licence rules</a>.</p>',
                            body,
                        )

        # 3. On directory lists (/atlas/ static fallback & /fishing-licenses/ grid), omit <li> items targeting noindex.
        if path in ('/atlas/', '/fishing-licenses/'):
            def _filter_li(m):
                base = _norm_path(m.group(1))
                if base and base in noindex_paths and base not in ('/plan/',):
                    stats['list_items_omitted'] += 1
                    return ''
                return m.group(0)
            body = LI_ANCHOR_RE.sub(_filter_li, body)

        # 4. Clean all remaining <a href="NOINDEX"> anchors inside indexable page bodies.
        def _clean_anchor(m):
            pre, href, post, inner = m.group(1), m.group(2), m.group(3), m.group(4)
            base = _norm_path(href)
            if not base or base not in noindex_paths:
                return m.group(0)
            # Interactive planner and video kit links remain usable for humans with rel="nofollow".
            if base == '/plan/' or base == '/g/' or base.startswith('/g/'):
                attrs = pre + 'href="' + href + '"' + post
                if 'nofollow' not in attrs:
                    attrs = _add_nofollow(attrs)
                    stats['nofollow_added'] += 1
                return '<a' + attrs + '>' + inner + '</a>'
            attrs_all = pre + post
            # Preserve country-card layout on /countries/ without linking to noindex stubs.
            if 'country-card' in attrs_all:
                stats['country_cards_unlinked'] += 1
                return '<div class="panel country-card cw-held-card">' + inner + '</div>'
            # Unwrap inline links to held trips/species/countries/licences into plain spans.
            stats['anchors_unwrapped'] += 1
            return '<span class="cw-held-label">' + inner + '</span>'

        body = ANCHOR_RE.sub(_clean_anchor, body)
        if page.get('noindex') and path.startswith('/species/'):
            trip_paths = (_norm_path(href) for href in HREF_RE.findall(body))
            if not any(p and p.startswith('/trips/') and p != '/trips/' for p in trip_paths):
                body = body.replace(' Open a trip for its species sources, access and season details.', '')
        page['body'] = body

    return stats
