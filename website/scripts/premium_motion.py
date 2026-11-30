"""Motion markup uses the same authored catalog as the planner and trip pages."""
import json
from html import escape as E
from photography import photo

def install(pages, root, trips, featured, trip_card):
    home=pages['/']['body']
    home=home.replace('<div class="hero-shade"></div>', '<div class="hero-shade"></div><div class="hero-caustics" aria-hidden="true"></div>', 1)
    pages['/']['body']=home
    # Add factual reading aids only to known trip records, without turning candidates into verified species.
    for t in trips:
        path=t.get('canonicalPath','/trips/'+t['id']+'/');p=pages.get(path)
        if not p or p.get('redirectTo'):continue
        fish=t.get('fish') or []
        if isinstance(fish,str):fish=[fish]
        season='Documented season' if t.get('seasonWindows') else 'Season: confirm locally'
        labels=fish[:3] if t.get('contentTier')!='preparation-brief' else []
        body=p['body']
        if 'trip-reading-chips' in body:continue
        marker='<h2>When this trip makes sense.</h2>'
        season_anchor=''
        if marker in body:
            season_anchor='trip-season'
            body=body.replace(marker,'<h2 id="trip-season">When this trip makes sense.</h2>',1)
        else:
            sections=t.get('planningGuide',{}).get('sections',[])
            section=next((s for s in sections if any(word in s['title'].lower() for word in ['season','when'])),None)
            if section and 'id="'+section['id']+'"' in body:season_anchor=section['id']
        season_chip=('<a class="trip-chip" href="#'+E(season_anchor,quote=True)+'">'+season+' ↓</a>') if season_anchor else '<span class="trip-chip">'+season+'</span>'
        chips='<nav class="trip-reading-chips" aria-label="Trip reading shortcuts"><div class="wrap"><span class="chip-label">FIELD NOTES</span>'+''.join('<span class="trip-chip">'+E(x)+'</span>' for x in labels)+season_chip+'<a class="trip-chip" href="/disclaimer/">Safety ↗</a></div></nav>'
        pos=body.find('</figure>')
        if pos>=0:body=body[:pos+9]+chips+body[pos+9:]
        elif '<section class="section article-section">' in body:
            body=body.replace('<section class="section article-section">',chips+'<section class="section article-section">',1)
        else:body=chips+body
        p['body']=body
