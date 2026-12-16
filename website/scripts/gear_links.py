"""Short gear pages for the links named in the long Castward videos: /g/<slug>/ and the /g/ kit index."""
import json
from html import escape as E
from urllib.parse import urlencode

import re

TAG = 'mediaatlas08-20'


def _slug(text, limit=32):
    return re.sub(r'[^a-z0-9]+', '-', str(text or '').lower()).strip('-')[:limit] or 'tackle'


def _buy(item, cls='btn', label='Shop on Amazon ↗', page_slug='gear'):
    prod_slug = _slug(item.get('slug') or item.get('name'), 32)
    ascsubtag = f'castward_{_slug(page_slug, 28)}_{prod_slug}'[:96]
    href = 'https://www.amazon.com/s?' + urlencode({'k': item['search_query'], 'tag': TAG, 'ascsubtag': ascsubtag})
    return ('<a class="' + cls + '" href="' + E(href, quote=True) + '" target="_blank" '
            'rel="sponsored nofollow noopener noreferrer" data-outbound="shopping" '
            'data-amz-product="' + E(prod_slug, quote=True) + '" '
            'data-track-src="amz:' + E(prod_slug, quote=True) + '" '
            'aria-label="Shop on Amazon: ' + E(item['name'], quote=True) + '">' + label + '</a>')


def install(pages, root, add, intro, bread):
    items = json.loads((root / 'src/gear-links.json').read_text())
    tools_bar = ('<div class="cw-gear-crosslinks">'
                 '<span class="eyebrow">PAIR WITH CASTWARD TOOLS</span>'
                 '<p><a href="/tools/fishing-knots/">Essential fishing knots ↗</a> · '
                 '<a href="/tools/fishing-hook-size-chart/">Hook size chart ↗</a> · '
                 '<a href="/tools/fishing-line-spool-calculator/">Line spool calculator ↗</a> · '
                 '<a href="/tools/fishing-line-diameter-chart/">Line diameter chart ↗</a> · '
                 '<a href="/tools/fishing-drag-calculator/">Reel drag calculator ↗</a> · '
                 '<a href="/tools/fish-water-temperature-chart/">Water temperature chart ↗</a> · '
                 '<a href="/tools/fish-mercury-safe-eating-chart/">FDA fish mercury chart ↗</a> · '
                 '<a href="/tools/how-to-measure-a-fish/">Fish measurement guide ↗</a> · '
                 '<a href="/tools/fish-barotrauma-descending-guide/">Barotrauma &amp; descending guide ↗</a> · '
                 '<a href="/tools/fishing-rigs-chart/">Fishing rigs chart ↗</a> · '
                 '<a href="/tools/fish-fillet-yield-calculator/">Fillet yield calculator ↗</a> · '
                 '<a href="/tools/barometric-pressure-fishing-chart/">Barometric pressure chart ↗</a> · '
                 '<a href="/tools/fishing-boat-safety-checklist/">Boat safety checklist ↗</a> · '
                 '<a href="/tools/fishing-rod-power-action-chart/">Rod power &amp; action ↗</a> · '
                 '<a href="/tools/fishing-sinker-weight-chart/">Sinker weights ↗</a> · '
                 '<a href="/tools/fly-line-weight-chart/">Fly line chart ↗</a> · '
                 '<a href="/tools/fish-weight-calculator/">Fish weight calculator ↗</a> · '
                 '<a href="/guides/">Field guides ↗</a></p></div>')
    kits = {}
    for x in items:
        kits.setdefault(x['kit'], []).append(x)
    for x in items:
        siblings = [s for s in kits[x['kit']] if s['slug'] != x['slug']][:4]
        more = ''
        if siblings:
            more = ('<div class="cw-gear-more"><h2>More from ' + E(x['kit']) + '</h2><ul class="shop-items">'
                    + ''.join('<li class="shop-item"><div><h3><a href="/g/' + E(s['slug'], quote=True) + '/">'
                              + E(s['name']) + '</a></h3><p>' + E(s['why']) + '</p></div>'
                              + _buy(s, cls='category-link', label='Shop on Amazon ↗') + '</li>'
                              for s in siblings)
                    + '</ul></div>')
        body = (bread(x['name'], ('/g/', 'Gear from the videos'))
                + intro('FROM THE VIDEO: ' + E(x['kit'].upper()), E(x['name']), E(x['why']))
                + '<section class="wrap section"><div class="cw-gear-hero-cta">'
                + _buy(x, cls='btn', label='See options on Amazon ↗')
                + ' <a class="btn outline" href="/g/">Full Castward kit ↗</a></div>'
                + more + tools_bar
                + '<p class="spaced"><a href="/videos/">Watch Castward fishing videos ↗</a></p></section>')
        add('/g/' + x['slug'] + '/', x['name'] + ' | Castward gear', x['why'][:155], body, noindex=True)

    groups = []
    for kit, xs in kits.items():
        cards = ''.join(
            '<li class="shop-item"><div><span class="shop-tier">' + E(kit) + '</span>'
            '<h3><a href="/g/' + E(x['slug'], quote=True) + '/">' + E(x['name']) + '</a></h3>'
            '<p>' + E(x['why']) + '</p></div>'
            + _buy(x, cls='category-link', label='Shop on Amazon ↗') + '</li>'
            for x in xs
        )
        groups.append('<div class="gear-kit-group"><h2>' + E(kit) + '</h2><ul class="shop-items">' + cards + '</ul></div>')

    add('/g/', 'Gear from the Castward videos | Castward',
        'The rods, lines, lures, knots, rigs and tools named in the Castward long videos, with direct Amazon searches and why each item is in the kit.',
        bread('Gear from the videos') + intro('GEAR FROM THE VIDEOS', 'The kit from the videos.',
                                              'Every rod, line, lure, rig and tool named in our long fishing videos, grouped by kit with direct search links.')
        + '<section class="wrap section">' + ''.join(groups) + tools_bar + '</section>', noindex=True)
