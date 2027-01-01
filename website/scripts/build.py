#!/usr/bin/env python3
"""Dependency-free static build with a standalone, offline-capable HTML preview."""
from pathlib import Path
import json, os, html, shutil, re, hashlib
ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
DATA=json.loads((ROOT/'src/data.json').read_text())
CONFIG=json.loads((ROOT/'config.json').read_text()) if (ROOT/'config.json').exists() else json.loads((ROOT/'config.example.json').read_text())
CONFIG['siteUrl']=(os.environ.get('SITE_URL') or CONFIG.get('siteUrl') or os.environ.get('URL','')).rstrip('/')
CONFIG['amazonTag']=os.environ.get('AMAZON_ASSOCIATE_TAG',CONFIG.get('amazonTag',''))
CONFIG['formsEnabled']=os.environ.get('ATLAS_FORMS_ENABLED','').lower()=='true' or CONFIG.get('formsEnabled',False)
CONFIG['buildDate']=DATA['reviewed']
# Vercel's wrapper supplies the origin and never enables Netlify-only forms.
if os.environ.get('ATLAS_HOSTING') == 'vercel':
    CONFIG['siteUrl'] = os.environ.get('SITE_URL', '').rstrip('/')
    CONFIG['formsEnabled'] = False
if CONFIG['siteUrl'] and not re.match(r'^https?://[a-zA-Z0-9.-]+(?::\d+)?$',CONFIG['siteUrl']):raise ValueError('siteUrl must be an HTTP(S) origin without a path')
if DIST.exists():shutil.rmtree(DIST)
shutil.copytree(ROOT/'public',DIST)
# Source assets take precedence over the legacy public snapshot.
shutil.copytree(ROOT/'src/assets', DIST/'assets', dirs_exist_ok=True)
E=html.escape
ASSET_VERSIONS = {name: hashlib.sha256((ROOT/'public/assets'/name).read_bytes()).hexdigest()[:12] for name in ['app.js','motion.js','motion.css','trust.js','trust.css','trip-types.css','trip-types.js','preview-cards.css','preview-cards.js','guide-rich.css','ice-packing.js']}
pages={}

def contour(kind='hero'):
    colors={'hero':('#304b35','#889c68','#baca95'),'river':('#344c3c','#74826a','#8db0a0'),'ocean':('#326d68','#88a883','#9ad4bd'),'mountain':('#5b6551','#a8ae8b','#d0d6b8')}
    bg,line,water=colors.get(kind,colors['river'])
    paths=''.join(f'<ellipse cx="{530+i*7}" cy="{310-i*5}" rx="{88+i*24}" ry="{42+i*16}" fill="none" stroke="{line}" stroke-width="1" transform="rotate(-28 560 290)"/>' for i in range(18))
    if kind=='ocean':
        shape=f'<path d="M-50 10 Q130 30 150 95 T350 170 Q370 290 550 285 T840 470 L850 -40 Z" fill="#718569"/><path d="M-40 160 Q170 130 235 235 T470 335 Q630 290 825 540" stroke="{water}" stroke-width="26" fill="none" opacity=".7"/>'
    elif kind=='mountain':
        shape=f'<path d="M-60 520 L80 250 170 390 290 130 405 315 525 170 780 480 900 660Z" fill="#73806a"/><path d="M-20 540 Q200 400 330 485 T870 400" stroke="{water}" stroke-width="13" fill="none"/>'
    else:
        shape=f'<path d="M440 -30 C700 80 180 120 400 240 S720 320 350 435 240 570 480 680" fill="none" stroke="{water}" stroke-width="30" opacity=".75"/><path d="M440 -30 C700 80 180 120 400 240 S720 320 350 435 240 570 480 680" fill="none" stroke="#edf1d0" stroke-width="2" opacity=".5"/>'
    cross=''.join(f'<path d="M{x-4} {y}h8 M{x} {y-4}v8" stroke="#e2ebd3" stroke-width=".6" opacity=".25"/>' for x in range(50,800,80) for y in range(40,600,80))
    return f'<svg viewBox="0 0 800 600" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="800" height="600" fill="{bg}"/>{shape}{paths}{cross}<circle cx="390" cy="310" r="7" fill="#e2eaa6"/><circle cx="390" cy="310" r="18" fill="none" stroke="#e2eaa6" stroke-width="1" opacity=".6"/></svg>'

def fish():
    return '<svg viewBox="0 0 140 70" fill="none" aria-hidden="true"><path d="M27 35C49 6 87 5 119 34C89 66 48 62 27 35Z" fill="#718466"/><path d="M29 35L7 14L11 37L5 58Z" fill="#718466"/><path d="M61 18L78 5L90 17 M62 52L78 65L83 53" stroke="#718466" stroke-width="4"/><path d="M98 24Q89 35 99 47" stroke="#e5ecdb" stroke-width="1.5"/><circle cx="108" cy="32" r="2" fill="#e5ecdb"/><path d="M37 34Q63 40 83 33" stroke="#e5ecdb" opacity=".4"/></svg>'

LOGO='<svg viewBox="0 0 40 40" fill="none" aria-hidden="true"><circle cx="20" cy="20" r="18" stroke="currentColor" stroke-width="1.2"/><path d="M12 24L24 12L27 27L12 24Z" fill="currentColor"/><path d="M13 13L19 17M24 24L29 29" stroke="currentColor" stroke-width="1.3"/><circle cx="20" cy="20" r="3" fill="#f7f7ef"/></svg>'
BRAND=f'<a class="brand" href="/" aria-label="Castward home">{LOGO}<span>CASTWARD<small>GO PREPARED.</small></span></a>'
HEADER=f'<a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap header-inner">{BRAND}<nav class="nav" id="site-nav" aria-label="Main navigation"><a href="/destinations/">Explore waters</a><a href="/species/">Find your fish</a><a href="/guides/">Field guides</a><a href="/for-guides/">For operators</a></nav><div class="header-action"><span class="edition">FIELD EDITION / 001</span><a class="btn small" href="/plan/">My fishing plan <span aria-hidden="true">↗</span></a><button class="mobile-menu" type="button" aria-label="Toggle navigation" aria-expanded="false" aria-controls="site-nav" data-action="menu">☰</button></div></div></header>'
FOOTER=f'<footer class="site-footer"><div class="wrap"><div class="footer-top"><div>{BRAND}<p class="footer-desc">Less research. Better decisions. More time on the water. A fishing atlas built around your next trip.</p></div><div class="footer-links"><a href="/destinations/">Explore</a><a href="/guides/">Field guides</a><a href="/for-guides/">For operators</a><a href="/launch/">Sharing kit</a><a href="/about/">About this release</a></div></div><div class="footer-bottom"><span>© 2026 Fishing Atlas · Working name · First release</span><span>3 starter destinations. Broader worldwide coverage is being built.</span><span>Illustrated maps are decorative, not navigation charts.</span></div></div></footer><div id="toast" class="toast" role="status" aria-live="polite"></div>'

def add(path,title,desc,body,kind='page',noindex=False):
    pages[path]={'title':title,'desc':desc,'body':body,'kind':kind,'noindex':noindex}

def bread(label,parent=None):
    return f'<div class="wrap breadcrumbs"><a href="/">Home</a> / '+(f'<a href="{parent[0]}">{parent[1]}</a> / ' if parent else '')+E(label)+'</div>'

def intro(eyebrow,title,desc):
    return f'<div class="wrap page-intro"><span class="eyebrow">{eyebrow}</span><h1>{title}</h1><p>{desc}</p></div>'

def terrain(d):
    return f'<div class="terrain {d["theme"]}">{contour(d["theme"])}<span class="map-label">{d["eyebrow"]}</span><span class="coordinate">{d["coordinate"]} · AREA REFERENCE</span><span class="round-arrow" aria-hidden="true">↗</span></div>'

def card(d):
    return f'<a href="/destinations/{d["id"]}/" class="dest-card" data-destination-card data-search="{E((d["name"]+" "+d["region"]+" "+" ".join(d["species"])).lower())}" data-styles="{" ".join(d["styles"])}">{terrain(d)}<h3>{d["name"]}</h3><p class="region">{d["region"]}</p><div class="species-line">'+''.join(f'<span class="pill">{s}</span>' for s in d['species'])+'</div></a>'

def species_card(s):
    return f'<a class="species-card" href="/species/{s["id"]}/"><div class="fish-icon">{fish()}</div><div><h3>{s["name"]}</h3><p>{s["tagline"]}</p></div><span class="link">Explore this fish ↗</span></a>'

def sources(ids):
    return '<div class="source-list"><span class="eyebrow">Sources &amp; coverage</span><p>Sources checked September 13, 2026. This page is not a live conditions report. Confirm trip details locally before you book.</p>'+''.join(f'<a href="{E(DATA["sources"][k]["url"],quote=True)}" target="_blank" rel="noopener noreferrer">{E(DATA["sources"][k]["label"])} ↗</a>' for k in dict.fromkeys(ids))+'</div>'

def operator(d):
    o=d['operator']
    return f'<div class="operator-card"><div><span class="eyebrow">{o["type"]}</span><h3>{o["name"]}</h3><p>{o["note"]}</p></div><a class="btn outline" href="{E(o["url"])}" target="_blank" rel="noopener noreferrer" data-outbound="operator" data-item="{d["id"]}">Visit website ↗</a></div>'

