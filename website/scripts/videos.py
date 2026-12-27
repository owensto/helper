"""One video catalog feeds the library, destination sections and structured data."""
import json
from urllib.parse import urlsplit
from html import escape as E

def section(rows, origin, note="Short animated fishing stories. Find the guide behind each film."):
    cards=[];schema=[]
    for v in rows:
        slug=v['slug'];base='/media/videos/'+slug
        cards.append(f'''<article class="reel-card" id="{E(slug)}"><video controls playsinline preload="none" loading="lazy" width="720" height="1280" poster="{base}.jpg" aria-label="{E(v['title'],quote=True)}"><source data-src="{base}.mp4" type="video/mp4"><track kind="captions" src="{base}.vtt" srclang="en" label="English" default></video><h3>{E(v['title'])}</h3><p>{E(v['caption'])}</p><a href="{E(v['page_url'],quote=True)}">See the trip guide ↗</a><noscript><p><a href="{base}.mp4">Play this film</a></p></noscript></article>''')
        if origin:
            schema.append({'@context':'https://schema.org','@type':'VideoObject','name':v['title'],'description':v['caption'],'thumbnailUrl':origin+base+'.jpg','contentUrl':origin+base+'.mp4','embedUrl':origin+'/videos/#'+slug,'uploadDate':v['upload_date'],'duration':'PT16S','inLanguage':'en','isFamilyFriendly':True})
    return '<section class="wrap section watch-section" data-seo-skip aria-label="Watch"><div class="section-head"><div><span class="eyebrow">ON THE WATER</span><h2>Watch</h2><p>' + E(note) + '</p></div><a href="/videos/">All films ↗</a></div><div class="reel-grid">'+''.join(cards)+'</div></section><script type="application/ld+json">'+json.dumps(schema).replace('</','<\\/')+'</script><script src="/assets/videos.js" defer></script>'

import re

def _paragraphs(body):
    # One description paragraph is long: give the sources and the caveats their own lines.
    out=[]
    for p in body:
        parts=re.split(r'\s+(?=(?:Sources?|Caveats?):\s)',p)
        out+=[x.strip() for x in parts if x.strip()]
    return out

def _label(page):
    # Species pages are added later in the build, so the label comes from the path. The static test checks every link.
    fixed={'/species/':'Fish species and local names','/trip-types/':'Fishing trip styles','/trip-types/ice-fishing/':'Ice fishing trips','/glossary/':'World fishing glossary','/guides/fishing-gear-you-already-own/':'Fishing gear you already own','/guides/first-offshore-fishing-charter-checklist/':'First offshore charter checklist'}
    if page in fixed:return fixed[page]
    name=' '.join(w.capitalize() if w in ('atlantic','pacific') else w for w in page.strip('/').split('/')[-1].split('-'))
    return ('More on '+name) if page.startswith('/species/') else name.capitalize()

def shorts_hub(rows, pages, origin):
    """The most watched Shorts: the cover, the sourced facts of each one and the page that goes deeper."""
    cards=[];schema=[]
    for n,v in enumerate(rows):
        vid=E(v['id'],quote=True);watch='https://www.youtube.com/shorts/'+vid
        page=v['page'];label=_label(page)
        text=''.join(('<p class="short-note">' if re.match(r'(Sources?|Caveats?):',p) else '<p>')+E(p)+'</p>' for p in _paragraphs(v['body']))
        cards.append(f'''<article class="short-fact" id="s-{vid}"><a class="short-cover" href="{watch}" rel="noopener" aria-label="Watch on YouTube: {E(v['title'],quote=True)}"><img src="/media/shorts/{vid}.jpg" alt="" width="360" height="640" loading="{'eager' if n<2 else 'lazy'}" decoding="async"><span>▶ Watch · {v['seconds']} s</span></a><div class="short-text"><h2>{E(v['title'])}</h2>{text}<p class="short-next"><a class="btn" href="{E(page,quote=True)}">{E(label)} ↗</a><a class="link" href="{watch}" rel="noopener">Watch on YouTube ↗</a></p></div></article>''')
        if origin:
            schema.append({'@context':'https://schema.org','@type':'VideoObject','name':v['title'],'description':' '.join(v['body'])[:480],'thumbnailUrl':origin+'/media/shorts/'+v['id']+'.jpg','contentUrl':'https://www.youtube.com/shorts/'+v['id'],'embedUrl':'https://www.youtube-nocookie.com/embed/'+v['id'],'uploadDate':v['published'],'duration':'PT%dS'%v['seconds'],'inLanguage':'en','isFamilyFriendly':True})
    return '<section class="wrap section shorts-facts" aria-label="The facts behind each Short">'+''.join(cards)+'</section><script type="application/ld+json">'+json.dumps(schema).replace('</','<\\/')+'</script>'

