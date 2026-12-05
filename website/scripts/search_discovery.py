"""Shared entity metadata and a small, curated text guide to useful site pages."""
import json
from html import escape
from pathlib import Path


def metadata(path, page, origin):
    if not origin:
        return ''
    organization = {'@type':'Organization','@id':origin+'/#organization','name':'Castward','url':origin+'/',
        'sameAs':['https://www.youtube.com/@castwardapp','https://www.instagram.com/castwardapp/','https://www.pinterest.com/castward/']}
    website = {'@type':'WebSite','@id':origin+'/#website','name':'Castward','url':origin+'/',
        'publisher':{'@id':origin+'/#organization'},'potentialAction':{'@type':'SearchAction','target':{'@type':'EntryPoint','urlTemplate':origin+'/search/?q={search_term_string}'},'query-input':'required name=search_term_string'}}
    crumbs = [{'@type':'ListItem','position':1,'name':'Home','item':origin+'/'}]
    parents = {'guides':'Field guides', 'fishing-licenses':'Fishing licenses', 'environments':'Waters', 'trip-types':'Trip types'}
    parts = path.strip('/').split('/')
    if len(parts) > 1 and parts[0] in parents:
        crumbs.append({'@type':'ListItem','position':2,'name':parents[parts[0]],'item':origin+'/'+parts[0]+'/'})
    if path != '/':
        crumbs.append({'@type':'ListItem','position':len(crumbs)+1,'name':page['title'].removesuffix(' | Castward'),'item':origin+path})
    graph=[organization,website,{'@type':'BreadcrumbList','itemListElement':crumbs}]
    return '<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':graph}).replace('</','<\\/')+'</script>'


def feeds(dist, pages, root, origin):
    if not origin:
        return
    catalog=json.loads((root/'src/guides.json').read_text())
    guides=catalog['articles']
    topics = {
        'Fishing licences': ['/fishing-licenses/', '/fishing-licenses/non-resident-prices/', '/fishing-licenses/free-fishing-days/'] + ['/fishing-licenses/us-' + state + '/' for state in ('california', 'florida', 'texas', 'alaska', 'washington', 'michigan', 'minnesota', 'colorado', 'new-york', 'north-carolina')],
        'Tides, weather and dates': ['/tools/fishing-calendar/', '/tides/', '/tools/tides/', '/tools/weather/', '/seasons/', '/near-me/'],
        'Packing and trip preparation': ['/guides/alaska-fishing-packing-list/', '/guides/florida-keys-fishing-packing-list/', '/guides/minnesota-ice-fishing-packing-list/', '/guides/minnesota-fish-house-rental-checklist/', '/guides/first-offshore-fishing-charter-checklist/'],
        'Fish and local names': ['/species/', '/fishing-lingo/'] + ['/species/' + fish + '/' for fish in ('lake-trout', 'brook-trout', 'swordfish', 'sea-trout', 'lake-sturgeon', 'gummy-shark', 'black-drum', 'shoal-bass')],
        'Waters and trip guides': ['/', '/about/', '/guides/', '/environments/', '/trips/', '/atlas/'] + ['/trip-types/' + slug + '/' for slug in catalog.get('tripTypes', {})],
    }
    lines=['# Castward','','> Fishing trip guides, water guides, gear comparisons, and planning tools.','','Castward publishes destination and preparation information. Confirm current rules with the cited fisheries authority.']
    seen=set()
    for topic, paths in topics.items():
        lines += ['', '## ' + topic, '']
        for path in paths:
            if path in seen or path not in pages or pages[path].get('noindex') or pages[path].get('redirectTo'):
                continue
            seen.add(path)
            lines.append(f'- [{pages[path]["title"].removesuffix(" | Castward")}]({origin+path}): {pages[path]["desc"]}')
    (dist/'llms.txt').write_text('\n'.join(lines)+'\n')
    full=lines+['','## Guide answers','']
    for g in guides:
        full += ['### '+g['title'],origin+'/guides/'+g['slug']+'/', 'Updated '+g.get('updated','2026-11-10'),g.get('quickAnswer',g['description']),'']
    for water_id, g in catalog.get('waters', {}).items():
        full += ['### '+g['title'],origin+'/environments/'+water_id+'/', 'Updated '+g['updated'],g['quickAnswer'],'']
    for slug, g in catalog.get('tripTypes', {}).items():
        full += ['### '+g['title'],origin+'/trip-types/'+slug+'/', 'Updated '+g['updated'],g['quickAnswer'],'']
    full += ['## Fish identification and first trips', '']
    for path in ['/species/tarakihi/', '/species/common-dace/', '/species/largemouth-bass/', '/species/cachama/', '/species/european-flounder/', '/species/pacific-herring/', '/species/shoal-bass/', '/species/mozambique-tilapia/', '/species/coarse-fish/', '/species/milkfish/', '/destinations/yakutat/', '/fishing-licenses/np/']:
        full += ['### '+pages[path]['title'], origin+path, 'Updated '+pages[path]['modified'], pages[path]['desc'], '']
    (dist/'llms-full.txt').write_text('\n'.join(full)+'\n')


