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
    selected=['/','/about/','/guides/','/fishing-licenses/','/fishing-licenses/non-resident-prices/','/fishing-licenses/free-fishing-days/','/guides/florida-visitor-fishing-license-planner/','/environments/ice-fishing/','/guides/minnesota-fish-house-rental-checklist/',
              '/destinations/florida-keys/','/destinations/bozeman/','/destinations/yakutat/','/environments/','/fishing-lingo/','/tools/weather/','/tools/tides/','/atlas/','/plan/','/search/']
    selected += ['/trip-types/'+slug+'/' for slug in catalog.get('tripTypes', {})]
    selected += ['/guides/'+g['slug']+'/' for g in guides]
    selected += ['/fishing-licenses/'+s+'/' for s in ['us-florida','us-alaska','us-california','us-minnesota','us-montana']]
    selected=list(dict.fromkeys(p for p in selected if p in pages and not pages[p].get('noindex') and not pages[p].get('redirectTo')))[:50]
    lines=['# Castward','','> Fishing trip guides, water guides, gear comparisons, and planning tools.','','Castward publishes destination and preparation information. Confirm current rules with the cited fisheries authority.','', '## Useful pages','']
    lines += [f'- [{pages[p]["title"].removesuffix(" | Castward")}]({origin+p}): {pages[p]["desc"]}' for p in selected]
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
