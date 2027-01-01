"""Fishing licences: /fishing-licenses/ hub, one page per jurisdiction, and a panel on every trip.

Data: src/licenses.json (official-source research per US state, Canadian province,
Australian state, UK nation and country) and optional src/trip-permits.json
(trip-specific permits and rules beyond the general licence).
"""
import json, re
from html import escape as E
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIC_IMG_PATH = ROOT / 'src/license-images.json'
LICENSE_IMAGES = json.loads(LIC_IMG_PATH.read_text()).get('images', {}) if LIC_IMG_PATH.exists() else {}

HUB = '/fishing-licenses/'
MONTH = 'November 2026'
OFFSHORE = {'Offshore', 'Reef & bottom'}


def money(o):
    if o.get('price') is None:
        return ''
    p = o['price']
    p = int(p) if float(p).is_integer() else f'{float(p):.2f}'
    return f'{o.get("currency", "")} {p}'.strip() if o.get('currency') not in ('USD', 'CAD', 'AUD', 'NZD') else f'${p} {o["currency"]}'


def link(url, text, cls='link'):
    return f'<a class="{cls}" href="{E(url, quote=True)}" target="_blank" rel="noopener noreferrer">{E(text)}</a>'


def page_path(r):
    return f'{HUB}{r["id"]}/'


from licence_neighbours import nearby, region_label


def match(trip, by_country):
    """Pick the licence record for a trip: permits file > state/province > keyword > single country record."""
    recs = by_country.get(trip['country'], [])
    if len(recs) == 1:
        return recs[0]
    state = (trip.get('state') or '').lower()
    for r in recs:
        if state and (r.get('region') or r['name']).lower() == state:
            return r
    text = ' '.join(str(trip.get(k) or '') for k in ('place', 'title', 'id')).lower()
    for r in recs:
        name = (r.get('region') or r['name']).lower()
        if name and name in text:
            return r
    if trip['country'] == 'United Kingdom':
        scot = ('tweed', 'tay', 'spey', 'dee', 'scotland', 'highland', 'loch')
        return next((r for r in recs if r['id'] == ('gb-scotland' if any(w in text for w in scot) else 'gb-england-and-wales')), None)
    if trip['country'] == 'Australia':
        au = {'eucumbene': 'au-new-south-wales', 'jindabyne': 'au-new-south-wales', 'snowy': 'au-new-south-wales', 'cairns': 'au-queensland',
              'great barrier': 'au-queensland', 'top end': 'au-northern-territory', 'darwin': 'au-northern-territory', 'exmouth': 'au-western-australia'}
        rid = next((v for k, v in au.items() if k in text), None)
        return next((r for r in recs if r['id'] == rid), None)
    if trip['country'] == 'New Zealand':
        return next((r for r in recs if r['id'] == ('nz-taupo' if 'taupo' in text else 'nz-fish-and-game')), None)
    return None


def options_table(r, visitor_only=False):
    rows = [o for o in r.get('options', []) if not visitor_only or o.get('who') in ('non-resident', 'any', None)]
    if not rows:
        return ''
    h = '<div class="guide-table lic-table" role="region" tabindex="0" aria-label="Licence options"><table><thead><tr><th scope="col">Licence</th><th scope="col">For</th><th scope="col">Length</th><th scope="col">Price</th></tr></thead><tbody>'
    for o in rows:
        h += f'<tr><th scope="row">{E(o["name"])}</th><td>{E((o.get("who") or "any").replace("-", " "))}</td><td>{E(o.get("duration") or "")}</td><td>{E(money(o) or "See official site")}</td></tr>'
    return h + '</tbody></table></div>'


def buttons(r):
    b = ''
    if r.get('buyUrl'):
        b += link(r['buyUrl'], 'Buy a licence online ↗', 'btn')
    if r.get('authority', {}).get('url'):
        b += link(r['authority']['url'], 'Official rules ↗', 'btn btn-quiet')
    return f'<div class="lic-actions">{b}</div>' if b else ''


URL = re.compile(r'(?::\s*)?(https?://[^\s)]+?)([.,;]?)(?=\s|$)')


def linkify(text):
    out, last = '', 0
    for m in URL.finditer(text):
        out += E(text[last:m.start()]).rstrip(' :') + ' ' + link(m.group(1), 'official regulations ↗') + E(m.group(2))
        last = m.end()
    return out + E(text[last:])


def rule_list(title, items):
    items = [i for i in items or [] if i]
    return f'<h3>{E(title)}</h3><ul class="lic-rules">' + ''.join(f'<li>{linkify(i)}</li>' for i in items) + '</ul>' if items else ''


def bullets(title, items):
    items = [i for i in items or [] if i]
    return f'<h3>{E(title)}</h3><ul>' + ''.join(f'<li>{E(i)}</li>' for i in items) + '</ul>' if items else ''


def trip_panel(trip, rec, permits, federal):
    p = permits.get(trip['id'], {})
    h = '<section class="prose-block lic-panel" id="licence"><span class="eyebrow">LICENCE &amp; PERMITS</span>'
    if rec:
        h += f'<h2>Fishing licence for {E(rec["name"])}</h2><p>{E(rec["summary"])}</p>'
        visitor = sorted([o for o in rec.get('options', []) if o.get('who') in ('non-resident', 'any', None)],
                         key=lambda o: (o.get('price') is None, o.get('price') or 0))[:3]
        if visitor:
            h += '<ul class="lic-chips">' + ''.join(
                f'<li><b>{E(o.get("duration") or o["name"])}</b><span>{E(price_text(o) or o["name"])}</span></li>' for o in visitor) + '</ul>'
        if rec.get('howToBuy'):
            h += f'<p class="small">{E(rec["howToBuy"])}</p>'
        h += f'<div class="lic-actions">{buy_button(rec)}<a class="btn btn-quiet" href="{page_path(rec)}">{E(rec["name"])} licence prices and rules</a></div>'
    else:
        h += f'<h2>Fishing licence for {E(trip["country"])}</h2><p>Rules depend on the exact water. Ask your guide or the local fisheries office which licence covers this trip.</p>'
    extra = p.get('permits') or []
    if extra:
        h += '<h3>Permits for this trip</h3><ul class="lic-permits">'
        for x in extra:
            price = money(x)
            name = link(x['url'], x['name'] + ' ↗') if x.get('url') else E(x['name'])
            h += f'<li><b>{name}</b>{(" · " + E(price)) if price else ""}<br><span>{E(x.get("who") or "")}{(" " + E(x["how"])) if x.get("how") else ""}</span></li>'
        h += '</ul>'
    if p.get('rules'):
        h += rule_list('Rules for this water', p['rules'])
    if federal and set(trip.get('habitats', [])) & OFFSHORE and trip['country'] == 'United States':
        h += f'<p class="small">Fishing for tuna or billfish offshore? You may also need a federal permit. <a class="link" href="{page_path(federal)}">US federal rules</a>.</p>'
    if rec:
        h += f'<p class="small">Checked against official sources on {nice_date(rec["checked"])}.</p>'
    return h + '</section>'


MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
WATER = {'freshwater': 'Freshwater', 'saltwater': 'Saltwater', 'both': 'Fresh and salt water'}
WHO = {'non-resident': 'Visitor', 'resident': 'Resident', 'any': 'Any angler'}

