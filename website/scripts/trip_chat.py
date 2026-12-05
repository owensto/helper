"""Build retrieval records from final public pages and install the lazy chat entry point."""
import hashlib
import json
from conditions import asset

# The one-tap planner groups the site's water types into five choices. Each has a real gear list page.
WATER_GROUPS = {
    'river': ['Rivers & streams', 'Spring-fed streams', 'Glacier-influenced rivers', 'Tropical floodplains', 'Big rivers', 'Backcountry & small streams', 'Tailwaters (below dams)'],
    'lake': ['Lakes & reservoirs', 'Alpine lakes', 'Ponds & small lakes', 'Great Lakes'],
    'inshore': ['Saltwater flats', 'Estuaries & mangroves', 'Surf & beaches', 'Bayous & coastal marsh', 'Piers, jetties & bridges', 'Rocky shores & kelp'],
    'offshore': ['Offshore', 'Reef & bottom'],
    'ice': ['Ice fishing'],
}


def install(pages, root, trips, data, habitats, articles):
    by_path = {t.get('canonicalPath', '/trips/'+t['id']+'/'): t for t in trips}
    by_path.update({'/environments/'+h['id']+'/': h for h in habitats})
    by_path.update({'/destinations/'+d['id']+'/': d for d in data['destinations'] if not d.get('tripProfile')})
    by_id = {t['id']: t for t in trips}
    by_id.update({d['id']: d for d in data['destinations'] if not d.get('tripProfile')})
    guide_catalog = json.loads((root/'src/guides.json').read_text())
    authored = guide_catalog['articles']
    for slug, guide in guide_catalog.get('tripTypes', {}).items():
        by_path['/trip-types/'+slug+'/'] = by_id.get(guide.get('destination'), {})
    for guide in [*articles, *authored]:
        slug = guide.get('slug', guide.get('id'))
        by_path['/guides/'+slug+'/'] = by_id.get(guide.get('destination'), {})
    index = []
    for path, page in pages.items():
        if page.get('redirectTo') or not (path in by_path or (path.startswith('/guides/') and path != '/guides/') or path.startswith('/shopping-lists/')):
            continue
        record = by_path.get(path, {})
        index.append({'title': page['title'], 'url': path, 'place': record.get('place', record.get('name', '')),
                      'country': record.get('country', ''), 'habitats': record.get('habitats', [record['name']] if path.startswith('/environments/') else []),
                      'species': record.get('fish', record.get('species', [])), 'summary': page['desc'][:600], 'season': record.get('season', '')[:600]})
        if 'id="shopping-list"' in page['body']:
            index[-1]['shoppingUrl'] = path+'#shopping-list'
    # Compact trip list for the one-tap planner in the pop-up: only real trip pages, complete pages first.
    group_of = {name: group for group, names in WATER_GROUPS.items() for name in names}
    plan = []
    for row in index:
        path = row['url']
        if not (path.startswith('/trips/') or path.startswith('/north-america/')) or not row['country']:
            continue
        groups = sorted({group_of[h] for h in row['habitats'] if h in group_of})
        if not groups:
            continue
        done = 1 if pages[path].get('indexAssessment', {}).get('eligible') else 0
        plan.append([row['title'].replace(' | Castward', ''), path, row['place'], row['country'], groups, row['species'][:4], done])
    plan.sort(key=lambda r: (-r[6], r[0]))
    plan_payload = json.dumps(plan, ensure_ascii=False, separators=(',', ':'))
    (root/'dist/assets/plan-trips.json').write_text(plan_payload)
    plan_src = '/assets/plan-trips.json?v='+hashlib.sha256(plan_payload.encode()).hexdigest()[:12]
    payload = json.dumps(index, ensure_ascii=False, separators=(',', ':')) + '\n'
    (root/'dist/assets/chat-index.json').write_text(payload)
    (root/'api/_chat-index.json').write_text(payload)
    cond_css = '<link rel="stylesheet" href="'+asset(root, 'conditions.css')+'">'
    chat_entry = '<link rel="stylesheet" href="'+asset(root, 'chat.css')+'"><script src="'+asset(root, 'tools-boot.js')+'" data-conditions-src="'+asset(root, 'conditions.js')+'" data-chat-src="'+asset(root, 'chat.js')+'" data-plan-src="'+plan_src+'" defer></script>'
    button = '<button class="chat-launch" type="button" data-chat-launch aria-haspopup="dialog" aria-controls="castward-chat">Plan with Castward</button><span class="chat-load-status" role="status"></span>'
    for path, page in pages.items():
        needs_cond = 'data-conditions' in page.get('body', '') or path in ('/tools/weather/', '/tools/tides/', '/near-me/')
        page['atlasAssets'] = page.get('atlasAssets', '') + (cond_css if needs_cond else '') + chat_entry
        page['body'] += button