def article_card(a):
    return f'<a class="article-card" href="/guides/{a["id"]}/"><span class="eyebrow">{a["category"]} / {a["read"]} MIN READ</span><h3>{a["title"]}</h3><p>{a["desc"]}</p><span class="link">Read field guide ↗</span></a>'

ARTICLES=[
{'id':'alaska-fishing-packing-list','title':'Alaska fishing trip packing list: bring what matters.','category':'PACKING / ALASKA','destination':'yakutat','read':5,'desc':'Separate your river kit, boat-day needs and travel essentials. Start with what you own.','sections':[
('Start with your fishing days, not a shopping cart.','Write down which days involve river fishing, boat fishing and travel. Then ask your operator for the exact equipment it provides. A jacket or pair of waders already in your closet may solve the problem; the checklist should help you check suitability, not replace everything.'),
('Build a clothing system you can adjust.','For a cool-weather plan, start with a base layer, an insulating layer and a weather shell. Choose their weight against the actual forecast before departure. Keep a dry change available. The interactive list adjusts suggested clothing quantities for your trip length and laundry access; these are packing defaults, not a weather prediction.'),
('Keep wading and boat requirements separate.','Do not assume a river setup belongs on a boat, or that waders are required on every guided trip. Ask about footwear, equipment provision and safe storage. Mark an item as “Guide provides” only after the operator confirms it. Marking it owned also does not replace a fit and suitability check.'),
('Confirm tackle as a complete setup.','The rod, reel, line, leader and lure should work together for the target and technique. This first checklist deliberately leaves technical tackle as a local confirmation task. A short message with those questions is more useful than buying a generic salmon kit and hoping it matches the outing.'),
('Pack for the trip home, too.','Ask about wet-gear storage, drying access, laundry and any fish-processing or baggage arrangements relevant to your trip. Put the equipment you need first in an accessible place. Leave optional purchases until the essential decisions are complete.'),
('Turn the guide into your own checklist.','Choose your dates and duration, then change each item to “Need”, “I own it” or “Guide provides”. Tick items when packed, share the plan with your travel partner and export the text for offline use. Shopping links search for a requirement rather than promising that every result is appropriate.')],'sourceIds':[]},
{'id':'florida-keys-fishing-packing-list','title':'Florida Keys fishing packing list: flats, boats and better questions.','category':'PACKING / SALTWATER','destination':'florida-keys','read':4,'desc':'Choose your trip style before you choose your gear. A useful list for a guided saltwater day.','sections':[
('Decide what kind of day you want.','Begin with the experience: a small skiff, a larger boat, or an independent outing. Name your target and preferred technique when speaking with an operator. Avoid assuming that any trip in the same destination is interchangeable.'),
('Ask what is already onboard.','Confirm tackle, drinks, storage, shade and suitable footwear directly. Then mark the actual inclusions in your plan. Keep items as “Need” or “Confirm locally” until someone has answered the question. This avoids buying a second version of equipment included in your trip.'),
('Create a small personal day bag.','Consider a secure hat, suitable sunglasses, sun coverage, a refillable bottle and dry storage for personal items. Keep a weather layer reachable. Check the forecast before setting out rather than relying on a destination’s general reputation for warmth.'),
('Make the logistics explicit.','Save the actual meeting address, departure time, expected return and operator contact in your own trip records. Confirm whether that departure point works with your accommodation and transport. Leave the detailed boat and safety decisions to a qualified local operator.'),
('Buy only the missing requirements.','The planner separates personal equipment from technical setup decisions. Use your existing items where suitable, select the right sizes and review any retailer result carefully. No live inventory or product-fit guarantee is implied by a search link.')],'sourceIds':[]},
{'id':'montana-first-fly-fishing-trip','title':'Your first Montana fly-fishing trip: pack less, ask better questions.','category':'FIRST TRIP / FLY FISHING','destination':'bozeman','read':4,'desc':'Wade or float? Borrow or buy? Use a clear preparation plan before investing in equipment.','sections':[
('Choose the outing before the equipment.','Think about how you want to spend the day and what level of activity is comfortable for your group. Ask the operator to explain the practical difference between the trip types it offers. That conversation should shape your checklist.'),
('Borrow first when it makes sense.','For a first outing, ask whether suitable rod-and-reel equipment, waders and footwear can be provided or rented. Get sizes and availability confirmed. A borrowed setup does not prevent you from learning what you want to own later; it can help you make a more informed purchase.'),
('Prepare for the day, not the brochure.','Review the actual forecast and ask about the departure point and return time. Bring layers you can adjust, suitable eye protection, personal water and dry storage. Keep the checklist flexible until the operator has confirmed the water and method.'),
('Keep technical choices together.','Line, leader, flies and rod selection are interdependent. Ask a local guide or shop to explain the complete combination. The planner keeps these as confirmation tasks rather than auto-selecting technical equipment from incomplete information.'),
('Record what you used.','After the trip, note which equipment was useful, what you borrowed and what you wished you had brought. Keep those details with your personal plan. They are a better starting point for a future purchase than buying a full kit before your first day.')],'sourceIds':[]},
{'id':'guided-fishing-trip-questions','title':'Before you book a fishing guide, ask these questions.','category':'BOOKING / TRIP PLANNING','destination':'yakutat','read':4,'desc':'A practical inquiry template that makes trips easier to compare.','sections':[
('Describe the customer, not just the date.','Include your party size, experience, target species and preferred fishing style. Mention any important mobility, transport or equipment needs directly to the operator. A clearer request gives them a better chance to suggest an appropriate outing.'),
('Get a complete quote.','Ask for the trip duration, total price, inclusions, exclusions, payment schedule and any additional expected costs. Do not compare a basic outing with a fully provisioned package as though they are the same product.'),
('Make equipment provision specific.','“Gear included” needs detail. Ask about rods, reels, tackle, clothing, footwear, sizes and personal items. Update your shopping list only after the answers are clear.'),
('Resolve the day’s logistics.','Confirm meeting place, departure time, return time, transport, passenger limits and what happens if conditions change. Save the operator’s preferred contact method outside a platform chat, too.'),
('Use the inquiry builder.','The trip planner creates a short inquiry from your destination, dates, party size and style. Copy it, add any missing context and send it directly to an operator. This release does not send the inquiry or reserve inventory on your behalf.')],'sourceIds':[]},
{'id':'fishing-gear-you-already-own','title':'Before you buy fishing gear, check what you already own.','category':'GEAR / BUY LESS','destination':'yakutat','read':3,'desc':'A requirement-first approach to buying only what a trip actually needs.','sections':[
('Name the job an item needs to do.','Start with the requirement: keep a layer dry, carry drinking water, provide an appropriate weather shell or support the chosen fishing technique. Then inspect the equipment you own. A familiar brand name alone does not establish suitability.'),
('Keep status separate from suitability.','“I own it” is an inventory statement. Check fit, condition and compatibility separately, especially for technical or safety equipment. “Guide provides” should mean someone actually confirmed the provision, not that you assume it is standard.'),
('Shop for gaps, not a whole new identity.','Work through essentials first. Add optional equipment only when it improves a specific part of the trip. Borrowing, renting and buying locally can all belong in the plan. Keep the shopping decision tied to what remains unresolved.'),
('Keep your list after the trip.','A useful equipment list is reusable. Mark what was packed and update your ownership status when appropriate. This release stores those choices in the current browser and provides a shareable snapshot; it is not a cloud account.')],'sourceIds':[]},
{'id':'one-week-fishing-trip-checklist','title':'The one-week fishing trip checklist: from booking to the last dry sock.','category':'CHECKLIST / ONE WEEK','destination':'yakutat','read':4,'desc':'A sequence for preparing the trip without buying everything at once.','sections':[
('First: settle the fishing decisions.','Choose the destination, dates, methods and guided versus independent days. Check the practical fit for your group. List unanswered questions and resolve those that determine equipment before placing orders.'),
('Next: confirm what is supplied.','Separate personal clothing, travel items, fishing equipment and shared group gear. Confirm operator inclusions and rental arrangements. Share the list with your travel companions so assumptions become visible.'),
('Then: fill the gaps.','Choose quantities around laundry and drying access. Keep a practical dry backup. Check sizes, product variants and delivery dates for purchases. Do not let a low price substitute for suitability.'),
('Before departure: close the loop.','Review the current forecast, meeting instructions and any changed trip details. Pack by when you need an item, not just by category. Keep necessary documents and contact details available offline.'),
('Afterward: improve the next trip.','Write down what was missing and what stayed unused. A better next checklist should come from the actual experience. Save or export the plan before clearing browser data.')],'sourceIds':[]}
]