STYLE = """<style>
.lic2{max-width:1040px;padding-top:8px;padding-bottom:64px}
.lic2 h1{font-size:clamp(38px,5.2vw,64px);line-height:1.02;margin:10px 0 18px}
.lic2 h2{font-size:clamp(24px,2.4vw,30px);margin:0 0 16px;display:flex;gap:12px;align-items:baseline}
.lic2 h3{font:600 12px/1.4 var(--font);letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin:0 0 10px}
.lic2 ul{margin:0;padding:0;list-style:none}
.lic-top{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:40px;align-items:start;margin:8px 0 44px}
.lic-top .lic-answer{font-size:1.15rem;line-height:1.55;margin:0;max-width:56ch}
.lic-ticket{background:var(--forest);color:#fffefa;border-radius:18px;padding:24px;display:grid;gap:14px}
.lic-ticket small{display:block;font:600 11px/1.4 var(--font);letter-spacing:.12em;text-transform:uppercase;color:#d2c5b5}
.lic-ticket strong{font:400 44px/1 var(--display);letter-spacing:-.02em;display:block;margin-top:6px}
.lic-ticket span{font-size:14px;color:#e6e2d6}
.lic-ticket .btn,.lic-step .btn{display:inline-flex;justify-content:center;align-items:center;width:100%;text-align:center;white-space:normal}
.lic-ticket .btn{background:#f5f2e9;color:#142d3a}.lic-ticket .btn:hover{background:#fff;color:#142d3a}
.lic-ticket em{font-style:normal;font-size:12px;color:#c9cdc6}
.lic-step{border-top:1px solid var(--line);padding:32px 0}
.lic-num{flex:0 0 auto;width:30px;height:30px;border-radius:50%;background:var(--lime);color:var(--ink);font:600 14px/30px var(--font);text-align:center;letter-spacing:0;transform:translateY(-3px)}
.lic-two{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.lic-box{background:var(--white);border:1px solid var(--line);border-radius:14px;padding:18px 20px}
.lic-box li{position:relative;padding-left:26px;margin:8px 0;line-height:1.45}
.lic-box li:before{position:absolute;left:0;top:0;font-weight:700}
.lic-yes li:before{content:"\\2713";color:#2f6b4f}
.lic-no li:before{content:"\\2013";color:var(--gold)}
.lic-cards+h3{margin-top:22px}
.lic-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px;margin-bottom:18px}
.lic-card{background:var(--white);border:1px solid var(--line);border-radius:14px;padding:16px 18px;display:flex;flex-direction:column;gap:4px}
.lic-card b{font:600 12px/1.3 var(--font);letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.lic-card strong{font:400 30px/1.1 var(--display);letter-spacing:-.02em}
.lic-card span{font-size:13px;line-height:1.35;color:var(--muted)}
.lic-rows li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 18px;padding:14px 0;border-bottom:1px solid var(--line)}
.lic-rows li:last-child{border-bottom:0}
.lic-rows b{font-weight:600}
.lic-rows i{font-style:normal;font-weight:600;white-space:nowrap}
.lic-rows span{grid-column:1/-1;font-size:14px;color:var(--muted);line-height:1.45}
.lic-buy{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:24px;align-items:center}
.lic-buy p{margin:0}
.lic-more details{border-top:1px solid var(--line);padding:16px 0}
.lic-more details:last-child{border-bottom:1px solid var(--line)}
.lic-more summary{cursor:pointer;font-weight:600;font-size:17px}
.lic-more p,.lic-more ol{margin:12px 0 4px;color:var(--ink)}
.lic-more ol{padding-left:20px}
.lic-more .lic-sources{margin-top:0}
.lic-hub header{margin:8px 0 28px}.lic-hub header .lic-answer{font-size:1.15rem;margin:0}.lic-hub .lic-search span{font-weight:600;margin-bottom:8px}
.lic-trips{display:flex;flex-wrap:wrap;gap:8px}
.lic-trips a,.lic-hub-list a{display:block;border:1px solid var(--line);background:var(--white);border-radius:12px;padding:10px 14px;font-size:14px;line-height:1.3;text-decoration:none}
.lic-trips a:hover,.lic-hub-list a:hover{border-color:var(--gold)}
.lic-note{font-size:13px;color:var(--muted);margin-top:14px}
.lic-hub .lic-search{max-width:560px;margin:0 0 36px}
.lic-hub .lic-search input{font-size:17px;padding:16px 18px;border-radius:14px}
.lic-hub .lic-table{overflow-x:auto}.lic-hub .lic-table table{min-width:760px}
.lic-hub .lic-group{margin:0 0 36px}
.lic-hub .lic-group h2{font-size:24px;margin-bottom:12px}
.lic-hub-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px}
.lic-hub-list b{display:block;font-weight:600}
.lic-hub-list span{font-size:12px;color:var(--muted)}
.cw-trip-strip{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px 14px;background:var(--white);border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin:0 0 24px}
.cw-trip-strip-label{font:700 12px/1.3 var(--font);letter-spacing:.08em;text-transform:uppercase;color:var(--forest,#142d3a)}
.cw-trip-strip-links{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.cw-trip-pill{display:inline-flex;align-items:center;min-height:40px;padding:6px 13px;border-radius:999px;border:1px solid var(--line);background:#f7f5ee;color:var(--ink,#142e26);font:600 13.5px/1.2 var(--font);text-decoration:none;white-space:nowrap;transition:border-color .15s,background-color .15s}
.cw-trip-pill:hover{border-color:var(--gold,#a0792b);background:#fff}
.cw-trip-pill-play{background:var(--forest,#142d3a);border-color:var(--forest,#142d3a);color:#fffefa}
.cw-trip-pill-play:hover{background:#1d4236;border-color:#1d4236;color:#fff}
@media(max-width:820px){.lic2 h1{font-size:clamp(28px,7.4vw,36px);line-height:1.08;margin:6px 0 10px}.lic-top,.lic-buy{grid-template-columns:1fr;gap:16px}.lic-top{margin:4px 0 24px}.lic-top .lic-answer{font-size:1rem;line-height:1.5}.lic-ticket{padding:18px;gap:10px}.lic-ticket strong{font-size:34px}.lic-two{grid-template-columns:1fr}.lic-cards{grid-template-columns:1fr 1fr}.lic-step{padding:24px 0}.lic-hub-list{grid-template-columns:1fr 1fr}.cw-trip-strip{padding:11px 12px}.cw-trip-strip-links{width:100%}.cw-trip-pill{flex:1 1 auto;justify-content:center;font-size:13px}}
</style>"""

TRIP_PREP_ACTION_STRIP = (
    '<nav class="cw-trip-strip" aria-label="Plan your trip and practice 3D casts">'
    '<span class="cw-trip-strip-label">Plan Your Trip &amp; Practice 3D Casts</span>'
    '<div class="cw-trip-strip-links">'
    '<a class="cw-trip-pill" href="/tools/fishing-calendar/">2027 Solunar &amp; Tide Bite Calendar</a>'
    '<a class="cw-trip-pill" href="/tools/free-fishing-days-2027/">Free Fishing Days 2027</a>'
    '<a class="cw-trip-pill cw-trip-pill-play" href="/play/">Cast &amp; Catch 5.0 3D Fishing Sim ↗</a>'
    '</div></nav>'
)

_CUR_PRICE_RE = re.compile(r'(\$|USD|CAD|AUD|EUR|GBP|NZD|R\$|₱|¥|£|€|\b[A-Z]{3}\s*\d|\d+\s*[A-Z]{3})')


def _short_money(o):
    p = o.get('price')
    if p is None:
        return ''
    num = str(int(p)) if float(p).is_integer() else f'{float(p):.2f}'
    cur = o.get('currency') or ''
    if cur == 'USD':
        return f'${num}'
    if cur in ('CAD', 'AUD', 'NZD'):
        return f'${num} {cur}'
    return f'{cur} {num}'.strip()


def _short_agency(r):
    auth = (r.get('authority') or {}).get('name') or ''
    if not auth:
        return 'official agency'
    abbr = {
        'California Department of Fish and Wildlife': 'CDFW',
        'Province of British Columbia; Fisheries and Oceans Canada for tidal waters': 'BC & DFO',
        'NOAA Fisheries and National Park Service': 'NOAA & NPS',
        'Florida Fish and Wildlife Conservation Commission': 'FWC',
        'Texas Parks and Wildlife Department': 'TPWD',
        'Alaska Department of Fish and Game': 'ADF&G',
        'Michigan Department of Natural Resources': 'MI DNR',
        'Minnesota Department of Natural Resources': 'MN DNR',
        'Government of Ontario': 'Ontario',
        'Ministry of Fisheries and Aquaculture': 'Brazil MPA',
    }
    if auth in abbr:
        return abbr[auth]
    # Keep concise agency label under 28 chars
    first = auth.split(';')[0].split('/')[0].strip()
    return first if len(first) <= 28 else 'official agency'


def _clamp_meta(text, limit=158):
    text = re.sub(r'\s+', ' ', text).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit - 1].rsplit(' ', 1)[0].rstrip(' ,;:-')
    return cut + '.'