def shorts_strip(rows):
    """Home strip for visitors from the YouTube channel: four compact covers that open the facts on /videos/."""
    cards=''.join(f'''<a class="short-tile" href="/videos/#s-{E(v['id'],quote=True)}"><span class="short-thumb"><img src="/media/shorts/{E(v['id'],quote=True)}.jpg" alt="" width="360" height="640" loading="lazy" decoding="async"><span class="short-dur">{v['seconds']}s</span></span><b>{E(v['title'])}</b></a>''' for v in rows[:4])
    return '<section class="wrap section shorts-strip" data-seo-skip aria-label="As seen on YouTube"><div class="section-head"><div><span class="eyebrow">AS SEEN ON YOUTUBE</span><h2>Saw a Castward Short? Get the facts.</h2></div><a class="link" href="/videos/">All Shorts &amp; films ↗</a></div><div class="short-tiles">'+cards+'</div></section>'

def install(pages, root, origin, add):
    videos=json.loads((root/'src/videos.json').read_text())
    hub=json.loads((root/'src/shorts-hub.json').read_text())
    add('/videos/','Fishing Videos: The Facts Behind Each Short | Castward','The most watched Castward fishing Shorts with the facts and sources behind each one: goliath grouper, bone gorges, rope lures, pike, catfish and more.', '<div class="wrap page-intro"><span class="eyebrow">AS SEEN ON YOUTUBE</span><h1>The facts behind each Short.</h1><p>You saw the short version. Here is what each one is built on, with the sources, and a page to go deeper.</p><p class="short-jump"><a class="btn" href="/tools/">Open all 21 free fishing tools ↗</a><a class="link" href="/near-me/">Find a place to fish near you ↗</a><a class="link" href="https://www.youtube.com/@castwardapp" rel="noopener">Castward on YouTube ↗</a></p></div>'+shorts_hub(hub, pages, origin)+section(videos, origin))
    # Keep only the compact 4-Short strip on the home page; all 13 films live on /videos/.
    pages['/']['body']+=shorts_strip(hub)
    by_path={}
    for v in videos:by_path.setdefault(urlsplit(v['page_url']).path,[]).append(v)
    for path,rows in by_path.items():
        if path not in pages:raise ValueError('Missing video guide: '+path)
        body=pages[path]['body']
        marker='<section class="section article-section">'
        if marker in body: body=body.replace(marker,section(rows, origin)+marker,1)
        else: body=body.replace('<section class="section"',section(rows, origin)+'<section class="section"',1)
        pages[path]['body']=body