home=f'''<section class="hero"><div class="hero-visual">{contour('hero')}</div><div class="wrap"><span class="eyebrow"><i class="live-dot"></i> THE WORLD IS YOUR WATER</span><h1>Less searching.<br>More <em>fishing.</em></h1><p class="hero-desc">Find your water. Know what to bring. Build a fishing trip around you—not a hundred open tabs.</p><aside class="hero-note" aria-label="Product promise"><span class="eyebrow">A BETTER WAY TO GO</span><p>Your next trip,<br>all in one place.</p><div class="mini-check">✓ Your water &nbsp; ✓ Your gear</div><div class="mini-check">✓ Your plan &nbsp; ✓ Your people</div></aside><form class="search-box" data-form="quick-plan"><label>WHERE ARE WE GOING?<select name="destination" aria-label="Destination">{''.join(f'<option value="{d["id"]}">{d["name"]}, {d["region"].split(",")[0]}</option>' for d in DATA['destinations'])}</select></label><label>WHEN?<input type="date" name="date" aria-label="Trip start date"></label><label>HOW LONG?<select name="days" aria-label="Trip duration"><option value="3">3 days</option><option value="5">5 days</option><option value="7" selected>One week</option><option value="10">10 days</option><option value="14">Two weeks</option></select></label><button class="btn" type="submit">Build my trip <span class="arrow">↗</span></button></form><div class="hero-foot"><span>Free to plan. No account needed. Yours to share.</span><span>FIELD EDITION 001 · 3 STARTER DESTINATIONS</span></div></div></section>
<div class="strip"><div class="wrap"><span class="strip-item"><b>01</b> Discover your water</span><span class="strip-item"><b>02</b> Pack what matters</span><span class="strip-item"><b>03</b> Find local operators</span><span class="strip-item"><b>04</b> Share the adventure</span></div></div>
<section class="section"><div class="wrap"><div class="section-head"><div><span class="eyebrow">THE FIRST WATERS</span><h2>Big trips start here.</h2></div><p>Three places to start. One simple way to prepare.<br>A growing atlas, not a claim to cover every fishery yet.</p></div><div class="grid-3">{''.join(card(d) for d in DATA['destinations'])}</div></div></section>
<section class="feature-section"><div class="wrap feature-layout"><div class="feature-copy"><span class="eyebrow">PACK SMARTER. BUY LESS.</span><h2>A shopping list<br>that starts in<br>your own closet.</h2><p>Tell us where you’re going and what you already have. We’ll help separate the missing essentials from the things you can leave in the cart.</p><a class="btn" href="/plan/">Make my packing list ↗</a></div><div class="mini-plan"><div class="mini-plan-head"><div><span class="eyebrow muted">YOUR TRIP / EXAMPLE</span><h3>A week on the water</h3></div><span class="badge">PERSONALIZED</span></div><div class="mini-row"><span>✓ &nbsp; Rain jacket</span><span class="status">Already owned</span></div><div class="mini-row"><span>✓ &nbsp; Rod & reel</span><span class="status">Guide confirmed</span></div><div class="mini-row"><span>○ &nbsp; Warm base layers</span><span class="status need">Check your kit</span></div><div class="mini-row"><span>○ &nbsp; Dry storage</span><span class="status need">Shop the gap</span></div><p class="tiny muted spaced">Your real checklist starts with every provision unconfirmed.</p></div></div></section>
<section class="section"><div class="wrap"><div class="section-head"><div><span class="eyebrow">FOLLOW THE FISH</span><h2>Have a species in mind?</h2></div><a class="link" href="/species/">Explore species ↗</a></div><div class="grid-3">{''.join(species_card(s) for s in DATA['species'])}</div></div></section>
<section class="section" style="padding-top:0"><div class="wrap"><div class="section-head"><div><span class="eyebrow">FROM THE FIELD GUIDE</span><h2>Read less. Know more.</h2></div><a class="link" href="/guides/">All field guides ↗</a></div><div class="grid-3">{''.join(article_card(a) for a in ARTICLES[:3])}</div></div></section>
<div class="wrap"><section class="partner-band"><div><span class="eyebrow">FOR GUIDES & LODGES</span><h2>Your next client.<br>Already prepared.</h2><p>A shareable preparation link for your customers. Clear equipment lists. Fewer questions before the trip.</p></div><a class="btn lime" href="/for-guides/">Build a client checklist ↗</a></section></div>'''
add('/','Fishing Atlas — plan your trip, pack smarter, fish more','Create a personalized fishing-trip checklist, explore starter destination guides, find local operators, and shop only what is missing.',home,'home')

filters='<div class="filter-row"><div class="chips" aria-label="Water type filters"><button class="chip active" data-filter="all" aria-pressed="true">All waters</button><button class="chip" data-filter="river" aria-pressed="false">Rivers</button><button class="chip" data-filter="boat" aria-pressed="false">Ocean & boats</button><button class="chip" data-filter="flats" aria-pressed="false">Flats</button></div><input class="inline-search" id="destination-search" type="search" aria-label="Search destination or fish" placeholder="Search a place or fish…"></div>'
add('/destinations/','Fishing destinations — Fishing Atlas','Browse three source-reviewed starter fishing destinations and create your own trip checklist.',bread('Explore waters')+intro('EXPLORE THE ATLAS','Find your kind of water.','Choose a destination, understand the trip style, then turn the guide into your own preparation plan.')+f'<section class="section" style="padding-top:10px"><div class="wrap">{filters}<div class="grid-3" id="destination-grid">'+''.join(card(d) for d in DATA['destinations'])+'</div><p id="destination-empty" class="search-empty" hidden>No matching destination in this first release. Try another fish or view all waters.</p><div class="note spaced">Current coverage: three starter destinations in the United States. Worldwide expansion is the goal; unresearched locations are not presented as complete guides.</div></div></section>','destinations')