def sharpen_license_desc(r):
    """Build a crisp <=158 char SERP meta description front-loading exact verified 2026-2027 fees,
    free-fishing-day status, and official agency link without altering titles or H1s."""
    existing = re.sub(r'\s+', ' ', (r.get('description') or '').strip())
    opts = [o for o in r.get('options', []) if o.get('price') is not None and not o.get('supplementOnly')]
    fd = r.get('freeDays') or {}
    agency = _short_agency(r)

    # Free-day clause from verified agency data
    free_clause = ''
    if fd.get('has') == 'yes':
        d27 = fd.get('dates2027') or ''
        short_d = re.sub(r'\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),\s*', '', d27)
        for full_m, abbr_m in (('January', 'Jan'), ('February', 'Feb'), ('March', 'Mar'), ('April', 'Apr'), ('June', 'Jun'), ('July', 'Jul'), ('August', 'Aug'), ('September', 'Sep'), ('October', 'Oct'), ('November', 'Nov'), ('December', 'Dec')):
            short_d = short_d.replace(full_m, abbr_m)
        short_d = short_d.replace(' and ', ' & ')
        short_d = re.sub(r',\s*2027\s*&', ' &', short_d)
        if short_d and len(short_d) <= 24:
            free_clause = f'Free days {short_d}'
        else:
            free_clause = '2027 free fishing days'
    elif fd.get('has') == 'no':
        free_clause = 'No statewide free day'

    has_cur = bool(existing and _CUR_PRICE_RE.search(existing))
    if existing and has_cur:
        # Preserve proven exact-fee descriptions untouched unless short and missing agency/free-day cue
        out = existing
        low = out.lower()
        if free_clause and 'free' not in low and len(out) + len(free_clause) + 3 <= 160:
            out = out.rstrip('.') + '. ' + free_clause + '.'
        if 'official' not in out.lower() and agency.lower() not in out.lower():
            tail = f' Official {agency} buy link.' if r.get('buyUrl') else f' Official {agency} rules.'
            if len(out) + len(tail) <= 160:
                out = out.rstrip('.') + '.' + tail
        return out if len(out) <= 162 else _clamp_meta(out, 160)

    # Build exact fee-first description for jurisdictions lacking currency figures in meta description
    if opts:
        res_opts = [o for o in opts if o.get('who') == 'resident' and o.get('price') and not NON_ADULT_OPTION_RE.search(o.get('name') or '')]
        vis_opts = [o for o in opts if o.get('who') != 'resident' and o.get('price') and not NON_ADULT_OPTION_RE.search(o.get('name') or '')]
        parts = []
        if res_opts:
            res_ann = next((o for o in res_opts if '365' in (o.get('duration') or '') or 'year' in (o.get('duration') or '').lower() or 'april' in (o.get('duration') or '').lower() or 'annual' in (o.get('name') or '').lower()), res_opts[0])
            parts.append(f'resident {_short_money(res_ann)}/yr')
        if vis_opts:
            vis_low = min(vis_opts, key=lambda o: o.get('badgePrice', o['price']))
            vis_ann = next((o for o in sorted(vis_opts, key=lambda o: o['price']) if o.get('compare') == 'annual' or '365' in (o.get('duration') or '') or 'annual' in (o.get('name') or '').lower() or 'season' in (o.get('name') or '').lower() or 'year' in (o.get('duration') or '').lower()), None)
            dur = (vis_low.get('duration') or '').lower()
            if '1 ' in dur or ('day' in dur and '2' not in dur and '3' not in dur and '7' not in dur and '8' not in dur and '10' not in dur):
                parts.append(f'1-day {_short_money(vis_low)}')
            else:
                parts.append(f'visitor from {_short_money(vis_low)}')
            if vis_ann and vis_ann is not vis_low:
                parts.append(f'visitor {_short_money(vis_ann)}/yr')
        if not parts:
            lo = min(opts, key=lambda o: o['price'])
            parts.append(f'from {_short_money(lo)}')

        fee_str = ', '.join(parts)
        buy_tail = f'official {agency} buy link' if r.get('buyUrl') else f'official {agency} rules'
        if free_clause:
            tail = f'{free_clause} & {buy_tail}.'
        else:
            tail = buy_tail[0].upper() + buy_tail[1:] + '.'
        desc = f'2026–2027 {r["name"]} fishing license fees: {fee_str}. {tail}'
        return _clamp_meta(desc, 160)

    # Non-priced or no-general-licence jurisdictions: concise front-loaded summary + official agency
    base = existing or re.sub(r'\s+', ' ', (r.get('summary') or '').strip())
    first_sent = base.split('. ')[0].rstrip('.')
    suffix = f' Official {agency} rules.' if agency.lower() not in first_sent.lower() and 'official' not in first_sent.lower() else ''
    return _clamp_meta(first_sent + '.' + suffix)


def nice_date(d):
    y, m, day = d.split('-')
    return f'{int(day)} {MONTHS[int(m) - 1]} {y}'


def price_text(o):
    if o.get('price') == 0:
        return 'Free'
    return money(o)


def cheapest(r):
    priced = [o for o in r.get('options', []) if o.get('who') != 'resident' and o.get('price') and not o.get('supplementOnly')]
    if not priced:
        return None
    # "Visitor licence from" is an adult price. A youth or senior price is used only when no adult price exists.
    priced = [o for o in priced if not NON_ADULT_OPTION_RE.search(o.get('name') or '')] or priced
    # badgePrice: the true lowest total when the agency requires a stamp with the licence.
    low = min(priced, key=lambda o: o.get('badgePrice', o['price']))
    return {**low, 'price': low['badgePrice']} if low.get('badgePrice') else low


def buy_button(r, cls='btn'):
    kind = r.get('licenceNeeded')
    if r.get('buyUrl'):
        return link(r['buyUrl'], {'no': 'Get the local permit ↗', 'local': 'Find a local permit ↗'}.get(kind, 'Buy on the official site ↗'), cls)
    if r.get('authority', {}).get('url'):
        return link(r['authority']['url'], 'Check the official rules ↗' if kind == 'no' else 'See official licence options ↗', cls)
    return ''


def option_cards(r):
    opts = r.get('options', [])
    waters = [w for w in ('freshwater', 'saltwater', 'both') if any(o.get('water') == w for o in opts)]
    groups = [(WATER[w], [o for o in opts if o.get('water') == w]) for w in waters] if len(waters) > 1 else [('', opts)]
    rest = [o for o in opts if o.get('water') not in WATER]
    if rest and len(waters) > 1:
        groups.append(('Other', rest))
    h = ''
    for label, rows in groups:
        if label:
            h += f'<h3>{E(label)}</h3>'
        h += '<ul class="lic-cards">'
        for o in sorted(rows, key=lambda o: (o.get('price') is None, o.get('price') or 0)):
            h += (f'<li class="lic-card"><b>{E(o.get("duration") or WHO.get(o.get("who"), "Licence"))}</b>'
                  f'<strong>{E(price_text(o) or "See site")}</strong><span>{E(o["name"])}</span></li>')
        h += '</ul>'
    return h


def step(n, title, inner):
    return f'<section class="lic-step"><h2><span class="lic-num">{n}</span>{E(title)}</h2>{inner}</section>'