def compact_titles(pages, dist):
    import re
    changes=[]
    for path,page in pages.items():
        old=page['title']
        title=old
        if path.startswith('/species/') and path.endswith('-group/'):
            sibling=path.replace('-group/', '/')
            if sibling in pages and pages[sibling]['title'].split(' fishing')[0] == old.split(' fishing')[0]:
                title=old.split(' fishing')[0] + ' group: fishing and local names | Castward'
        if path == '/north-america/united-states/regions/alaska/':
            title='Alaska regional fishing trips | Castward'
        if len(title)>60:
            title=re.sub(r'\s*[|—–-]\s*Castward$', '', title)
        if len(title)>60:
            title=title.replace(': species, season and trip plan', ': trip guide')
            title=title.replace(' fishing, local names and destinations', ' fishing and local names')
        if title != old:
            page['title']=title
            page['modified']=max(page.get('modified','2026-11-10'),'2026-11-12')
            changes.append({'url':path,'old':old,'new':title})
    (dist.parent/'test-results').mkdir(parents=True, exist_ok=True)
    (dist.parent/'test-results/title-changes.json').write_text(json.dumps(changes,indent=2)+'\n')


def related_collections(pages):
    """Link existing sibling collections; never change trip eligibility or dates."""
    from collections import defaultdict
    import re
    groups = defaultdict(list)
    for path, page in pages.items():
        if page.get('noindex') or page.get('redirectTo'):
            continue
        if page['kind'] in ('collection', 'continent') or path.startswith('/environments/') and path != '/environments/':
            groups[path.rstrip('/').rsplit('/', 1)[0]].append(path)
    for family, paths in groups.items():
        paths.sort()
        if len(paths) < 2:
            parent = family.rsplit('/', 1)[0] + '/'
            if parent in pages and not pages[parent].get('noindex'):
                for target in paths:
                    pages[parent]['body'] += '<section class="wrap prose-block" data-related-collections><h2>Explore this region</h2><p><a href="' + escape(target, quote=True) + '">' + escape(pages[target]['title'].removesuffix(' | Castward')) + '</a></p></section>'
            continue
        for i, path in enumerate(paths):
            targets = list(dict.fromkeys(paths[(i + step) % len(paths)] for step in (1, 2, -1)))
            targets = [p for p in targets if p != path]
            label = 'Compare other waters' if family == '/environments' else 'Compare regions' if family.endswith('/regions') else 'Explore more places'
            links = []
            for target in targets:
                title = re.sub(r'\s*[|—]\s*Castward$', '', pages[target]['title'])
                links.append('<li><a href="' + escape(target, quote=True) + '">' + escape(title) + '</a></li>')
            pages[path]['body'] += '<section class="wrap prose-block" data-related-collections><h2>' + label + '</h2><ul>' + ''.join(links) + '</ul></section>'


def recovery_links(pages):
    """December 4 measured targets: contextual discovery only, no article date change."""
    import re
    targets = [
        ('/fishing-licenses/ph/', 'For a Philippines trip, check the {link} before you choose your water.', 'Philippines fishing licence and permit rules',
         ['/fishing-licenses/', '/species/giant-trevally/', '/species/mahi-mahi/']),
        ('/species/copper-shark/', 'Compare the {link} before you identify a coastal shark.', 'copper shark identification guide',
         ['/species/', '/species/gummy-shark/', '/species/blacktip-shark/']),
        ('/species/shoal-bass/', 'For a river bass trip, use the {link} to check the fish name and range.', 'shoal bass guide',
         ['/species/', '/species/largemouth-bass/', '/species/spotted-bass/']),
        ('/species/gummy-shark/', 'For a shark trip in southern Australia, check the {link} first.', 'gummy shark size and bag limits',
         ['/fishing-licenses/au-victoria/', '/fishing-licenses/au-south-australia/', '/species/copper-shark/']),
    ]
    for target, sentence, label, sources in targets:
        assert not pages[target].get('noindex'), target
        for source in sources:
            assert not pages[source].get('noindex'), source
            addition = sentence.format(link='<a href="' + target + '">' + label + '</a>')
            pages[source]['body'], count = re.subn(r'(<h1\b[^>]*>.*?</h1>.*?<p\b[^>]*>.*?)(</p>)',
                lambda m: m[1] + ' ' + addition + m[2], pages[source]['body'], count=1, flags=re.S)
            assert count == 1, source
    # Home page routes to rebuilt pages that wait for a crawl (GSC last crawl before the rebuild).
    home = [
        ('/species/shoal-bass/', 'Shoal bass', 'Georgia, Florida and Alabama limits, and how to tell it from other river bass'),
        ('/species/gummy-shark/', 'Gummy shark', 'Victoria and South Australia size and bag limits'),
        ('/species/copper-shark/', 'Copper shark', 'marks to check and where it lives'),
        ('/trip-types/buoy-10-salmon/', 'Buoy 10 salmon fishing', 'season plan by date, size limits and endorsements'),
        ('/fishing-licenses/ph/', 'Philippines fishing licence', 'what the law says for visitors'),
    ]
    items = []
    for target, label, note in home:
        assert not pages[target].get('noindex') and not pages[target].get('redirectTo'), target
        items.append('<li><a href="' + target + '">' + label + '</a>: ' + note + '</li>')
    pages['/']['body'] += ('<section class="wrap prose-block" id="rules-and-fish-guides"><h2>Fish and rule guides with agency tables</h2>'
                           '<p>Each guide takes its limits, dates or marks from the fisheries agency and links the source.</p>'
                           '<ul>' + ''.join(items) + '</ul></section>')