for d in DATA['destinations']:
    articles=[a for a in ARTICLES if a['destination']==d['id']][:2]
    body=bread(d['name'],('/destinations/','Explore waters'))+f'<div class="wrap destination-top"><div><span class="eyebrow">{d["region"]} / TRIP GUIDE</span><h1>{d["name"]}</h1><p>{d["description"]}</p><a class="btn" href="/plan/?destination={d["id"]}">Plan this trip ↗</a></div>{terrain(d)}</div><div class="wrap"><div class="facts"><div class="fact"><span>Fishing styles</span><b>{" / ".join(d["styles"])}</b></div><div class="fact"><span>Reference targets</span><b>{" · ".join(d["species"])}</b></div><div class="fact"><span>Coverage</span><b>Sources linked below</b></div></div><div class="two-col"><article class="prose"><section><h2>Start with the experience.</h2><p>{d["overview"]}</p></section><section><h2>When should you go?</h2><p>{d["season"]}</p></section><section><h2>What to sort out first.</h2><p>{d["planning"]}</p><p>Build the checklist with your dates and fishing style. Mark equipment as provided only after confirmation, and use your own suitable gear before considering another purchase.</p></section>{sources(d["sourceIds"])}</article><aside><div class="aside-box"><span class="eyebrow">YOUR TRIP, YOUR KIT</span><h3>Skip the generic packing list.</h3><p>Dates, trip length, owned gear and confirmed guide equipment—all in one editable checklist.</p><a class="btn" href="/plan/?destination={d["id"]}">Customize my list ↗</a></div><div class="note">No catch forecasts, trip prices or live operator availability are implied by this page.</div></aside></div></div><section class="section"><div class="wrap"><div class="section-head"><div><span class="eyebrow">TAKE THE NEXT STEP</span><h2>Find local help.</h2></div></div>{operator(d)}<p class="small muted spaced">Copy a tailored inquiry from your plan, then send it directly to the operator. Native booking and payment are not enabled in this release.</p></div></section><section class="section" style="padding-top:0"><div class="wrap"><div class="section-head"><h2>Prepare for this trip.</h2></div><div class="grid-2">'+''.join(article_card(a) for a in articles)+'</div></div></section>'
    if d.get('searchFacts'):
        body = body.replace('<h1>' + d['name'] + '</h1>', '<h1>' + E(d['searchTitle']) + '</h1>')
        facts = '<p class="small">Updated ' + E(d['updated']) + ' · <a href="/about/">Castward</a></p><section><h2>Which Yakutat fishing trip fits your plan?</h2><div class="field-table-scroll" role="region" tabindex="0" aria-label="Yakutat trip facts"><table><thead><tr><th>Trip choice</th><th>What to know</th></tr></thead><tbody>'
        facts += ''.join('<tr><th scope="row">' + E(k) + '</th><td>' + E(v) + '</td></tr>' for k, v in d['searchFacts']) + '</tbody></table></div></section>'
        facts += '<section><h2>What should you know before fishing Yakutat?</h2>' + ''.join('<details><summary>' + E(q) + '</summary><p>' + E(a) + '</p></details>' for q, a in d['searchFaq']) + '</section>'
        facts += '<details><summary>Sources (' + str(len(d['searchSources'])) + ')</summary><ul>' + ''.join('<li><a href="' + E(u, quote=True) + '">' + E(label) + '</a></li>' for label, u in d['searchSources']) + '</ul><p>Checked November 2026</p></details>'
        facts += '<p><a href="/species/coho-salmon/">Coho salmon</a> · <a href="/species/pacific-halibut/">Pacific halibut</a> · <a href="/fishing-licenses/us-alaska/">Alaska fishing licence</a></p>'
        body = body.replace('<article class="prose">', '<article class="prose">' + facts, 1)
        body += '<link rel="stylesheet" href="/assets/field-reference.css"><script type="application/ld+json">' + json.dumps({'@context':'https://schema.org','@graph':[{'@type':'Article','headline':d['searchTitle'],'dateModified':d['updated'],'author':{'@type':'Organization','name':'Castward','url':'https://castward.app/about/'},'citation':[u for _,u in d['searchSources']]},{'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in d['searchFaq']]}]}).replace('</','<\\/') + '</script>'
    add(f'/destinations/{d["id"]}/',d.get('searchTitle',f'{d["name"]} fishing guide & personalized packing list — Fishing Atlas'),d.get('searchDescription',d['description']),body,'destination')
    if d.get('updated'):
        pages[f'/destinations/{d["id"]}/']['modified'] = d['updated']

add('/species/','Fish species & trip planning — Fishing Atlas','Choose a fish and explore a relevant starter destination and preparation guide.',bread('Find your fish')+intro('FOLLOW THE FISH','What’s on your list?','Start with the fish. Connect it to a destination, a technique and the right questions.')+'<section class="section" style="padding-top:10px"><div class="wrap"><div class="grid-3">'+''.join(species_card(s) for s in DATA['species'])+'</div><p class="note spaced">These are three starting points, not a complete species encyclopedia or global distribution map.</p></div></section>','species')
for s in DATA['species']:
    d=next(d for d in DATA['destinations'] if d['id']==s['destination'])
    body=bread(s['name'],('/species/','Find your fish'))+intro('SPECIES / STARTER REFERENCE',s['name'],s['tagline'])+f'<section class="section" style="padding-top:0"><div class="wrap two-col"><article class="prose"><h2>Make the trip fit the target.</h2><p>{s["text"]}</p><div class="note">This is a starter reference, not a claim about live catch rates, complete global range or current fishing access.</div><div class="action-row"><a class="btn" href="/destinations/{d["id"]}/">Explore {d["name"]} ↗</a><a class="btn outline" href="/plan/?destination={d["id"]}">Build a trip plan ↗</a></div><div class="spaced">{sources([s["source"]])}</div></article><aside>{card(d)}</aside></div></section>'
    add(f'/species/{s["id"]}/',f'{s["name"]} fishing trip planning — Fishing Atlas',s['tagline'],body,'species-detail')

add('/guides/','Fishing trip packing lists & practical field guides — Fishing Atlas','Read practical guides to packing, gear decisions and guided fishing trips, then create a personalized checklist.',bread('Field guides')+intro('THE FIELD GUIDE','Good trips begin here.','Practical preparation. Clear decisions. Guides that lead straight into a checklist you can use.')+'<section class="section" style="padding-top:10px"><div class="wrap"><div class="grid-3">'+''.join(article_card(a) for a in ARTICLES)+'</div></div></section>','guides')
for a in ARTICLES:
    body=bread(a['title'].split(':')[0],('/guides/','Field guides'))+intro(a['category'],a['title'],a['desc'])+f'<div class="wrap article-meta"><span>Fishing Atlas editorial draft</span><span>Published September 13, 2026</span><span>{a["read"]} minute read</span><span>Not field-tested</span></div><section class="section" style="padding-top:0"><div class="wrap two-col"><article class="prose">'+''.join(f'<section id="section-{i}"><h2>{s[0]}</h2><p>{s[1]}</p></section>' for i,s in enumerate(a['sections']))+f'<div class="note">This is an editorial preparation framework. Quantities are adjustable defaults; technical equipment and actual trip conditions still require confirmation.</div><div class="action-row"><a class="btn" href="/plan/?destination={a["destination"]}&utm_source=field-guide&utm_medium=internal&utm_campaign={a["id"]}">Make this checklist mine ↗</a></div></article><aside><div class="aside-box"><span class="eyebrow">FROM READING TO READY</span><h3>Your trip is not generic.</h3><p>Choose dates and duration. Remove owned equipment. Confirm guide provisions. Shop only the remaining requirements.</p><a class="btn" href="/plan/?destination={a["destination"]}">Customize the checklist ↗</a></div><div class="aside-box"><span class="eyebrow">KEEP EXPLORING</span><h3>Know your destination.</h3><p>Open the source-reviewed starter guide and independent operator links.</p><a class="btn outline" href="/destinations/{a["destination"]}/">Destination guide ↗</a></div></aside></div></section>'
    add(f'/guides/{a["id"]}/',a['title']+' — Fishing Atlas',a['desc'],body,'article')

planner=bread('My fishing plan')+intro('YOUR NEXT ADVENTURE','A plan that travels with you.','Choose the trip. Check your closet. Keep only the purchases and questions that matter.')+f'''<section class="section" style="padding-top:0"><div class="wrap planner-layout"><form class="panel planner-form" data-form="planner"><h3>Make it your trip.</h3><div class="form-field"><label for="plan-destination">Destination</label><select name="destination" id="plan-destination">{''.join(f'<option value="{d["id"]}">{d["name"]}</option>' for d in DATA['destinations'])}</select></div><div class="form-field"><label for="plan-date">Start date</label><input id="plan-date" name="date" type="date"></div><div class="form-row"><div class="form-field"><label for="plan-days">Days</label><input id="plan-days" name="days" type="number" min="1" max="30" value="7" required></div><div class="form-field"><label for="plan-party">Anglers</label><input id="plan-party" name="party" type="number" min="1" max="12" value="2" required></div></div><div class="form-field"><label for="plan-style">Fishing style</label><select id="plan-style" name="style"></select></div><div class="form-field"><label for="plan-laundry">Laundry available?</label><select id="plan-laundry" name="laundry"><option value="false">No / not confirmed</option><option value="true">Yes</option></select></div><button class="btn" type="submit">Update my plan ↗</button><p class="form-help">Saved on this browser. No account or cloud sync. Quantities are per angler; party size is included in your inquiry.</p><button class="btn outline small spaced" type="button" data-action="reset">Start a fresh plan</button></form><div><div id="plan-output"></div><div class="note spaced no-print">Shopping links currently open Amazon searches, not individually verified products. Compare exact variants and confirm suitability. No live prices are shown. Affiliate tracking activates only after the owner configures a valid tag.</div><section class="spaced no-print"><div class="section-head"><div><span class="eyebrow">NEXT STEP</span><h2 style="font-size:27px">Get the details confirmed.</h2></div></div><div id="plan-operator"></div><div class="panel spaced"><h3>Your operator inquiry</h3><p class="small muted">Copy this message and send it directly. Atlas does not send it or make a reservation.</p><pre class="inquiry-output" id="inquiry-text"></pre><button class="btn outline small" type="button" data-action="copy-inquiry">Copy inquiry ↗</button></div></section></div></div></section>'''
add('/plan/','Your personalized fishing trip checklist — Fishing Atlas','Create a fishing-trip checklist based on your destination, dates, duration and owned gear. Save, share, print and export it.',planner,'planner',True)

forms_note='<div class="status-note" data-forms-status>Preview: submissions are not connected. Nothing is sent from this file.</div>'
operator_page=bread('For guides & lodges')+intro('FOR THE PEOPLE WHO GET US ON THE WATER','Your clients. Better prepared.','Give every angler one place to check what to bring, what you provide and what they still need.')+'''<section class="section" style="padding-top:0"><div class="wrap launch-grid"><div class="panel"><span class="eyebrow">TRY IT WITHOUT AN ACCOUNT</span><h3 class="spaced">A preparation link for your clients.</h3><p>Open the planner, choose a destination, then mark the equipment you have confirmed you provide. Share the plan snapshot with a customer. They can add their own equipment and make their own copy.</p><p>The checklist belongs to the trip. It does not replace your booking process, charge you a commission, or claim to have your availability.</p><a class="btn" href="/plan/">Create a client checklist ↗</a><div class="note spaced">This first release supports three starter destinations. Shared snapshots are not live-synced. Re-share if your inclusions change.</div></div><div class="panel"><span class="eyebrow">HELP SHAPE THE NEXT RELEASE</span><h3 class="spaced">Join the operator pilot.</h3>'''+forms_note+'''<form name="operator-interest" data-netlify="true" netlify-honeypot="company-fax" data-form="lead" method="POST" action="/thanks/"><input type="hidden" name="form-name" value="operator-interest"><p class="hp"><label>Leave empty<input name="company-fax" tabindex="-1" autocomplete="off"></label></p><div class="form-field"><label for="operator-name">Your name</label><input id="operator-name" name="name" autocomplete="name" required maxlength="100"></div><div class="form-field"><label for="operator-email">Business email</label><input id="operator-email" name="email" type="email" autocomplete="email" required maxlength="254"></div><div class="form-field"><label for="operator-site">Operator website</label><input id="operator-site" name="website" type="url" placeholder="https://" maxlength="500"></div><div class="form-field"><label for="operator-location">Where do you operate?</label><input id="operator-location" name="destination" required maxlength="150"></div><input type="hidden" name="attribution"><button class="btn" type="submit">Register interest ↗</button><p class="privacy-text spaced">When collection is enabled, details go to the site owner for this pilot. No booking is created.</p><div class="result-message" role="status"></div></form></div></div></section>'''
add('/for-guides/','Preparation checklists for fishing guides and lodges — Fishing Atlas','Create a shareable preparation checklist for your fishing customers and register interest in the operator pilot.',operator_page,'operators')

launch=bread('Sharing kit')+intro('DISTRIBUTION, BUILT IN','Give people something useful to share.','Lead with the free checklist. Send anglers to the destination that matches their trip. Track the source—not just the clicks.')+'''<section class="section" style="padding-top:0"><div class="wrap launch-grid"><div class="panel"><span class="eyebrow">01 / YOUR TRACKABLE LINK</span><h3 class="spaced">Build a campaign link.</h3><form data-form="campaign"><div class="form-field"><label for="campaign-domain">Published site origin</label><input id="campaign-domain" name="domain" type="url" placeholder="https://your-domain.example" required></div><div class="form-field"><label for="campaign-destination">Destination</label><select id="campaign-destination" name="destination">'''+''.join(f'<option value="{d["id"]}">{d["name"]}</option>' for d in DATA['destinations'])+'''</select></div><div class="form-row"><div class="form-field"><label for="campaign-source">Source</label><input id="campaign-source" name="source" value="guide-partner" required maxlength="80"></div><div class="form-field"><label for="campaign-medium">Medium</label><select id="campaign-medium" name="medium"><option>partner</option><option>organic-social</option><option>email</option><option>paid-social</option><option>video</option></select></div></div><div class="form-field"><label for="campaign-name">Campaign</label><input id="campaign-name" name="campaign" value="free-trip-checklist" required maxlength="80"></div><button class="btn" type="submit">Generate link ↗</button></form><div id="campaign-output" class="code-output" hidden></div><button class="btn outline small" type="button" data-action="copy-campaign" hidden>Copy campaign link</button></div><div class="panel"><span class="eyebrow">02 / OPERATOR INTRODUCTION</span><h3 class="spaced">A useful first message.</h3><p>This is a draft for personal outreach—not an automated sending campaign.</p><pre class="code-output" id="outreach-copy">Hi [Name] — I’m building Fishing Atlas, a free preparation tool for fishing trips. Your clients can mark what they own, see what you provide, and get a checklist for what’s missing. Would you try a preparation link with a few clients? It can sit alongside your existing booking process. Here’s an example: [your campaign link]</pre><button class="btn outline small" data-action="copy-outreach" type="button">Copy outreach draft</button><div class="note spaced">Start with a small set of relevant operators and real feedback. No contacts have been messaged by this app.</div></div><div class="panel"><span class="eyebrow">03 / SHORT-FORM HOOKS</span><h3 class="spaced">Show the problem being solved.</h3><p><b>Hook A:</b> “You booked the fishing trip. Now what do you actually need to bring?”</p><p><b>Hook B:</b> “Before you buy new fishing gear, check what you own—and what your guide already provides.”</p><p><b>Hook C:</b> “One fishing trip. Too many tabs. Here’s a checklist that starts with your destination.”</p><p><b>Demo:</b> choose the trip → mark owned gear → confirm guide equipment → share the remaining list.</p><p><b>Call to action:</b> “Build your free trip checklist.”</p></div><div class="panel"><span class="eyebrow">04 / WHAT TO MEASURE</span><h3 class="spaced">Useful plans before vanity traffic.</h3><p>The code emits page views, plan updates, checklist changes, share actions, shopping clicks, operator clicks and form results. UTM attribution is retained on this browser.</p><p><b>This release:</b> Google Analytics records supported events only after analytics consent. We do not keep a local analytics log.</p><button class="btn outline small" data-action="export-events" type="button">Export this browser’s events</button><div class="note spaced">Start with operators and personal trip content. Test paid acquisition only after measuring an actual monetized action—not merely checklist clicks.</div></div></div></section>'''
add('/launch/','Fishing Atlas sharing and distribution kit','Generate campaign links, copy operator outreach and test a destination-led distribution flow.',launch,'launch',True)

about=bread('About this release')+intro('FIELD EDITION / 001','Built to help you go prepared.','A working first version—not a finished global marketplace.')+'''<section class="section" style="padding-top:0"><div class="wrap narrow prose"><section><h2>What works today.</h2><p>Three starter destinations, three species references, six original preparation articles, personalized gear-status tracking, per-angler quantities, local browser saving, shareable snapshots, printable checklists, text exports, independent operator links, an inquiry builder and campaign-link tools.</p></section><section><h2>What is not connected.</h2><p>There is no live booking inventory, native checkout, escrow, cloud account, automated email delivery, central analytics collector or scheduled editorial update service in this release. Forms only send when the site owner enables and verifies hosted collection. Retailer links are searches, not vetted individual products.</p></section><section><h2>How information is presented.</h2><p>Destination and species pages link their reference sources. The preparation guides contain editorial suggestions, not field-tested endorsements. No operator is portrayed as a partner unless an agreement is actually established. Decorative map art is illustrative, not a navigational resource.</p></section><section><h2>Your saved plans.</h2><p>Plans are stored on this browser. Shared links contain a snapshot of trip inputs and gear statuses, not an email or account profile. Anyone with that link can read its contents. Editing one copy does not change other people’s copies. Clearing browser storage removes the local plan.</p></section><section><h2>Shopping and monetization.</h2><p>Amazon shopping links are untagged until the owner supplies an Associates tag. Where tagged links are enabled, qualifying purchases may earn a commission for Atlas. Product choice, price, stock and compatibility should be checked on the retailer’s page.</p></section><section><h2>A global product, starting with real depth.</h2><p>The structure supports more locations, species and guide content without rebuilding the planner. Expansion should add reliable guidance, useful shopping requirements and responsive operators, not pretend that a database entry is a complete fishing guide.</p></section></div></section>'''
add('/about/','About the first release — Fishing Atlas','What is working, what is not connected, and how your plans and shopping links work.',about,'about')
add('/thanks/','Request received — Fishing Atlas','Your submitted form status.',intro('YOUR REQUEST','Submission received.','Your form has reached the hosted collection endpoint. This is not a confirmed booking or a promise of a response time.')+'<div class="wrap section"><a class="btn" href="/plan/">Back to my trip ↗</a></div>','thanks',True)
add('/404/','Page not found — Fishing Atlas','Find your way back to Fishing Atlas.',intro('OFF THE CHART','This water isn’t mapped yet.','The page could not be found. Explore the starter destinations or return to your plan.')+'<div class="wrap section"><a class="btn" href="/">Back to the atlas ↗</a></div>','not-found',True)

exec(compile((ROOT/'scripts/world_extension.py').read_text(),str(ROOT/'scripts/world_extension.py'),'exec'))
exec(compile((ROOT/'scripts/continental_extension.py').read_text(),str(ROOT/'scripts/continental_extension.py'),'exec'))
from species_glossary import planner_data as add_species_data
add_species_data(DATA, ROOT)
(ROOT/'src/compiled-data.json').write_text(json.dumps(DATA, ensure_ascii=False, indent=2))

(DIST/'assets/data.js').write_text('window.ATLAS_DATA='+json.dumps(DATA,ensure_ascii=False).replace('</','<\\/')+';\nwindow.ATLAS_CONFIG='+json.dumps(CONFIG,ensure_ascii=False).replace('</','<\\/')+';\n')

# Public articles load a small navigation dataset; full gear data is loaded only by the planner.
BOOT={'styleLabels':DATA['styleLabels'],'destinations':[{k:d.get(k,'mixed' if k=='climate' else '') for k in ['id','name','styles','defaultStyle','climate']} for d in DATA['destinations']],'gear':[g for g in DATA['gear'] if g.get('scope') not in ('trip','tripType')]}
BOOT['tripTypes']=[{k:t[k] for k in ['slug','name','profileIds','plannerStyle']} for t in DATA['tripTypes']]
(DIST/'assets/boot.js').write_text('window.ATLAS_DATA='+json.dumps(BOOT,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';\nwindow.ATLAS_CONFIG='+json.dumps(CONFIG,ensure_ascii=False)+';\n')

form_index='''<div hidden><form name="trip-interest" method="POST" data-netlify="true" netlify-honeypot="company-fax" action="/thanks/"><input name="company-fax"><input name="email" type="email"><input name="destination"><input name="attribution"><input name="form-name" value="trip-interest"></form></div>'''

from search_discovery import metadata as discovery_metadata, feeds as discovery_feeds

EMAIL_CAPTURE='''<section class="cw-email-capture wrap" aria-labelledby="cw-email-heading">
<div class="cw-email-card">
<div><span class="eyebrow">FREE FIELD REFERENCE</span><h2 id="cw-email-heading">Solunar Bite Forecast &amp; Knot Cheat-Sheet</h2>
<p>Keep bite windows, knot charts, and rig tips ready for your next trip.</p></div>
<form data-email-capture method="post" aria-labelledby="cw-email-heading" aria-describedby="cw-email-consent">
<fieldset disabled><legend class="sr-only">Email delivery</legend>
<label for="cw-email-address">Email address</label>
<input id="cw-email-address" name="email" type="email" autocomplete="email" inputmode="email" maxlength="254" required aria-describedby="cw-email-consent">
<div hidden aria-hidden="true"><label for="cw-email-fax">Leave this field empty</label><input id="cw-email-fax" name="company_fax" type="text" tabindex="-1" autocomplete="off"></div>
<p id="cw-email-consent">Weekly Castward bite windows, knot charts, and rig updates. Unsubscribe anytime.</p>
<button type="submit" class="btn">Email Me the Solunar Bite &amp; Rig Cheat Sheet</button>
</fieldset><p class="cw-email-status" role="status" aria-live="polite" aria-atomic="true"></p>
<noscript><p>Enable JavaScript to request the cheat sheet by email.</p></noscript>
</form></div></section>'''

def doc(path,p,preview=False):
    body_html = p.get('body', '')
    email_capture = EMAIL_CAPTURE if not preview and not p.get('redirectTo') and (path == '/' or path.startswith(('/tools/', '/guides/'))) else ''
    page_footer = email_capture + FOOTER
    needs_boot = preview or p['kind'] in ('planner', 'home', 'destinations', 'trips', 'launch', 'operators') or any(k in body_html for k in ('data-form=', 'id="trip-grid"', 'id="destination-grid"'))
    datafile='data.js' if preview or p['kind']=='planner' else 'boot.js'
    boot_scripts = f'<script src="/assets/{datafile}" defer></script><script src="/assets/engine.js" defer></script>' if needs_boot else ''
    preview_assets = (f'<link rel="stylesheet" href="/assets/preview-cards.css?v={ASSET_VERSIONS["preview-cards.css"]}"><script src="/assets/preview-cards.js?v={ASSET_VERSIONS["preview-cards.js"]}" defer></script>' if 'data-preview-media' in body_html else '')
    font_preloads = '' if 'fraunces-latin.woff2' in p.get('photoPreload', '') else '<link rel="preload" as="font" href="/assets/fonts/fraunces-latin.woff2" type="font/woff2" crossorigin>'
    font_preloads += ''.join(f'<link rel="preload" as="font" href="/assets/fonts/{f}.woff2" type="font/woff2" crossorigin>' for f in ('plus-jakarta-sans-normal-400','plus-jakarta-sans-normal-600'))  # Fonts are self-hosted in /assets/fonts/fonts.css (no render-blocking third-party CSS)
    guide_css = '<link rel="stylesheet" href="/assets/guides.css"><script src="/assets/guide-references.js" defer></script>' if p.get('guideStyle') else ''
    if p.get('richGuide') or 'class="ice-packing"' in body_html:
        guide_css += '<link rel="stylesheet" href="/assets/guide-rich.css?v='+ASSET_VERSIONS['guide-rich.css']+'">'
    if '<table' in body_html and path.startswith(('/fishing-licenses/', '/species/', '/guides/', '/trip-types/', '/tools/fishing-calendar/', '/north-america/', '/trips/', '/tides/', '/continents/', '/destinations/', '/tools/')):
        guide_css += '<script src="/assets/table-tools.js" defer></script>'
    if path in ('/tools/', '/tools/fishing-calendar/', '/play/') or path.startswith('/fishing-licenses/'):
        guide_css += '<link rel="stylesheet" href="/assets/trip-pack.css"><link rel="stylesheet" href="/assets/tackle-prep.css"><script src="/assets/tackle-prep.js" defer></script><script src="/assets/trip-compare.js" defer></script><script src="/assets/trip-pack.js" defer></script>'
    canonical_path=p.get('redirectTo',path)
    canonical_url=CONFIG['siteUrl']+canonical_path if CONFIG['siteUrl'] else ''
    canonical=f'<link rel="canonical" href="{E(canonical_url)}">' if canonical_url else ''
    hreflang_links=(''.join(f'<link rel="alternate" hreflang="{loc}" href="{E(canonical_url)}">' for loc in ('x-default','en','en-US','en-CA','en-GB','en-AU','en-NZ'))) if (canonical_url and not p['noindex']) else ''
    rss_link='<link rel="alternate" type="application/rss+xml" title="Castward Fishing Atlas RSS Feed" href="/rss.xml">' if CONFIG['siteUrl'] else ''
    if p.get('redirectTo'):canonical+=f'<meta http-equiv="refresh" content="0;url={E(p["redirectTo"],quote=True)}">'
    robots='noindex,follow' if p['noindex'] or preview or not CONFIG['siteUrl'] else 'index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1'
    schema={'@context':'https://schema.org','@type':'Article' if p['kind']=='article' else 'WebPage','name':p['title'],'description':p['desc']}
    if CONFIG['siteUrl']:schema['url']=CONFIG['siteUrl']+path
    if p['kind']=='article':schema.update({'headline':p['title'],'datePublished':p.get('published',DATA['reviewed']),'dateModified':p.get('modified',DATA['reviewed']),'author':{'@type':'Organization','name':'Castward'}})
    if p.get('citations'):
        schema['citation'] = p['citations']
    if p['kind']=='article' and p.get('ogImage'):
        schema['image'] = (CONFIG.get('siteUrl') or 'https://castward.app') + p['ogImage']
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0B253A"><title>{E(p['title'])}</title><meta name="description" content="{E(p['desc'],quote=True)}"><meta name="robots" content="{robots}">{canonical}{hreflang_links}{rss_link}{font_preloads}{p.get('photoPreload','')}<meta property="og:image" content="https://castward.app{E(p.get('ogImage', '/media/scenes/og-1200.webp'),quote=True)}"><meta property="og:image:alt" content="{E(p.get('ogImageAlt', 'A pale sandbar curves across a coastal estuary at first light.'),quote=True)}"><meta name="twitter:card" content="summary_large_image"><meta property="og:type" content="{'article' if p['kind']=='article' else 'website'}"><meta property="og:title" content="{E(p['title'],quote=True)}"><meta property="og:description" content="{E(p['desc'],quote=True)}"><meta property="og:site_name" content="Castward"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/style.css"><link rel="stylesheet" href="/assets/design.css"><link rel="stylesheet" href="/assets/fonts/fonts.css"><link rel="stylesheet" href="/assets/outdoor.css"><link rel="stylesheet" href="/assets/motion.css?v={ASSET_VERSIONS["motion.css"]}"><link rel="stylesheet" href="/assets/trip-types.css?v={ASSET_VERSIONS["trip-types.css"]}">{guide_css}{p.get("atlasAssets", "")}<script src="/assets/motion.js?v={ASSET_VERSIONS["motion.js"]}" defer></script>{preview_assets}<script src="/assets/design.js" defer></script><script type="application/ld+json">{json.dumps(schema).replace('</','<\\/')}</script>{discovery_metadata(path,p,CONFIG["siteUrl"])}{boot_scripts}<link rel="stylesheet" href="/assets/trust.css?v={ASSET_VERSIONS["trust.css"]}"><link rel="stylesheet" href="/assets/theme.css"><script src="/assets/trust.js?v={ASSET_VERSIONS["trust.js"]}" defer></script><script src="/assets/app.js?v={ASSET_VERSIONS["app.js"]}" defer></script><script src="/assets/beacon.js" defer></script></head><body data-page="{p['kind']}" data-analytics-kind="{p.get('analyticsKind',p['kind'])}">{HEADER}<main id="main">{p['body']}</main>{page_footer}{form_index}<noscript><div class="wrap note">Destination and field guides work without JavaScript. The interactive checklist requires JavaScript.</div></noscript></body></html>'''

from outdoor import install as install_outdoor
from videos import install as install_videos
install_videos(pages, ROOT, CONFIG['siteUrl'], add)
from gear_links import install as install_gear_links
install_gear_links(pages, ROOT, add, intro, bread)
HEADER, FOOTER = install_outdoor(pages, ROOT, HEADER, FOOTER, BRAND, featured, trip_card, TRIPS)

from trip_types import install as install_trip_types
install_trip_types(pages, ROOT, CONFIG['siteUrl'], add, TRIPS, TRIP_TYPES)

from guides import install as install_guides
install_guides(pages, ROOT, CONFIG['siteUrl'], add, TRIPS, trip_card, intro, bread)

from trust import install as install_trust
FOOTER = install_trust(pages, add, intro, FOOTER)
from premium_motion import install as install_premium_motion
install_premium_motion(pages, ROOT, TRIPS, featured, trip_card)
from species_glossary import install as install_species_glossary
install_species_glossary(pages, ROOT, add, TRIPS, DATA)
from videos import install_shorts
from trip_styles import install as install_trip_styles
TRIP_STYLES = install_trip_styles(pages, ROOT, CONFIG['siteUrl'], add, TRIPS, DATA['destinations'])
from interactive_atlas import install as install_atlas
install_atlas(pages, ROOT, CONFIG['siteUrl'], add, DATA, TRIPS, TRIP_STYLES)
from fishing_game import install as install_fishing_game
install_fishing_game(pages, add)
from conditions import install as install_conditions
install_conditions(pages, ROOT, add, TRIPS, DATA)
from fishing_calendar import install as install_fishing_calendar
install_fishing_calendar(pages, ROOT, add)
from fish_weight_calculator import install as install_fish_weight_calculator
install_fish_weight_calculator(pages, ROOT, add)
from fishing_knots import install as install_fishing_knots
install_fishing_knots(pages, ROOT, add)
from ice_thickness_chart import install as install_ice_thickness_chart
install_ice_thickness_chart(pages, ROOT, add)
from fishing_hook_chart import install as install_fishing_hook_chart
install_fishing_hook_chart(pages, ROOT, add)
from fishing_line_calculator import install as install_fishing_line_calculator
install_fishing_line_calculator(pages, ROOT, add)
from tackle_prep import install as install_tackle_prep
install_tackle_prep(pages)
from fishing_rod_chart import install as install_fishing_rod_chart
install_fishing_rod_chart(pages, ROOT, add)
from fishing_sinker_chart import install as install_fishing_sinker_chart
install_fishing_sinker_chart(pages, ROOT, add)
from fly_line_chart import install as install_fly_line_chart
install_fly_line_chart(pages, ROOT, add)
from fishing_line_diameter_chart import install as install_fishing_line_diameter_chart
install_fishing_line_diameter_chart(pages, ROOT, add)
from fish_water_temp_chart import install as install_fish_water_temp_chart
install_fish_water_temp_chart(pages, ROOT, add)
from fishing_drag_calculator import install as install_fishing_drag_calculator
install_fishing_drag_calculator(pages, ROOT, add)
from fish_mercury_chart import install as install_fish_mercury_chart
install_fish_mercury_chart(pages, ROOT, add)
from fish_measurement_guide import install as install_fish_measurement_guide
install_fish_measurement_guide(pages, ROOT, add)
from fish_barotrauma_guide import install as install_fish_barotrauma_guide
install_fish_barotrauma_guide(pages, ROOT, add)
from fishing_rigs_chart import install as install_fishing_rigs_chart
install_fishing_rigs_chart(pages, ROOT, add)
from fish_fillet_yield_calculator import install as install_fish_fillet_yield_calculator
install_fish_fillet_yield_calculator(pages, ROOT, add)
from barometric_pressure_chart import install as install_barometric_pressure_chart
install_barometric_pressure_chart(pages, ROOT, add)
from boat_safety_checklist import install as install_boat_safety_checklist
install_boat_safety_checklist(pages, ROOT, add)
from angler_iq_quiz import install as install_angler_iq_quiz
install_angler_iq_quiz(pages, ROOT, add)
from tide_moon_bite_predictor import install as install_tide_moon_bite_predictor
install_tide_moon_bite_predictor(pages, ROOT, add)
from free_fishing_days_2027 import install as install_free_fishing_days_2027
print('2027 license & free-day finder', install_free_fishing_days_2027(pages, ROOT, add), 'states')
from marine_timeline_hub import install as install_marine_timeline_hub, write_dataset as write_marine_timeline_dataset
_marine_timeline = install_marine_timeline_hub(pages, ROOT, add)
write_marine_timeline_dataset(DIST)
print('marine timeline hub', _marine_timeline['summary']['timeline_milestones_count'], 'milestones,', _marine_timeline['summary']['species_matrix_count'], 'species')
from tools_hub import install as install_tools_hub
print('tools hub', install_tools_hub(pages, ROOT, add))
from benchmarks_dataset import write_dataset as write_benchmarks_dataset
_benchmarks = write_benchmarks_dataset(DIST, ROOT)
print('benchmarks dataset', _benchmarks['summary']['us_states_count'], 'states,', _benchmarks['summary']['igfa_line_classes_count'], 'IGFA classes,', _benchmarks['summary']['agency_knots_count'], 'knots')
from index_policy import install as install_index_policy, write_sitemaps
install_index_policy(pages, TRIPS, CONFIG['siteUrl'], DIST)
from preview_cards import install as install_preview_cards
install_preview_cards(pages)
FOOTER = FOOTER.replace("Illustrations are not navigation charts.", "Go prepared. Leave the water better.")
from fishing_lingo import install as install_fishing_lingo
install_fishing_lingo(pages, ROOT, add, intro, bread, CONFIG['siteUrl'])
from clean_copy import install as install_clean_copy, clean_chrome
from licenses import install as install_licenses
print('licences', install_licenses(pages, ROOT, add, TRIPS))
install_shorts(pages, ROOT)
from tide_stations import install as install_tide_stations
print('tide stations', install_tide_stations(pages, ROOT, add, TRIPS))
from home_conditions import install as install_home_conditions
install_home_conditions(pages, ROOT)
from near_me import install as install_near_me
print('near-me places', install_near_me(pages, ROOT, add, DATA, TRIPS, CONFIG['amazonTag']))
install_clean_copy(pages, ROOT, CONFIG)
FOOTER = clean_chrome(FOOTER, CONFIG['amazonTag'])
HEADER = clean_chrome(HEADER, CONFIG['amazonTag'])
trip_paths = {t.get("canonicalPath", "/trips/"+t["id"]+"/") for t in TRIPS}
for path, page in pages.items():
    page["analyticsKind"] = "trip" if path in trip_paths else page["kind"]
    for field in ("title", "desc", "body"):
        page[field] = page[field].replace("Fishing Atlas", "Castward")

from search_discovery import compact_titles
compact_titles(pages, DIST)

from site_search import install as install_site_search
install_site_search(pages, ROOT, add)

from trip_chat import install as install_trip_chat
install_trip_chat(pages, ROOT, TRIPS, DATA, HABITATS, ARTICLES)

# Duplicate broad-name species pages move to the one matching species page (one URL for one search).
from species_glossary import MERGED_SPECIES
_merged = {'/species/'+g+'/': '/species/'+s+'/' for g, s in MERGED_SPECIES.items()}
_merged['/tides/new-hampshire/'] = '/tides/new-hampshire/atlantic-heights/'
for old, new in _merged.items():
    assert new in pages and not pages[new].get('redirectTo'), new
    pages[old] = dict(pages[new], title='Continue to Castward', desc='This page has moved to its species guide.', body=bread('Continue')+intro('MOVED','Continue to the current guide.','The species guide holds the names, waters and rules for this fish.')+'<section class="section"><div class="wrap"><a class="btn" href="'+E(new,quote=True)+'">Open current page ↗</a></div></section>', kind='redirect', noindex=True, redirectTo=new)
for path, p in pages.items():
    if p.get('redirectTo'): continue
    for old, new in _merged.items(): p['body'] = p['body'].replace('href="'+old+'"', 'href="'+new+'"')
_rules = dict(line.split()[:2] for line in (DIST/'_redirects').read_text().splitlines() if line.strip())
_rules.update(_merged)
_rules['/methodology/'] = '/about/#how-we-check'  # alias only: the method is a section of About, not a new page
(DIST/'_redirects').write_text(''.join(f'{old} {new} 301\n' for old, new in sorted(_rules.items())))

# Search holds (scripts/search_holds.json): thin pages with no Google impressions stay live but leave the index and sitemaps.
_holds = json.loads((ROOT/'scripts/search_holds.json').read_text())['paths']
for _path in _holds:
    assert _path in pages and not pages[_path].get('redirectTo'), _path
    pages[_path]['noindex'] = True
print('search holds', len(_holds))

from search_discovery import related_collections
related_collections(pages)

from licence_discovery import install as install_licence_discovery
install_licence_discovery(pages, ROOT, TRIPS)
from search_discovery import recovery_links
recovery_links(pages)
from index_recovery_links import install as install_index_recovery_links
print('index recovery links (hub_children, in_text, pages)', install_index_recovery_links(pages, _holds, CONFIG['siteUrl']))
from max_extras import install as install_max_extras, dedupe_schema
from tide_extras import install_links as install_tide_links
print('tide links (states, pages)', install_tide_links(pages))
print('max extras', install_max_extras(pages, ROOT, lambda name: '<script src="/assets/'+name+'?v=20261206b" defer></script>'))
from affiliate_expansion import install as install_affiliate_expansion
print('affiliate expansion', install_affiliate_expansion(pages, 'mediaatlas08-20'))
from jump_strip import install as install_jump_strip
print('quick-jump strips', install_jump_strip(pages, TRIPS))
from discovery_catalogs import install as install_discovery_catalogs
print('discovery catalogs', install_discovery_catalogs(pages, ROOT))
from tools_hub import install_context_ribbons
print('context tool ribbons', install_context_ribbons(pages, trip_paths))
from crawl_paths import install as install_crawl_paths
print('crawl paths', install_crawl_paths(pages, ROOT, TRIPS, _holds, CONFIG['siteUrl']))
from growth_sprint import install as install_growth_sprint
print('growth sprint', install_growth_sprint(pages, ROOT, DIST, _benchmarks, _holds, CONFIG['siteUrl'], 'mediaatlas08-20'))
from weak_page_upgrade import install as install_weak_page_upgrade, llms_lines
print('weak page upgrade', install_weak_page_upgrade(pages, ROOT, _holds, CONFIG['siteUrl'], 'mediaatlas08-20'))
from crawl_hygiene import install as install_crawl_hygiene, planner_controls
print('crawl hygiene', install_crawl_hygiene(pages))

def _build_full_directory_page(pages_map):
    buckets = [
        ('Interactive Fishing Tools & Calculators', lambda p: p.startswith('/tools/') and p != '/tools/'),
        ('Field & Packing Guides', lambda p: p.startswith('/guides/') and p != '/guides/'),
        ('Fish Species Profiles & ID Keys', lambda p: p.startswith('/species/') and p != '/species/'),
        ('Fishing Licences & Regulations', lambda p: p.startswith('/fishing-licenses/') and p != '/fishing-licenses/'),
        ('North America Waters & Trip Guides', lambda p: p.startswith('/north-america/') and p != '/north-america/'),
        ('Global Trip Guides & Destinations', lambda p: p.startswith(('/trips/', '/destinations/', '/countries/', '/continents/')) and p not in ('/trips/', '/destinations/', '/countries/', '/continents/')),
        ('Trip Types & Environments', lambda p: p.startswith(('/trip-types/', '/environments/')) and p not in ('/trip-types/', '/environments/')),
        ('NOAA Tide Stations', lambda p: p.startswith('/tides/') and p != '/tides/'),
        ('Fishing Near Me Locations', lambda p: p.startswith('/near-me/') and p != '/near-me/'),
    ]
    indexable = sorted(
        (path, page)
        for path, page in pages_map.items()
        if not page.get('noindex') and not page.get('redirectTo') and path not in ('/', '/directory/', '/404/')
    )
    used = set()
    sections = []
    for label, pred in buckets:
        items = [(path, page) for path, page in indexable if pred(path) and path not in used]
        for path, _ in items:
            used.add(path)
        if not items:
            continue
        links_html = ''.join(
            f'<li><a href="{E(path, quote=True)}">{E(page["title"].removesuffix(" | Castward"))}</a></li>'
            for path, page in items
        )
        sections.append(
            f'<section class="section" style="padding:24px 0;border-top:1px solid var(--line)">'
            f'<h2>{E(label)} ({len(items)})</h2>'
            f'<ul style="display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:6px 18px;list-style:none;padding:0;margin:14px 0 0;font-size:0.9rem">{links_html}</ul>'
            f'</section>'
        )
    rest = [(path, page) for path, page in indexable if path not in used]
    if rest:
        links_html = ''.join(
            f'<li><a href="{E(path, quote=True)}">{E(page["title"].removesuffix(" | Castward"))}</a></li>'
            for path, page in rest
        )
        sections.append(
            f'<section class="section" style="padding:24px 0;border-top:1px solid var(--line)">'
            f'<h2>Hubs, Glossary &amp; Reference Pages ({len(rest)})</h2>'
            f'<ul style="display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:6px 18px;list-style:none;padding:0;margin:14px 0 0;font-size:0.9rem">{links_html}</ul>'
            f'</section>'
        )
    body = (
        bread('Full site directory')
        + intro(
            'Complete site index',
            f'All {len(indexable)} Castward fishing guides, tools, species & licences',
            'Browse every published Castward fishing calculator, field guide, species profile, NOAA tide station, licence rulebook, and trip guide in one place.',
        )
        + '<div class="wrap">' + ''.join(sections) + '</div>'
    )
    add(
        '/directory/',
        'Castward Site Directory: Guides, Species, Licences & Tools',
        f'Browse all {len(indexable)} published Castward fishing guides, calculators, species ID profiles, licence rules, and NOAA tide stations in one directory.',
        body,
    )

_build_full_directory_page(pages)
# Preserve existing link labels on the atlas and directory when a document title changes.
for page in pages.values():
    if 'documentTitle' in page:
        page['title'] = page.pop('documentTitle')
from field_plates import install as install_field_plates
install_field_plates(pages, ROOT, DIST, CONFIG["siteUrl"])
(ROOT/'test-results').mkdir(exist_ok=True)
(ROOT/'test-results/affiliate-items.json').write_text(json.dumps({path: p['affiliateItems'] for path,p in pages.items() if p.get('affiliateItems')},ensure_ascii=False,indent=2))

# This requested entry URL has no existing page. Reuse the current tool through
# a noindex HTML redirect; do not create another indexable forecast or change routing config.
if '/tools/best-fishing-times/' not in pages:
    pages['/tools/best-fishing-times/'] = {
        'title': 'Continue to the Castward bite predictor',
        'desc': 'Use the existing tide and moon bite predictor.',
        'body': '<section class="wrap section"><h1>Continue to the bite predictor</h1><p><a href="/tools/tide-moon-bite-predictor/">Open the tide and moon bite predictor and email cheat sheet</a>.</p></section>',
        'kind': 'redirect', 'noindex': True,
        'redirectTo': '/tools/tide-moon-bite-predictor/',
    }

for path,p in pages.items():
    p['body']=p['body'].replace('/assets/ice-packing.js"', '/assets/ice-packing.js?v='+ASSET_VERSIONS['ice-packing.js']+'"')
    p['body']=p['body'].replace('/assets/trip-types.js\"', '/assets/trip-types.js?v='+ASSET_VERSIONS['trip-types.js']+'\"')
    target=DIST/(path.strip('/')+'/index.html' if path!='/' else 'index.html')
    markup = dedupe_schema(doc(path,p))
    if not p.get('redirectTo'):
        markup = planner_controls(markup)
    target.parent.mkdir(parents=True,exist_ok=True);target.write_text(markup)
shutil.copyfile(DIST/'404/index.html',DIST/'404.html')
(DIST/'assets/favicon.svg').write_text(LOGO.replace('currentColor','#0B253A'))
# Metadata becomes indexable only after a real canonical origin is supplied.
if CONFIG['siteUrl']:
    write_sitemaps(DIST, pages, CONFIG['siteUrl'], DATA['reviewed'])
    discovery_feeds(DIST, pages, ROOT, CONFIG['siteUrl'])
    with (DIST/'llms-full.txt').open('a') as f:
        f.write(llms_lines(CONFIG['siteUrl']))
    # Filter and tool parameter URLs are canonical alternates of their base page (GSC 2026-11-20: 564 crawled alternates,
    # 412 real pages still "Discovered - currently not indexed"). Keep the crawl on real pages.
    explicit_bots = [
        'Googlebot', 'Bingbot', 'DuckDuckBot', 'Applebot', 'YandexBot',
        'GPTBot', 'OAI-SearchBot', 'ChatGPT-User',
        'PerplexityBot', 'Perplexity-User',
        'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'anthropic-ai',
        'Google-Extended', 'Google-CloudVertexBot', 'GoogleOther',
        'Applebot-Extended', 'Meta-ExternalAgent', 'Amazonbot',
        'BraveSearch', 'YouBot', 'CCBot', 'FacebookBot', 'DuckAssistBot',
    ]
    disallows = 'Disallow: /trips/?\nDisallow: /glossary/?\nDisallow: /tools/tides/?\nDisallow: /tools/weather/?\nDisallow: /plan/?\nDisallow: /atlas/?\nDisallow: /play/?\n'
    robots_blocks = [f'User-agent: *\nAllow: /\n{disallows}'] + [f'User-agent: {bot}\nAllow: /\n{disallows}' for bot in explicit_bots]
    (DIST/'robots.txt').write_text('\n'.join(robots_blocks) + 'Sitemap: ' + CONFIG['siteUrl'] + '/sitemap.xml\n')
else:
    (DIST/'robots.txt').write_text('User-agent: *\nDisallow: /\n# Preview build: set SITE_URL to generate production canonical URLs and sitemap.\n')
# Single-file review build with all rendered pages and logic embedded. No server required.
preview=doc('/',pages['/'],True)
preview=preview.replace('<link rel="stylesheet" href="/assets/style.css"><link rel="stylesheet" href="/assets/design.css"><link rel="stylesheet" href="/assets/fonts/fonts.css"><link rel="stylesheet" href="/assets/outdoor.css"><script src="/assets/design.js" defer></script>','<style>'+re.sub(r"@import url\([^)]*\);",'',(DIST/'assets/style.css').read_text())+'</style>')
for f in ('data.js','engine.js','app.js'):preview=re.sub(r'<script src="/assets/'+re.escape(f)+r'(?:\?v=[a-f0-9]+)?" defer></script>','',preview)
preview=preview.replace('<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">','')
exports={('/downloads/'+x.name):x.read_text() for x in (DIST/'downloads').glob('*-queue.*')}
payload=json.dumps(pages,ensure_ascii=False).replace('</','<\\/')
preview=preview.replace('<body data-page="home">','<body data-page="home"><div class="preview-banner no-print">WORKING PREVIEW · Saved on this browser · No payments or form submissions are sent</div>')
preview=preview.replace('</body>','<script>window.ATLAS_PREVIEW_PAGES='+payload+';window.ATLAS_EXPORTS='+json.dumps(exports,ensure_ascii=False).replace('</','<\\/')+';window.ATLAS_PREVIEW=true;\n'+(DIST/'assets/data.js').read_text()+'\n'+(DIST/'assets/engine.js').read_text()+'\n'+(DIST/'assets/app.js').read_text().replace('</script','<\\/script')+'</script></body>')
# Hosted builds keep all generated files inside the website workspace.
preview_dir = ROOT/'test-results' if os.environ.get('ATLAS_HOSTING') == 'vercel' else ROOT.parent
preview_dir.mkdir(parents=True, exist_ok=True)
(preview_dir/'Fishing-Atlas-World-Preview.html').write_text(preview)
(DIST/'route-manifest.json').write_text(json.dumps({p:{'kind':x['kind'],'title':x['title'],'noindex':x['noindex'],'redirectTo':x.get('redirectTo')} for p,x in pages.items()},indent=2))
print(f'Built {len(pages)} pages, {len(TRIPS)} trip guides + {len(HABITATS)} environment guides + {len([p for p in pages if p.startswith("/guides/") and p != "/guides/"])} preparation articles; preview: {preview_dir / "Fishing-Atlas-World-Preview.html"}')
print('Production origin:',CONFIG['siteUrl'] or 'not configured; search indexing intentionally disabled')