def jurisdiction_page(r, trips, near=()):
    name = r['name']
    checked = nice_date(r['checked'])
    low = cheapest(r)
    body = STYLE + f'<div class="wrap lic-page lic2"><nav class="breadcrumbs"><a href="/">Home</a> / <a href="{HUB}">Fishing licenses</a> / {E(name)}</nav>'
    body += f'<header class="lic-top"><div><span class="eyebrow">FISHING LICENCE · {E(r["country"].upper())}</span><h1>{E(r.get("h1", name + " fishing licence"))}</h1><p class="lic-answer">{E(r["summary"])}</p></div>'
    kind = r.get('licenceNeeded')
    if kind == 'no':
        ticket = '<div><small>General fishing licence</small><strong>Not needed</strong><span>Local permits and rules can still apply.</span></div>'
    elif kind == 'mixed':
        ticket = '<div><small>Marine or freshwater</small><strong>Choose below</strong><span>Different authorities issue these permits.</span></div>'
    elif low:
        ticket = f'<div><small>Visitor licence from</small><strong>{E(price_text(low))}</strong><span>{E(low.get("duration") or low["name"])}</span></div>'
    elif kind == 'local':
        ticket = '<div><small>Fishing permit</small><strong>Sold per water</strong><span>The owner, club or region sets the price.</span></div>'
    elif not r.get('buyUrl'):
        ticket = '<div><small>Fishing licence</small><strong>Ask locally</strong><span>No official online sale. See “Where can you get the licence?” below.</span></div>'
    else:
        ticket = f'<div><small>Official source</small><span>{E(r.get("authority", {}).get("name") or name)}</span></div>'
    body += f'<aside class="lic-ticket">{ticket}{buy_button(r)}<em>Checked against official sources on {checked}.</em></aside></header>' + TRIP_PREP_ACTION_STRIP
    pic = LICENSE_IMAGES.get(r['id'])
    if pic:
        srcset = ', '.join(f'{url} {w}w' for url, w in pic['srcset'])
        body += (
            '<style>.lic-hero{margin:0 0 28px;border-radius:16px;overflow:hidden;border:1px solid var(--line);background:var(--white)}'
            '.lic-hero img{display:block;width:100%;height:auto;max-height:360px;object-fit:cover}'
            '@media(max-width:820px){.lic-hero img{max-height:220px}}</style>'
            f'<figure class="lic-hero"><img src="{E(pic["src"], quote=True)}" '
            f'srcset="{E(srcset, quote=True)}" sizes="(max-width:820px) calc(100vw - 32px), 960px" '
            f'width="{pic["width"]}" height="{pic["height"]}" alt="{E(pic["alt"], quote=True)}" '
            f'fetchpriority="high" decoding="async"></figure>'
        )
    if r.get('tripPlanning'):
        plan = r['tripPlanning']
        body += '<style>.lic-plan table{width:100%;border-collapse:collapse}.lic-plan th,.lic-plan td{text-align:left;vertical-align:top;padding:12px;border-bottom:1px solid var(--line)}.lic-plan thead{background:var(--white)}.lic-checklist{list-style:none;padding:0}.lic-checklist label{display:flex;align-items:flex-start;gap:12px;margin:16px 0}.lic-checklist input{width:18px;height:18px;flex:0 0 18px;margin:4px 0 0}.lic-checklist input:checked+span{text-decoration:line-through}@media(max-width:640px){.lic-plan thead{display:none}.lic-plan table,.lic-plan tbody,.lic-plan tr,.lic-plan th,.lic-plan td{display:block}.lic-plan tr{padding:12px 0;border-bottom:1px solid var(--line)}.lic-plan th,.lic-plan td{padding:4px 0;border:0}}</style>'
        body += f'<p class="small">Updated {nice_date(r["contentModified"])} · By <a href="/about/">Castward</a></p>'
        body += '<section class="lic-step lic-plan"><h2>Which permit fits your trip?</h2><div class="guide-table lic-table" role="region" tabindex="0" aria-label="Choose a fishing permit"><table><thead><tr><th scope="col">Your trip</th><th scope="col">Permit and limit</th><th scope="col">Official source</th></tr></thead><tbody>'
        for row in plan['rows']:
            body += f'<tr><th scope="row">{E(row["trip"])}</th><td>{E(row["permit"])}</td><td>{link(row["source"], row["authority"]) if row.get("source") else E(row["authority"])}<br><small>Checked {nice_date(row["checked"])}</small></td></tr>'
        body += '</tbody></table></div></section><section class="lic-step"><h2>What should you check before you leave?</h2><ul class="lic-checklist">'
        for item in plan['checklist']:
            body += f'<li><label><input type="checkbox"><span>{E(item)}</span></label></li>'
        body += '</ul><p>This checklist uses the permit sources in the table. Tick each item as you prepare your trip.</p></section>'
    n = 1
    need, exempt = [i for i in r.get('whoNeedsOne') or [] if i], [i for i in r.get('exemptions') or [] if i]
    if need or exempt:
        inner = '<div class="lic-two">'
        if need:
            inner += '<div class="lic-box lic-yes"><h3>You need a licence</h3><ul>' + ''.join(f'<li>{E(i)}</li>' for i in need) + '</ul></div>'
        if exempt:
            inner += '<div class="lic-box lic-no"><h3>You do not need one</h3><ul>' + ''.join(f'<li>{E(i)}</li>' for i in exempt) + '</ul></div>'
        body += step(n, f'Who needs a fishing licence in {name}?', inner + '</div>')
        n += 1
    if r.get('options'):
        cmp_link = f' <a class="link" href="{HUB}non-resident-prices/">Compare trip prices for all 50 states</a>.' if r.get('country') == 'United States' and r['id'] != 'us-federal' else ''
        body += step(n, 'Which licence can you buy?', option_cards(r) + f'<p class="lic-note">Prices from the official source, checked {checked}.{cmp_link}</p>')
        n += 1
    for ft in r.get('feeTables') or []:
        cols = ft['columns']
        t = (f'<p>{E(ft["intro"])}</p>' if ft.get('intro') else '') + '<style>.lic-fees{overflow-x:auto}.lic-fees table{width:100%;min-width:640px;border-collapse:collapse}.lic-fees th,.lic-fees td{text-align:left;vertical-align:top;padding:10px 12px;border-bottom:1px solid var(--line)}.lic-fees thead th{font-size:13px}</style>'
        t += f'<div class="guide-table lic-fees" role="region" tabindex="0" aria-label="{E(ft["title"])}"><table><thead><tr>' + ''.join(f'<th scope="col">{E(c)}</th>' for c in cols) + '</tr></thead><tbody>'
        for row in ft['rows']:
            t += f'<tr><th scope="row">{E(row[0])}</th>' + ''.join(f'<td>{E(c)}</td>' for c in row[1:]) + '</tr>'
        t += '</tbody></table></div>'
        if ft.get('note'):
            t += f'<p>{E(ft["note"])}</p>'
        t += '<p class="lic-note">Source: ' + '; '.join(link(x['url'], x['title']) for x in ft['sources']) + f'. Checked {nice_date(ft["checked"])}.</p>'
        body += step(n, ft['title'], t)
        n += 1
    if r.get('extras'):
        rows = ''.join(
            f'<li><b>{E(x["name"])}</b><i>{E(price_text(x))}</i>' + (f'<span>{E(x["when"])}</span>' if x.get('when') else '') + '</li>' for x in r['extras'])
        body += step(n, 'Do you need an extra stamp or permit?', f'<ul class="lic-rows">{rows}</ul>')
        n += 1
    how = f'<p>{E(r["howToBuy"])}</p>' if r.get('howToBuy') else f'<p>Use the official {E(name)} site.</p>'
    if r['id'] == 'us-florida':
        how = how[:-4] + ' <a class="link" href="/guides/florida-visitor-fishing-license-planner/">Check a visitor outing with the Florida license planner</a>.</p>'
    if r['id'] == 'ca-ontario':
        how = how[:-4] + ' <a class="link" href="/trip-types/ontario-fly-in-fishing/">Compare Ontario fly-in lodges and outposts, then check your baggage list</a></p>'
    if r['id'] == 'ca-british-columbia':
        how = how[:-4] + ' <a class="link" href="/trip-types/fraser-white-sturgeon/">Plan a Fraser River catch-and-release sturgeon trip</a></p>'
    body += step(n, 'What do you need instead?' if kind == 'no' else 'Where can you buy the licence?' if r.get('buyUrl') else 'Where can you get the licence?', f'<div class="lic-buy"><div>{how}</div>{buy_button(r)}</div>')
    n += 1
    rules = [i for i in r.get('keyRules') or [] if i]
    if rules:
        body += step(n, 'Rules to know before you fish', '<div class="lic-box lic-yes"><ul>' + ''.join(f'<li>{E(i)}</li>' for i in rules) + '</ul></div>')
    more = ''
    for title, key in (('Saltwater fishing', 'saltwater'), ('Fishing with a guide or charter', 'guidedTrips'),
                       ('Licence-free days', 'freeFishingDays'), ('What to confirm before the trip', 'checkOfficial')):
        if r.get(key):
            more += f'<details><summary>{title}</summary><p>{E(r[key])}</p></details>'
    if r.get('country') == 'United States' and (r.get('freeDays') or {}).get('has') == 'yes':
        more += f'<p class="lic-note">Compare {E(name)} with every other state in <a class="link" href="{FREEDAYS}">free fishing days by state</a>: 2027 dates, rules and visitor access.</p>'
    faq = [(f'Do I need a fishing licence in {name}?', r['summary'])]
    vis = [o for o in r.get('options', []) if o.get('who') in ('non-resident', 'any') and money(o)]
    if vis:
        faq.append((f'How much is a visitor fishing licence in {name}?', '; '.join(f'{o["name"]}: {money(o)}' for o in vis[:4]) + f' (checked {checked}).'))
    if r.get('howToBuy'):
        faq.append((f'Where do I buy a fishing licence in {name}?', r['howToBuy']))
    if r.get('faq'):
        faq = [(x['q'], x['a']) for x in r['faq']]
    more += ''.join('<details><summary>' + E(q) + '</summary><p>' + E(a) + '</p></details>' for q, a in faq)
    srcs = r.get('sources', [])
    more += f'<details class="lic-sources"><summary>Sources ({len(srcs)})</summary><ol>' + ''.join(
        f'<li>{link(s["url"], s.get("title") or s["url"])}</li>' for s in srcs) + '</ol><p class="small">Prices and rules change. Confirm on the official site before you fish.</p></details>'
    body += f'<section class="lic-step lic-more"><h2>Questions before your trip</h2>{more}</section>'
    if trips:
        body += f'<section class="lic-step"><h2>Trips in {E(name)}</h2><div class="lic-trips">' + ''.join(
            f'<a href="{t.get("canonicalPath", "/trips/" + t["id"] + "/")}">{E(t["title"])}</a>' for t in trips[:8]) + '</div></section>'
    if near:
        cards = ''
        for n in near:
            lo = cheapest(n)
            note = f'Visitor licence from {price_text(lo)}' if lo and price_text(lo) else 'Licence rules and where to buy'
            cards += f'<a href="{page_path(n)}"><b>{E(n["name"])} fishing licence</b><br><small>{E(note)}</small></a>'
        region = region_label(r['id'])
        head = f'Fishing licences in {E(region)}' if region else 'Nearby fishing licences'
        body += f'<section class="lic-step lic-near" id="nearby-licences"><h2>{head}</h2><p>A licence covers only its own area. If your trip crosses a border, check the next one before you fish there.</p><div class="lic-trips">{cards}</div></section>'
    body += '</div>'
    schema = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}
    body += '<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    return body