def install_shorts(pages, root):
    # Published Shorts link back to their matching pages; home-targeted Shorts live on /videos/ to keep / short and fast.
    # Multiple Shorts on any interior page are grouped into one compact collapsible section instead of stacked full sections.
    hub_ids = {v['id'] for v in json.loads((root/'src/shorts-hub.json').read_text())}
    moved_home_shorts = []
    seen_moved = set()
    transcript_file = root/'src/shorts-transcripts.json'
    transcripts = json.loads(transcript_file.read_text())['transcripts'] if transcript_file.exists() else {}
    def transcript_html(short):
        text = transcripts.get(short['id'])
        return '<details class="short-transcript"><summary>Transcript</summary><p>'+E(text)+'</p><p class="small">Source: YouTube automatic captions. They can contain small errors.</p></details>' if text else ''
    by_page = {}
    for short in json.loads((root/'src/shorts.json').read_text()):
        path=urlsplit(short['page_url']).path
        if path not in pages:raise ValueError('Missing Short guide: '+path)
        if path == '/':
            if short['id'] not in hub_ids and short['id'] not in seen_moved:
                seen_moved.add(short['id'])
                moved_home_shorts.append(short)
            continue
        if short.get('updated'):
            pages[path]['modified'] = max(pages[path].get('modified', ''), short['updated'])
        by_page.setdefault(path, []).append(short)
    for path, rows in by_page.items():
        # Deduplicate Shorts by video id while preserving order.
        unique_rows = []
        seen_ids = set()
        for s in rows:
            if s['id'] not in seen_ids:
                seen_ids.add(s['id'])
                unique_rows.append(s)
        rows = unique_rows
        schema_script = ''
        if not pages[path].get('noindex') and not pages[path].get('redirectTo') and 'class="reel-card"' not in pages[path].get('body', ''):
            vschema = []
            for s in rows:
                up = s.get('upload_date')
                if not up:
                    continue
                vid_id = s['id']
                desc = (s.get('description') or f"Watch {s['title']} — short fishing video from Castward paired with the companion angler guide.").strip()
                item = {
                    '@context': 'https://schema.org',
                    '@type': 'VideoObject',
                    'name': s['title'],
                    'description': desc[:480],
                    'thumbnailUrl': f'https://i.ytimg.com/vi/{vid_id}/hqdefault.jpg',
                    'contentUrl': f'https://www.youtube.com/shorts/{vid_id}',
                    'embedUrl': f'https://www.youtube-nocookie.com/embed/{vid_id}',
                    'uploadDate': up,
                    'inLanguage': 'en',
                    'isFamilyFriendly': True,
                    'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                }
                if transcripts.get(vid_id):
                    item['transcript'] = transcripts[vid_id]
                if s.get('seconds'):
                    item['duration'] = f"PT{int(round(float(s['seconds'])))}S"
                vschema.append(item)
            if vschema:
                payload = vschema[0] if len(vschema) == 1 else vschema
                schema_script = '<script type="application/ld+json">' + json.dumps(payload).replace('</', '<\\/') + '</script>'
        if len(rows) == 1 and not rows[0].get('collapsed'):
            s = rows[0]
            vid = E(s['id'], quote=True)
            open_attr = ' open' if s.get('featured') else ''
            pages[path]['body'] += f'''<section class="wrap section page-shorts" data-seo-skip aria-label="Watch"><div class="section-head"><div><span class="eyebrow">CASTWARD SHORT · @CASTWARDAPP</span><h2>{E(s['title'])}</h2></div><a class="link" href="/videos/">All Shorts ↗</a></div><details class="page-short-item"{open_attr}><summary>Watch this fishing technique Short</summary><div class="page-short-body"><iframe width="315" height="560" style="max-width:100%;border:0;border-radius:12px" loading="lazy" src="https://www.youtube-nocookie.com/embed/{vid}" title="{E(s['title'],quote=True)}" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe><p><a class="link" href="https://www.youtube.com/shorts/{vid}" rel="noopener">Watch on YouTube (@castwardapp) ↗</a></p>{transcript_html(s)}</div></details></section>{schema_script}'''
        else:
            items = []
            for s in rows:
                vid = E(s['id'], quote=True)
                items.append(f'''<details class="page-short-item"><summary>{E(s['title'])}</summary><div class="page-short-body"><iframe width="315" height="560" style="max-width:100%;border:0" loading="lazy" src="https://www.youtube-nocookie.com/embed/{vid}" title="{E(s['title'],quote=True)}" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe><p><a class="link" href="https://www.youtube.com/shorts/{vid}" rel="noopener">Watch on YouTube ↗</a></p>{transcript_html(s)}</div></details>''')
            pages[path]['body'] += f'''<section class="wrap section page-shorts" data-seo-skip aria-label="Watch"><div class="section-head"><div><span class="eyebrow">CASTWARD SHORTS ({len(rows)})</span><h2>Watch related fishing stories</h2></div><a class="link" href="/videos/">All Shorts ↗</a></div><div class="page-shorts-grid">{''.join(items)}</div></section>{schema_script}'''
    if moved_home_shorts and '/videos/' in pages:
        items = []
        for s in moved_home_shorts:
            vid = E(s['id'], quote=True)
            title = E(s['title'])
            items.append(f'''<details class="page-short-item"><summary>{title}</summary><div class="page-short-body"><iframe width="315" height="560" style="max-width:100%;border:0" loading="lazy" src="https://www.youtube-nocookie.com/embed/{vid}" title="{E(s['title'],quote=True)}" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe><p><a class="link" href="https://www.youtube.com/shorts/{vid}" rel="noopener">Watch on YouTube ↗</a></p></div></details>''')
        pages['/videos/']['body'] += '<section class="wrap section shorts-archive" id="more-shorts" data-seo-skip aria-label="More Castward Shorts"><div class="section-head"><div><span class="eyebrow">MORE SHORTS</span><h2>More Castward Shorts</h2><p>Quick animated fishing stories from the Castward channel.</p></div><a class="link" href="https://www.youtube.com/@castwardapp" rel="noopener">YouTube channel ↗</a></div><div class="page-shorts-grid">' + ''.join(items) + '</div></section>'