COMPARE = HUB + 'non-resident-prices/'
COMPARE_STYLE = """<style>
.lic-cmp table{width:100%;border-collapse:collapse;background:var(--white);border:1px solid var(--line);border-radius:14px;overflow:hidden;font-size:15px}
.lic-cmp th,.lic-cmp td{padding:12px 14px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
.lic-cmp th{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);white-space:nowrap}
.lic-cmp th[aria-sort]{cursor:pointer}.lic-cmp th[aria-sort]::after{content:" ↕"}.lic-cmp th[aria-sort=ascending]::after{content:" ↑"}.lic-cmp th[aria-sort=descending]::after{content:" ↓"}
.lic-cmp td b{display:block;font-size:17px}.lic-cmp td span{display:block;font-size:12px;color:var(--muted)}
.lic-cmp tr:last-child td{border-bottom:0}.lic-cmp .lic-scroll{overflow-x:auto}
.lic-cmp .lic-facts{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:0 0 28px;padding:0;list-style:none}
.lic-cmp .lic-facts li{background:var(--white);border:1px solid var(--line);border-radius:14px;padding:16px}
.lic-cmp .lic-facts b{display:block;font-size:26px}.lic-cmp .lic-facts span{font-size:13px;color:var(--muted)}
@media(max-width:820px){.lic-cmp .lic-facts{grid-template-columns:1fr}.lic-cmp th,.lic-cmp td{padding:10px}}
</style>"""


def usd(p):
    return f'${int(p)}' if float(p).is_integer() else f'${float(p):.2f}'


NON_ADULT_OPTION_RE = re.compile(
    r'\b(youth|junior|senior|student|military|disabled|veteran|child|kid|first-time|lifetime)\b',
    re.I,
)


def trip_cost(r, n):
    """Lowest adult non-resident licence cost for a trip of n days, from the record's own options.
    Returns (total, label, extra lines) or None."""
    opts = [
        o for o in r.get('options', [])
        if o.get('tripDays')
        and o.get('who', 'non-resident') != 'resident'
        and not NON_ADULT_OPTION_RE.search(o.get('name') or '')
    ]
    need = lambda kind, days=None: [x for x in r.get('extras', []) if kind in (x.get('withCompare') or []) and not (days == 1 and x.get('exemptOneDay'))]
    plus = lambda kind, days=None: sum(x['price'] for x in need(kind, days))
    cands = []
    for o in opts:
        kind = 'annual' if o['tripDays'] >= 365 else 'short'
        if o['tripDays'] >= n:
            cands.append((round(o['price'] + plus(kind, o['tripDays']), 2), o['tripDays'], o['name'], kind, o['tripDays']))
        if o.get('extraDay') is not None:
            cands.append((round(o['price'] + (n - 1) * o['extraDay'] + plus('short', n), 2), n, f'{n} days at the daily price', 'short', n))
    if not cands:
        return None
    total, _, label, kind, used_days = min(cands)
    lines = [f'Includes the required {x["name"]}, {usd(x["price"])}' for x in need(kind, used_days)]
    one = [o for o in opts if o['tripDays'] == 1 and o.get('extraDay') is None]
    if one:
        alt = round(min(o['price'] for o in one) * n + plus('short', 1), 2)
        if alt < total:
            lines.append(f'{n} one-day licences cost {usd(alt)}')
    return total, label, lines


def compare_rows(recs):
    rows = []
    for r in sorted(recs, key=lambda r: r['name']):
        if r.get('country') != 'United States' or not any(o.get('compare') for o in r.get('options', [])):
            continue
        ann = next((o for o in r['options'] if o.get('compare') == 'annual'), None)
        year = None
        if ann and ann.get('price'):
            add = [x for x in r.get('extras', []) if 'annual' in (x.get('withCompare') or [])]
            year = (round(ann['price'] + sum(x['price'] for x in add), 2), ann, add)
        rows.append({'r': r, 'd3': trip_cost(r, 3), 'd7': trip_cost(r, 7), 'year': year, 'ann': ann})
    return rows


def compare_page(recs):
    import non_resident_finder as nrf
    rows = compare_rows(recs)
    d3 = sorted((x['d3'][0], x['r']['name']) for x in rows if x['d3'])
    d7 = sorted((x['d7'][0], x['r']['name']) for x in rows if x['d7'])
    yr = sorted((x['year'][0], x['r']['name']) for x in rows if x['year'])
    med = lambda v: v[len(v) // 2][0]
    newest = max(x['r']['checked'] for x in rows)
    answer = (f'Out-of-state US fishing licenses cost {usd(d3[0][0])} ({d3[0][1]}) to {usd(d3[-1][0])} ({d3[-1][1]}) for a 3-day weekend, '
              f'{usd(d7[0][0])} ({d7[0][1]}) to {usd(d7[-1][0])} ({d7[-1][1]}) for a 7-day week, and {usd(yr[0][0])} to {usd(yr[-1][0])} '
              f'annually across {len(yr)} listed states. Median prices are {usd(med(d3))} (3-day), {usd(med(d7))} (7-day), and {usd(med(yr))} (year).')
    body = STYLE + COMPARE_STYLE + (f'<div class="wrap lic-page lic2 lic-cmp"><nav class="breadcrumbs"><a href="/">Home</a> / <a href="{HUB}">Fishing licenses</a> / Non-resident prices</nav>'
            f'<header><span class="eyebrow">FISHING TRIPS · UNITED STATES</span><h1>Non-resident fishing license cost by state</h1>'
            f'<div class="geo-answer-box" style="margin:12px 0 0;padding:14px 16px;background:#f7f4ec;border-left:4px solid #173a2f;border-radius:8px;max-width:68ch">'
            f'<p class="lic-answer" style="margin:0">{E(answer)}</p></div></header>') + TRIP_PREP_ACTION_STRIP
    pic = LICENSE_IMAGES.get('non-resident-prices')
    if pic:
        srcset = ', '.join(f'{url} {w}w' for url, w in pic['srcset'])
        body += (
            '<style>.lic-hero{margin:0 0 24px;border-radius:16px;overflow:hidden;border:1px solid var(--line);background:var(--white)}'
            '.lic-hero img{display:block;width:100%;height:auto;max-height:340px;object-fit:cover}'
            '@media(max-width:820px){.lic-hero img{max-height:210px}}</style>'
            f'<figure class="lic-hero"><img src="{E(pic["src"], quote=True)}" '
            f'srcset="{E(srcset, quote=True)}" sizes="(max-width:820px) calc(100vw - 32px), 960px" '
            f'width="{pic["width"]}" height="{pic["height"]}" alt="{E(pic["alt"], quote=True)}" '
            f'fetchpriority="high" decoding="async"></figure>'
        )
    body += ('<ul class="lic-facts">'
             f'<li><span>Weekend trip, 3 days</span><b>{usd(d3[0][0])} to {usd(d3[-1][0])}</b><span>Median {usd(med(d3))}</span></li>'
             f'<li><span>Week trip, 7 days</span><b>{usd(d7[0][0])} to {usd(d7[-1][0])}</b><span>Median {usd(med(d7))}</span></li>'
             f'<li><span>Full year</span><b>{usd(yr[0][0])} to {usd(yr[-1][0])}</b><span>Median {usd(med(yr))}, {len(yr)} states with a listed price</span></li></ul>')
    calc_widget, empty_state, calc_footer = nrf.render_calculator(rows, page_path, usd)
    body += calc_widget
    has_free = any(x['r'].get('freeDays') for x in rows)
    body += ('<div class="lic-scroll"><table data-lic-sort><thead><tr><th aria-sort="ascending">State</th><th aria-sort="none">Weekend, 3 days</th>'
             '<th aria-sort="none">Week, 7 days</th><th aria-sort="none">Full year</th>' + ('<th>Free fishing days</th>' if has_free else '') + '</tr></thead><tbody>')

    def trip_cell(t):
        if not t:
            return '<td data-v="99999"><span>See the state page</span></td>'
        return f'<td data-v="{t[0]}"><b>{usd(t[0])}</b><span>{E(t[1])}</span>' + ''.join(f'<span>{E(l)}</span>' for l in t[2]) + '</td>'

    for x in rows:
        r = x['r']
        if x['year']:
            total, o, add = x['year']
            year = (f'<td data-v="{total}"><b>{usd(total)}</b><span>{E(o["name"])} · {E(o["duration"])}</span>'
                    + ''.join(f'<span>Includes the required {E(a["name"])}, {usd(a["price"])}</span>' for a in add) + '</td>')
        elif x['ann']:
            year = f'<td data-v="99999"><span>{E(x["ann"]["name"])}: price on the official site</span></td>'
        else:
            year = '<td data-v="99999"><span>See the state page</span></td>'
        fd = ''
        if has_free:
            f = r.get('freeDays')
            if not f:
                fd = '<td><span>Not confirmed</span></td>'
            elif f['has'] == 'no':
                fd = f'<td><span>None. {link(f["source"], "Source")}</span></td>'
            else:
                when = f.get('dates2027') and f'2027: {f["dates2027"]}' or f.get('rule') or (f.get('dates2026') and f'2026: {f["dates2026"]}') or 'Yes'
                who = {'yes': 'Visitors included.', 'no': 'Residents only.'}.get(f.get('nonResidents'), '')
                if 'residents only' in f.get('notes', '').lower():
                    who = ''
                fd = f'<td>{E(when)}<span>{E(" ".join(i for i in (who, f.get("notes", "")) if i))} {link(f["source"], "Source")}</span></td>'
        exp_type = nrf.classify_expiry(x['ann'])
        d3_v = x['d3'][0] if x['d3'] else 99999
        d7_v = x['d7'][0] if x['d7'] else 99999
        yr_v = x['year'][0] if x['year'] else 99999
        body += (f'<tr data-id="{E(r["id"], quote=True)}" data-n="{E(r["name"], quote=True)}" '
                 f'data-exp="{exp_type}" data-d3="{d3_v}" data-d7="{d7_v}" data-yr="{yr_v}">'
                 f'<td data-v="{E(r["name"], quote=True)}"><a class="link" href="{page_path(r)}">{E(r["name"])}</a><span>Checked {nice_date(r["checked"])}</span></td>'
                 f'{trip_cell(x["d3"])}{trip_cell(x["d7"])}{year}{fd}</tr>')
    body += '</tbody></table></div>' + empty_state
    body += ('<section class="lic-step"><h2>How to read the table</h2><div class="lic-box lic-yes"><ul>'
             '<li>Each price is for an adult who does not live in the state.</li>'
             '<li>The trip price is the lowest-priced licence that covers all days of the trip. The name of that licence is below the price.</li>'
             '<li>Where the state requires a stamp or fee with that licence, the price includes it and the row names it.</li>'
             '<li>Stamps for one species or one water, such as trout, salmon or saltwater, are not in the price. The state page lists them.</li>'
             '<li>Most rows show the freshwater licence. Where a state sells the coastal licence as the main visitor product, the licence name shows it.</li>'
             '<li>Each row links to the state page, which has all visitor options, the rules and the official link to buy.</li></ul></div></section>')
    fixed = [x['r']['name'] for x in rows if x['ann'] and nrf.classify_expiry(x['ann']) == 'calendar']
    rolling = [x['r']['name'] for x in rows if x['ann'] and nrf.classify_expiry(x['ann']) == 'rolling']
    hol = '<section class="lic-step"><h2>Holiday and end-of-year trips</h2><div class="lic-box lic-yes"><ul>'
    if fixed:
        hol += (f'<li>In {len(fixed)} states the annual licence in this table ends on 31 December: {E(", ".join(fixed))}. '
                'For a Thanksgiving, Christmas or New Year trip there, compare the short licence first. A trip that crosses 1 January can need a licence for each year.</li>')
    if rolling:
        hol += f'<li>In {len(rolling)} states the annual licence is valid for 12 months from the date you buy it: {E(", ".join(rolling))}. A licence for a holiday trip also covers a trip next summer.</li>'
    season = []
    for x in rows:
        f = x['r'].get('freeDays') or {}
        hit = next((f[k] for k in ('dates2026', 'rule', 'dates2027') if re.search(r'thanksgiving|november|december|veterans', f.get(k) or '', re.I)), None)
        if hit:
            season.append(f'<li><b>{E(x["r"]["name"])}:</b> {E(hit)}' + (' Residents only.' if f.get('nonResidents') == 'no' else '') + f' {link(f["source"], "Source")}</li>')
    if season:
        hol += '<li>Free fishing days in November and December, from the state agencies:<ul>' + ''.join(season) + '</ul></li>'
    hol += f'<li>See <a class="link" href="{HUB}free-fishing-days/">free fishing days by state</a> for every date, rule and visitor answer.</li>'
    hol += ('<li>The other states use a licence year with a fixed end date. The full-year column shows that period for each state.</li>'
            '<li>Buy the licence online before you travel. State offices and many licence agents close on public holidays.</li>'
            f'<li>Seasons and closures change by water and by month. See the <a class="link" href="/seasons/">season notes</a> and the <a class="link" href="/trips/">trips</a> for each state.</li></ul></div></section>')
    body += hol
    low7 = [f'{n} ({usd(p)})' for p, n in d7[:5]]
    low3 = min((x for x in rows if x['d3']), key=lambda x: (x['d3'][0], x['r']['name']))
    high3 = max((x for x in rows if x['d3']), key=lambda x: (x['d3'][0], x['r']['name']))
    faq = [
        ('How much is a fishing license for an out-of-state trip?',
         f'For a 3-day trip the licence costs from {usd(d3[0][0])} ({d3[0][1]}) to {usd(d3[-1][0])} ({d3[-1][1]}), with a median of {usd(med(d3))}. For a 7-day trip it costs from {usd(d7[0][0])} to {usd(d7[-1][0])}, with a median of {usd(med(d7))}.'),
        ('Which states have the cheapest non-resident fishing license for a week?',
         f'The five lowest prices for a 7-day trip in this table are: {", ".join(low7)}.'),
        ('Which state has the most expensive non-resident annual fishing license?',
         f'{yr[-1][1]} has the highest full-year price in this table: {usd(yr[-1][0])}. {yr[0][1]} has the lowest: {usd(yr[0][0])}.'),
        ('Which state has the lowest non-resident fishing licence price for a 3-day trip?',
         f'{low3["r"]["name"]} has the lowest price in this table: {usd(low3["d3"][0])} for the {low3["d3"][1]} licence, which is the lowest-priced licence there that covers 3 days. {high3["r"]["name"]} has the highest: {usd(high3["d3"][0])} for the {high3["d3"][1]} licence. Trout, salmon and saltwater stamps are not in these prices.'),
        ('Do I need a licence for each state I fish in?',
         'Yes. Each state sells its own licence. A licence from one state is not valid in another state, except on some shared border waters. The state page shows the rule for each place.'),
        ('How can I compare out-of-state fishing license costs for two states?',
         'Use the calculator at the top of this page to select your destination state, trip length (3-day weekend, 7-day week, or full year), and an optional second state. It pulls base adult non-resident fees directly from state agency schedules and shows the exact dollar difference before species stamps.'),
    ]
    body += '<section class="lic-step lic-more"><h2>Questions</h2>' + ''.join(
        '<details><summary>' + E(q) + '</summary><p>' + E(a) + '</p></details>' for q, a in faq)
    body += '<details class="lic-sources"><summary>Sources (' + str(len(rows)) + ')</summary><ol>' + ''.join(
        f'<li>{link(x["r"]["sources"][0]["url"], x["r"]["name"] + ": " + (x["r"].get("authority", {}).get("name") or "official source"))}</li>'
        for x in rows if x['r'].get('sources')) + '</ol></details></section>'
    body += (f'<p class="small">Prices come from each state agency. The last check of a row was on {nice_date(newest)}. Prices change; confirm on the official site before you buy. '
             f'To cite this table: Castward, “Non-resident fishing license cost by state”, castward.app{COMPARE}.</p></div>')
    body += ('<script>(()=>{const t=document.querySelector("[data-lic-sort]");if(!t)return;const hs=[...t.tHead.rows[0].cells];hs.forEach((h,i)=>{if(!h.hasAttribute("aria-sort"))return;'
             'h.addEventListener("click",()=>{const up=h.getAttribute("aria-sort")!=="ascending";hs.forEach(x=>x.hasAttribute("aria-sort")&&x.setAttribute("aria-sort","none"));'
             'h.setAttribute("aria-sort",up?"ascending":"descending");const rs=[...t.tBodies[0].rows];rs.sort((a,b)=>{const x=a.cells[i].dataset.v,y=b.cells[i].dataset.v;'
             'const n=isNaN(x)||isNaN(y)?x.localeCompare(y):x-y;return up?n:-n});rs.forEach(r=>t.tBodies[0].append(r));});});})();</script>')
    body += calc_footer
    schema = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}
    body += '<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    cites = [x['r']['sources'][0]['url'] for x in rows if x['r'].get('sources')] + [x['r']['freeDays']['source'] for x in rows if x['r'].get('freeDays')]
    return body, cites, newest


FREEDAYS = HUB + 'free-fishing-days/'


def free_page(recs):
    import free_days_finder as fdf
    rows = sorted((r for r in recs if r.get('country') == 'United States' and (r.get('freeDays') or {}).get('has') == 'yes'), key=lambda r: r['name'])
    rows = fdf.apply_updates(rows)
    with27 = [r['name'] for r in rows if r['freeDays'].get('dates2027')]
    open_v = [r['name'] for r in rows if r['freeDays'].get('nonResidents') == 'yes']
    res_only = [r['name'] for r in rows if r['freeDays'].get('nonResidents') == 'no']
    newest = max(
        [r['freeDays']['checked'] for r in rows] + [x['checked'] for x in fdf.NO_STATEWIDE_FREE_DAY]
    )
    answer = (f'{len(rows)} US states hold free fishing days when you can fish public waters without a fishing license; '
              f'Alaska and Hawaii list no statewide adult free day. {len(with27)} states have published 2027 dates, '
              f'and the table lists each state’s rule and 2026 dates. {len(open_v)} states include visitors; '
              f'{len(res_only)} limit access to residents. Size and bag limits still apply.')
    controls, empty_state, finder_assets = fdf.render_finder(rows)
    body = STYLE + COMPARE_STYLE + (f'<div class="wrap lic-page lic2 lic-cmp"><nav class="breadcrumbs"><a href="/">Home</a> / <a href="{HUB}">Fishing licenses</a> / Free fishing days</nav>'
            f'<header><span class="eyebrow">FISHING TRIPS · UNITED STATES</span><h1>Free fishing days 2027 by state</h1><p class="lic-answer">{E(answer)}</p>'
            f'<p class="small">Updated {nice_date(newest)} · By <a href="/about/">Castward</a></p></header>') + TRIP_PREP_ACTION_STRIP
    pic = LICENSE_IMAGES.get('free-fishing-days')
    if pic:
        srcset = ', '.join(f'{url} {w}w' for url, w in pic['srcset'])
        body += (
            '<style>.lic-hero{margin:0 0 24px;border-radius:16px;overflow:hidden;border:1px solid var(--line);background:var(--white)}'
            '.lic-hero img{display:block;width:100%;height:auto;max-height:340px;object-fit:cover}'
            '@media(max-width:820px){.lic-hero img{max-height:210px}}</style>'
            f'<figure class="lic-hero"><img src="{E(pic["src"], quote=True)}" '
            f'srcset="{E(srcset, quote=True)}" sizes="(max-width:820px) calc(100vw - 32px), 960px" '
            f'width="{pic["width"]}" height="{pic["height"]}" alt="{E(pic["alt"], quote=True)}" '
            f'fetchpriority="high" decoding="async"></figure>'
        )
    body += ('<ul class="lic-facts">'
             f'<li><span>States with free fishing days</span><b>{len(rows)}</b><span>Plus 2 states without statewide free days</span></li>'
             f'<li><span>2027 dates published</span><b>{len(with27)}</b><span>The others publish later</span></li>'
             f'<li><span>Open to visitors</span><b>{len(open_v)}</b><span>{len(res_only)} states: residents only</span></li></ul>')
    body += controls
    body += ('<div class="lic-scroll"><table data-free><thead><tr><th>State</th><th>2027 dates</th><th>2026 dates</th><th>State rule</th><th>Visitors</th></tr></thead><tbody>')
    who = {'yes': 'Yes', 'no': 'Residents only'}
    for r in rows:
        f = r['freeDays']
        d27 = f'<b>{E(f["dates2027"])}</b>' if f.get('dates2027') else '<span>Not published yet</span>'
        d26 = E(f['dates2026']) if f.get('dates2026') else '<span>No dates listed</span>'
        rule = E(f['rule']) if f.get('rule') else '<span>Set each year by the agency</span>'
        if f.get('notes'):
            rule += f'<span>{E(f["notes"])}</span>'
        vis_code = f.get('nonResidents') if f.get('nonResidents') in ('yes', 'no') else 'unknown'
        pub_months = ','.join(fdf.extract_published_months(f.get('dates2027', ''), f.get('dates2026', '')))
        body += (f'<tr data-n="{E(r["name"].lower())}" data-m="{E(pub_months)}" data-v="{vis_code}" data-y="{1 if f.get("dates2027") else 0}">'
                 f'<th scope="row"><a class="link" href="{page_path(r)}">{E(r["name"])}</a></th><td>{d27}</td><td>{d26}</td><td>{rule}</td>'
                 f'<td>{who.get(f.get("nonResidents"), "Ask the agency")}<span>{link(f["source"], "Official source")}</span></td></tr>')
    body += '</tbody></table></div>'
    body += empty_state
    body += fdf.render_no_free_day_section()
    plan = ('<section class="lic-step"><h2>Plan a trip on a free fishing day</h2><div class="lic-card"><ul>'
            f'<li>{len(open_v)} states open their free days to visitors from other states: {E(", ".join(open_v))}.</li>')
    if res_only:
        plan += f'<li>{len(res_only)} states limit the free days to residents: {E(", ".join(res_only))}. A visitor buys a licence there on every day.</li>'
    winter = []
    for r in rows:
        f = r['freeDays']
        hit = next((f[k] for k in ('dates2027', 'dates2026', 'rule') if re.search(r'january|february|november|december|thanksgiving|veterans|\bice\b', f.get(k) or '', re.I)), None)
        if hit:
            winter.append(f'<li><b>{E(r["name"])}:</b> {E(hit)}</li>')
    if winter:
        plan += '<li>Most free days are in June. These states also have free days in winter or on autumn holidays:<ul>' + ''.join(winter) + '</ul></li>'
    plan += ('<li>A free day removes the licence only. Some states keep species tags, report cards, trout permits or park entry fees. The rule column shows what each agency says.</li>'
             f'<li>For the other days of a trip, <a class="link" href="{COMPARE}">compare non-resident licence prices for 3 days, 7 days and a full year</a>.</li></ul></div></section>')
    body += plan
    faq = [
        ('What is a free fishing day?',
         'A free fishing day is a day when a state lets people fish in its public waters without a fishing licence. Bag limits, size limits, seasons and gear rules still apply.'),
        ('Which states have announced free fishing days for 2027?',
         f'{len(with27)} states in this table have published 2027 dates: {", ".join(with27)}. The other states publish their dates later; the table gives the state rule and the 2026 dates.'),
        ('Can non-residents fish on a free fishing day?',
         f'In {len(open_v)} states the free days are open to visitors. ' + (f'{len(res_only)} states limit them to residents: {", ".join(res_only)}. ' if res_only else '') + 'For the other states, ask the agency before you travel.'),
        ('Do I need a trout stamp or tag on a free fishing day?',
         'It depends on the state. Some states also remove the stamp or permit for the day. Other states still require report cards, tags or special permits. Read the rule for the state in the table and confirm on the official source.'),
        ('Do Alaska and Hawaii have free fishing days?',
         'Neither Alaska nor Hawaii lists a statewide adult free fishing day. In Alaska, resident children under 18, non-resident children under 16, and eligible Alaska resident seniors (60+) or disabled veterans with an ADF&G Identification Card are exempt from paid licenses, though annual-limit species still require a free Harvest Record Card. In Hawaii, residents do not need a general marine fishing license, while non-residents age 15 and older need a Nonresident Recreational Marine Fishing License and freshwater game fishing requires a license (free for seniors 65+); children under 9 may fish without one when a licensed angler is with them.'),
    ]
    extra_sources = fdf.extra_source_items()
    all_source_items = [(r['freeDays']['source'], r['name'] + ': official free fishing day source') for r in rows] + extra_sources
    body += '<section class="lic-step lic-more"><h2>Questions</h2>' + ''.join(
        '<details><summary>' + E(q) + '</summary><p>' + E(a) + '</p></details>' for q, a in faq)
    body += '<details class="lic-sources"><summary>Sources (' + str(len(all_source_items)) + ')</summary><ol>' + ''.join(
        f'<li>{link(url, label)}</li>' for url, label in all_source_items) + '</ol></details></section>'
    body += (f'<p class="small">Dates and rules come from each state agency. The last check of a row was on {nice_date(newest)}. Agencies can change a date; confirm on the official source before you travel. '
             f'To cite this table: Castward, “Free fishing days 2027 by state”, castward.app{FREEDAYS}.</p></div>')
    body += finder_assets
    schema = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}
    body += '<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    return body, [u for u, _ in all_source_items], newest


def install(pages, root, add, trips):
    recs = json.loads((root / 'src/licenses.json').read_text())['jurisdictions']
    permits_path = root / 'src/trip-permits.json'
    permits = json.loads(permits_path.read_text()).get('trips', {}) if permits_path.exists() else {}
    by_id = {r['id']: r for r in recs}
    by_country = {}
    for r in recs:
        if r['id'] in ('us-federal', 'ca-national-parks'):
            continue
        by_country.setdefault(r['country'], []).append(r)
    federal = by_id.get('us-federal')
    per_rec = {}
    for t in trips:
        rec = by_id.get(permits.get(t['id'], {}).get('jurisdiction')) or match(t, by_country)
        if rec:
            per_rec.setdefault(rec['id'], []).append(t)
        path = t.get('canonicalPath', '/trips/' + t['id'] + '/')
        page = pages.get(path)
        if not page or page.get('redirectTo'):
            continue
        panel = trip_panel(t, rec, permits, federal)
        marker = '</div><aside class="article-aside">'
        page['body'] = page['body'].replace(marker, panel + marker, 1) if marker in page['body'] else page['body'] + '<div class="wrap">' + panel + '</div>'
    for r in recs:
        title = f'{r["name"]} Fishing License | Castward'
        if len(title) > 60:
            title = f'{r["name"]} Fishing License'
        title = r.get('title', title)
        add(page_path(r), title, sharpen_license_desc(r), jurisdiction_page(r, per_rec.get(r['id'], []), nearby(r['id'], by_id)), 'article')
        pages[page_path(r)]['modified'] = r.get('contentModified', max(r['checked'], '2026-11-15'))
        if LICENSE_IMAGES.get(r['id'], {}).get('updated'):
            pages[page_path(r)]['modified'] = max(pages[page_path(r)]['modified'], LICENSE_IMAGES[r['id']]['updated'])
        if 'description' not in r and len(r['summary']) > 150:
            pages[page_path(r)]['modified'] = max(pages[page_path(r)]['modified'], '2026-11-29')
        pages[page_path(r)]['citations'] = [s['url'] for s in r.get('sources', [])]
    groups = {}
    for r in recs:
        groups.setdefault(r['country'], []).append(r)
    hub = json.loads((root / 'src/license-hub.json').read_text())
    body = STYLE + f'<div class="wrap lic-page lic2 lic-hub"><header><span class="eyebrow">FISHING LICENSES</span><h1>Fishing license and licence prices by state and country</h1><p class="lic-answer">Most places require a fishing licence once you are past the local youth age. Buy it online from the official state, provincial or national agency. In the US states below, a resident annual licence costs from USD 17 (Florida, Louisiana) to USD 64.54 (California, fresh and salt water). Buy a fishing licence for the place and water you plan to fish. Your age, residency and trip length determine which option fits. Use the official links below to check exemptions, compare resident prices and find visitor permits. Check extra stamps and access permits before you leave for your trip.</p><p class="small">Updated {nice_date(hub["updated"])} · By <a href="/about/">Castward</a></p></header>' + TRIP_PREP_ACTION_STRIP
    body += '<p class="lic-jump"><a class="btn" href="#lic-find">Find your state or country ↓</a></p>'
    body += f'<section><h2>How much is a fishing licence in these {len(hub["rows"])} places?</h2>'
    body += '<div class="guide-table lic-table" role="region" tabindex="0" aria-label="Resident fishing licence prices"><table><thead><tr><th scope="col">Place</th><th scope="col">Resident adult price</th><th scope="col">What it covers</th><th scope="col">Official source and purchase</th></tr></thead><tbody>'
    for row in hub['rows']:
        r = by_id[row['id']]
        body += f'<tr><th scope="row"><a href="{page_path(r)}">{E(r["name"])}</a></th><td>{E(row["price"])}</td><td>{E(row["scope"])}</td><td><span class="lic-links">{link(row["source"], "Source")}{link(r["buyUrl"], "Buy")}</span><small>Checked {nice_date(row["checked"])}</small></td></tr>'
    body += '</tbody></table></div><p class="lic-note">Each row names its water type and term. These are not interchangeable licences. Visitor prices, stamps, access permits and purchase fees can differ. Open the place page before you buy.</p></section>'
    body += f'<p><a class="link" href="{COMPARE}">Trip to another state? Compare non-resident prices for all 50 states</a></p>'
    body += f'<p><a class="link" href="{FREEDAYS}">Free fishing days 2027 by state: dates, rules and visitor access</a></p>'
    body += '<label class="lic-search" id="lic-find"><span>Where will you fish?</span><input type="search" placeholder="Try “Alaska”, “Norway” or “Queensland”" data-lic-filter></label><div>'
    order = ['United States', 'Canada', 'Mexico'] + sorted(c for c in groups if c not in ('United States', 'Canada', 'Mexico'))
    solo = [c for c in order if len(groups[c]) == 1]
    blocks = [(c, groups[c]) for c in order if len(groups[c]) > 1] + ([('Other countries', [groups[c][0] for c in solo])] if solo else [])
    for c, rs in blocks:
        items = sorted(rs, key=lambda r: r['name'])
        body += f'<section class="lic-group" data-lic-group><h2>{E(c)}</h2><ul class="lic-hub-list">'
        for r in items:
            low = cheapest(r)
            kind = r.get('licenceNeeded')
            sub = ('<span>No general licence needed</span>' if kind == 'no' else f'<span>Visitor licence from {E(price_text(low))}</span>' if low
                   else '<span>Permits sold per water</span>' if kind == 'local' else '<span>Online purchase link</span>' if r.get('buyUrl') else '<span>Where to get it</span>')
            body += f'<li data-lic-name="{E((r["name"] + " " + r["country"]).lower(), quote=True)}"><a href="{page_path(r)}"><b>{E(r["name"])}</b>{sub}</a></li>'
        body += '</ul></section>'
    body += '</div><p><a class="link" href="/guides/florida-visitor-fishing-license-planner/">Florida visitors: check shore, pier, and charter coverage</a>.</p>'
    body += '<section class="lic-more"><h2>What should you check before buying a fishing license?</h2>'
    body += ''.join(f'<details><summary>{E(x["q"])}</summary><p>{E(x["a"])}</p></details>' for x in hub['faq'])
    body += f'<details><summary>Sources ({len(hub["rows"])})</summary><ol>' + ''.join(f'<li>{link(x["source"], by_id[x["id"]]["authority"]["name"] + " — " + by_id[x["id"]]["name"])}</li>' for x in hub['rows']) + '</ol></details></section></div>'
    faq_schema = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': x['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': x['a']}} for x in hub['faq']]}
    body += '<script type="application/ld+json">' + json.dumps(faq_schema, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    body += '<script>(()=>{const i=document.querySelector("[data-lic-filter]");if(!i)return;i.addEventListener("input",()=>{const q=i.value.trim().toLowerCase();document.querySelectorAll("[data-lic-group]").forEach(g=>{let n=0;g.querySelectorAll("li").forEach(li=>{const m=!q||li.dataset.licName.includes(q);li.hidden=!m;n+=m});g.hidden=!n;});});})();</script>'
    listing = {'@context': 'https://schema.org', '@type': 'ItemList',
               'name': 'Fishing licenses by state and country', 'numberOfItems': len(recs),
               'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': r['name'],
                                    'url': 'https://castward.app' + page_path(r)}
                                   for i, r in enumerate([r for _, rs in blocks for r in sorted(rs, key=lambda r: r['name'])], 1)]}
    body += '<script type="application/ld+json">' + json.dumps(listing, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    add(HUB, 'Fishing License & Licence Prices by State and Country',
        'Compare all 50 US states and 100+ countries: resident and non-resident fishing license fees, youth age rules, free fishing days, and official buy links.', body, 'article')
    cmp_body, cmp_sources, cmp_date = compare_page(recs)
    add(COMPARE, 'Non-Resident Fishing License Cost by State: Trip Prices',
        'What a fishing licence costs for a trip to another state: 3-day, 7-day and full-year non-resident prices for all 50 states, from each state agency.', cmp_body, 'article')
    pages[COMPARE]['modified'] = max(cmp_date, '2026-11-22')
    pages[COMPARE]['citations'] = cmp_sources
    free_body, free_sources, free_date = free_page(recs)
    add(FREEDAYS, 'Free Fishing Days 2027 by State: Dates and Rules',
        'Free fishing days by state: published 2027 dates, 2026 dates, the state rule, and if visitors can fish without a licence. From each state agency.', free_body, 'article')
    pages[FREEDAYS]['modified'] = max(free_date, '2026-11-26')
    pages[FREEDAYS]['citations'] = free_sources
    pages[HUB]['modified'] = hub['updated']
    pages[HUB]['citations'] = [x['source'] for x in hub['rows']]
    return len(recs), sum(len(v) for v in per_rec.values())
