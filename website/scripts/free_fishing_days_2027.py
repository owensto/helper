"""Interactive 2027 US Non-Resident Fishing License & Free-Fishing-Day Finder for all 50 states."""
import hashlib
import json
import statistics
from html import escape as E

from free_days_finder import FREE_DAY_UPDATES, NO_STATEWIDE_FREE_DAY
from licenses import NON_ADULT_OPTION_RE, compare_rows, page_path

PATH = '/tools/free-fishing-days-2027/'
REVIEWED = '2026-12-29'
SHARE_URL = 'https://castward.app' + PATH
OG_IMAGE = '/media/tools/free-fishing-days-2027-og.png'
OG_IMAGE_ALT = (
    '2027 US Fishing License and Free-Fishing-Day Finder covering all 50 states, '
    '48 free fishing day schedules, and a 1 to 6 angler weekend trip cost estimator.'
)

STATE_META = {
    'us-alabama': ('AL', 'Southeast', True),
    'us-alaska': ('AK', 'West', True),
    'us-arizona': ('AZ', 'Southwest', False),
    'us-arkansas': ('AR', 'Southeast', False),
    'us-california': ('CA', 'West', True),
    'us-colorado': ('CO', 'West', False),
    'us-connecticut': ('CT', 'Northeast', True),
    'us-delaware': ('DE', 'Northeast', True),
    'us-florida': ('FL', 'Southeast', True),
    'us-georgia': ('GA', 'Southeast', True),
    'us-hawaii': ('HI', 'West', True),
    'us-idaho': ('ID', 'West', False),
    'us-illinois': ('IL', 'Midwest', False),
    'us-indiana': ('IN', 'Midwest', False),
    'us-iowa': ('IA', 'Midwest', False),
    'us-kansas': ('KS', 'Midwest', False),
    'us-kentucky': ('KY', 'Southeast', False),
    'us-louisiana': ('LA', 'Southeast', True),
    'us-maine': ('ME', 'Northeast', True),
    'us-maryland': ('MD', 'Northeast', True),
    'us-massachusetts': ('MA', 'Northeast', True),
    'us-michigan': ('MI', 'Midwest', False),
    'us-minnesota': ('MN', 'Midwest', False),
    'us-mississippi': ('MS', 'Southeast', True),
    'us-missouri': ('MO', 'Midwest', False),
    'us-montana': ('MT', 'West', False),
    'us-nebraska': ('NE', 'Midwest', False),
    'us-nevada': ('NV', 'West', False),
    'us-new-hampshire': ('NH', 'Northeast', True),
    'us-new-jersey': ('NJ', 'Northeast', True),
    'us-new-mexico': ('NM', 'Southwest', False),
    'us-new-york': ('NY', 'Northeast', True),
    'us-north-carolina': ('NC', 'Southeast', True),
    'us-north-dakota': ('ND', 'Midwest', False),
    'us-ohio': ('OH', 'Midwest', False),
    'us-oklahoma': ('OK', 'Southwest', False),
    'us-oregon': ('OR', 'West', True),
    'us-pennsylvania': ('PA', 'Northeast', False),
    'us-rhode-island': ('RI', 'Northeast', True),
    'us-south-carolina': ('SC', 'Southeast', True),
    'us-south-dakota': ('SD', 'Midwest', False),
    'us-tennessee': ('TN', 'Southeast', False),
    'us-texas': ('TX', 'Southwest', True),
    'us-utah': ('UT', 'West', False),
    'us-vermont': ('VT', 'Northeast', False),
    'us-virginia': ('VA', 'Southeast', True),
    'us-washington': ('WA', 'West', True),
    'us-west-virginia': ('WV', 'Southeast', False),
    'us-wisconsin': ('WI', 'Midwest', False),
    'us-wyoming': ('WY', 'West', False),
}

# Verified 2026-2027 resident annual fees for states whose summary holds the resident fee
# (all derived from src/licenses.json official agency summaries + WGFD 2026 schedule).
RESIDENT_ANNUAL_VERIFIED = {
    'us-alaska': (20.0, 'Resident annual sport fishing (18–59; 60+ free)'),
    'us-arkansas': (10.50, 'Resident annual fishing (65+ $3.50)'),
    'us-colorado': (44.87, 'Resident annual (18–63; +$12.76 Habitat Stamp)'),
    'us-georgia': (15.0, 'Resident annual fresh & salt (+$3 fee)'),
    'us-hawaii': (5.0, 'Freshwater annual ($0 resident ocean/marine)'),
    'us-kansas': (27.50, 'Resident annual (incl. $2.50 fees; 75+ exempt)'),
    'us-kentucky': (24.31, 'Resident annual fishing'),
    'us-louisiana': (17.0, 'Resident Basic Fishing annual (saltwater extra)'),
    'us-maine': (30.0, 'Resident season inland (+agent fee; marine registry free)'),
    'us-maryland': (32.0, 'Resident Non-Tidal annual ($15 Chesapeake Bay/Coastal)'),
    'us-michigan': (26.0, 'Resident annual All-Species (65+ $11)'),
    'us-minnesota': (25.0, 'Resident annual fishing (Minn. Stat. § 97A.475)'),
    'us-montana': (31.0, 'Resident season total (base + Conservation + AIS pass)'),
    'us-new-york': (25.0, 'Resident freshwater annual (marine registry free)'),
    'us-north-carolina': (32.0, 'Resident inland annual ($20 coastal CRFL)'),
    'us-ohio': (25.0, 'Resident annual fishing (65+ $10)'),
    'us-oklahoma': (31.0, 'Resident 365-day fishing'),
    'us-pennsylvania': (27.97, 'Resident annual incl. $1.97 agent/tx fees'),
    'us-virginia': (28.0, 'Resident freshwater annual ($17.50 salt / $44.50 combo)'),
    'us-washington': (39.95, 'Resident freshwater annual ($40.71 salt / $74.37 combo)'),
    'us-wisconsin': (20.0, 'Resident annual ($5 first-time; 65+ $7)'),
    'us-wyoming': (27.0, 'Resident 12-month (+$21.50 Conservation Stamp)'),
}

RESIDENT_SHORT_VERIFIED = {
    'us-colorado': (16.92, 'Resident 1-day'),
    'us-georgia': (5.0, 'Resident 1-day'),
    'us-kansas': (6.0, 'Resident 1-day (incl. $2.50 fee)'),
    'us-kentucky': (7.40, 'Resident 1-day'),
    'us-maine': (18.0, 'Resident 1-day inland'),
    'us-maryland': (16.0, 'Resident Non-Tidal 7-day ($6 Bay/Coastal 7-day)'),
    'us-michigan': (10.0, 'Daily all-species'),
    'us-montana': (15.0, 'Resident 2-day total (incl. Conservation + AIS)'),
    'us-new-york': (12.0, 'Resident 7-day ($5 1-day)'),
    'us-north-carolina': (12.0, 'Resident inland 10-day ($9 coastal 10-day)'),
    'us-ohio': (14.0, 'Resident 1-day'),
    'us-oklahoma': (11.0, 'Resident 1-day'),
    'us-virginia': (19.0, 'Resident freshwater 5-day'),
    'us-wyoming': (6.0, 'Resident daily (no Conservation Stamp)'),
}

STYLE = '''<style>
.ffd-shell{background:var(--surface,#fff);border:1px solid var(--hairline,#ddd8ca);border-radius:18px;padding:1.3rem;margin:1.25rem 0;box-shadow:0 6px 24px rgba(11,37,58,.07)}
.ffd-kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:.85rem;margin:1rem 0 1.25rem}
.ffd-kpi{background:var(--parchment,#f7f5ef);border:1px solid var(--hairline,#ddd8ca);border-radius:14px;padding:.95rem 1.05rem}
.ffd-kpi span{display:block;font-family:var(--font-mono,ui-monospace,monospace);font-size:.73rem;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:var(--slate,#475569)}
.ffd-kpi strong{display:block;font-family:var(--font-mono,ui-monospace,monospace);font-size:1.55rem;line-height:1.15;color:var(--navy,#0b253a);margin:.22rem 0}
.ffd-kpi small{display:block;font-size:.82rem;color:var(--slate,#475569);line-height:1.35}
.ffd-est-grid{display:grid;grid-template-columns:minmax(280px,1.05fr) minmax(300px,1.15fr);gap:1.25rem;align-items:start}
@media (max-width:860px){.ffd-est-grid{grid-template-columns:1fr}}
.ffd-est-form{display:grid;gap:.9rem;background:var(--parchment,#f7f5ef);border:1px solid var(--hairline,#ddd8ca);border-radius:14px;padding:1.1rem}
.ffd-field{display:grid;gap:.35rem}
.ffd-field label,.ffd-field-label{font-size:.88rem;font-weight:700;color:var(--navy,#0b253a)}
.ffd-field select,.ffd-field input[type="search"]{width:100%;min-height:46px;padding:.58rem .8rem;border:1.5px solid var(--hairline,#ddd8ca);border-radius:10px;background:#fff;color:var(--navy,#0b253a);font-size:.95rem;font-weight:600}
.ffd-field select:focus-visible,.ffd-field input:focus-visible,.ffd-pill:focus-visible,.ffd-seg button:focus-visible{outline:3px solid #0f766e;outline-offset:2px}
.ffd-seg{display:grid;grid-template-columns:repeat(6,1fr);gap:.4rem}
.ffd-seg.two{grid-template-columns:1fr 1fr}
.ffd-seg.three{grid-template-columns:repeat(3,1fr)}
.ffd-seg button{min-height:44px;padding:.4rem .5rem;border:1.5px solid var(--hairline,#ddd8ca);border-radius:10px;background:#fff;color:var(--navy,#0b253a);font-size:.88rem;font-weight:700;cursor:pointer;transition:background-color .15s ease,border-color .15s ease,color .15s ease}
.ffd-seg button:hover{border-color:#0f766e;background:#eef6f4}
.ffd-seg button.is-active{background:#0b253a;border-color:#0b253a;color:#fffef9}
.ffd-check{display:flex;align-items:center;gap:.55rem;font-size:.9rem;font-weight:600;color:var(--navy,#0b253a);cursor:pointer}
.ffd-check input{width:19px;height:19px;accent-color:#0f766e}
.ffd-est-card{background:linear-gradient(135deg,#071b2b 0%,#0b253a 58%,#103744 100%);color:#f7f5ef;border-radius:16px;padding:1.25rem;border:1px solid rgba(255,255,255,.14)}
.ffd-est-eyebrow{display:inline-block;font-family:var(--font-mono,ui-monospace,monospace);font-size:.74rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#fbbf24;margin-bottom:.25rem}
.ffd-est-total-row{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:.75rem;margin-bottom:.65rem}
.ffd-est-total{font-family:var(--font-mono,ui-monospace,monospace);font-size:clamp(2.5rem,5.4vw,3.5rem);font-weight:800;line-height:1;color:#fffef9;font-variant-numeric:tabular-nums}
.ffd-est-per{font-family:var(--font-mono,ui-monospace,monospace);font-size:.95rem;font-weight:700;color:#5eead4;background:rgba(16,185,129,.16);border:1px solid rgba(16,185,129,.42);padding:.3rem .65rem;border-radius:999px}
.ffd-est-pass{margin:0 0 .75rem;font-size:.96rem;color:#e2e8f0;line-height:1.45}
.ffd-est-meta{display:grid;gap:.55rem;margin:.85rem 0;padding:.85rem;background:rgba(255,255,255,.07);border-radius:12px;border:1px solid rgba(255,255,255,.12);font-size:.87rem;line-height:1.45;color:#e2e8f0}
.ffd-est-meta strong{color:#fffef9}
.ffd-est-actions{display:flex;flex-wrap:wrap;gap:.6rem;margin-top:.9rem}
.ffd-est-actions .btn{min-height:44px}
.ffd-est-actions .btn-light{background:#f7f5ef;color:#0b253a;border:1px solid #f7f5ef}
.ffd-est-actions .btn-light:hover{background:#fff;color:#0b253a}
.ffd-est-actions .btn-ghost{background:transparent;color:#fffef9;border:1.5px solid rgba(255,255,255,.35)}
.ffd-est-actions .btn-ghost:hover{border-color:#5eead4;color:#5eead4}
.ffd-filter-bar{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:.85rem;margin-bottom:.9rem}
.ffd-pills{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;margin:.55rem 0 .85rem}
.ffd-pill{min-height:40px;padding:.4rem .82rem;border-radius:999px;border:1.5px solid var(--hairline,#ddd8ca);background:var(--parchment,#f7f5ef);color:var(--navy,#0b253a);font-size:.86rem;font-weight:700;cursor:pointer}
.ffd-pill:hover{border-color:#0f766e;background:#eef6f4}
.ffd-pill.is-active{background:#0b253a;border-color:#0b253a;color:#fffef9}
.ffd-toolbar{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.75rem;padding:.65rem .9rem;border-radius:10px;background:var(--fog,#ece9e0);margin-bottom:.9rem;font-size:.88rem;color:var(--navy,#0b253a)}
.ffd-table-wrap{overflow-x:auto;border:1px solid var(--hairline,#ddd8ca);border-radius:14px;background:#fff}
.ffd-table{width:100%;border-collapse:collapse;min-width:920px;font-size:.9rem}
.ffd-table th,.ffd-table td{padding:.75rem .7rem;border-bottom:1px solid var(--hairline,#ddd8ca);vertical-align:top;text-align:left}
.ffd-table thead th{background:var(--parchment,#f7f5ef);font-size:.78rem;font-family:var(--font-mono,ui-monospace,monospace);letter-spacing:.04em;text-transform:uppercase;color:var(--slate,#475569);position:sticky;top:0}
.ffd-table tbody tr:hover{background:#f8faf8}
.ffd-table tbody tr.is-selected{background:#eef6f4}
.ffd-state-cell strong{display:block;font-size:.98rem;color:var(--navy,#0b253a)}
.ffd-badge{display:inline-block;padding:.15rem .48rem;border-radius:999px;font-family:var(--font-mono,ui-monospace,monospace);font-size:.72rem;font-weight:700;margin-top:.25rem;margin-right:.25rem}
.ffd-badge.fresh{background:#e0f2fe;color:#075985}
.ffd-badge.both{background:#dcfce7;color:#166534}
.ffd-badge.free-yes{background:#fef3c7;color:#92400e}
.ffd-badge.free-no{background:#fee2e2;color:#991b1b}
.ffd-badge.free-none{background:#e2e8f0;color:#334155}
.ffd-fee{font-family:var(--font-mono,ui-monospace,monospace);font-weight:800;color:var(--navy,#0b253a);white-space:nowrap}
.ffd-sub{display:block;font-size:.8rem;color:var(--slate,#475569);line-height:1.38;margin-top:.2rem}
.ffd-row-btn{margin-top:.35rem;padding:.32rem .6rem;border-radius:8px;border:1.5px solid #0f766e;background:#fff;color:#0f766e;font-size:.79rem;font-weight:700;cursor:pointer;white-space:nowrap}
.ffd-row-btn:hover{background:#0f766e;color:#fff}
.ffd-empty{padding:1.25rem;border:1px dashed var(--hairline,#ddd8ca);border-radius:12px;text-align:center;margin-top:.75rem;background:var(--parchment,#f7f5ef)}
.ffd-note-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:1rem;margin-top:.85rem}
.ffd-note-card{background:var(--parchment,#f7f5ef);border:1px solid var(--hairline,#ddd8ca);border-radius:14px;padding:1rem 1.1rem}
.ffd-note-card h3{margin:0 0 .4rem;font-size:1.02rem;color:var(--navy,#0b253a)}
.ffd-note-card p{margin:0 0 .5rem;font-size:.88rem;line-height:1.5;color:var(--slate,#475569)}
.geo-answer-box{background:#eef3e7;border-left:4px solid #0f766e;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#0b253a;line-height:1.55}
@media print{.site-header,.site-footer,.field-local-nav,.ffd-est-actions,.ffd-row-btn{display:none!important}}
</style>'''


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


def fmt_usd(val):
    if val is None:
        return 'See agency'
    num = float(val)
    return f'${int(num)}' if num.is_integer() else f'${num:.2f}'


def _resident_annual(rec):
    rid = rec['id']
    if rid in RESIDENT_ANNUAL_VERIFIED:
        return RESIDENT_ANNUAL_VERIFIED[rid]
    opts = [
        o for o in rec.get('options', [])
        if o.get('who') == 'resident'
        and o.get('price') is not None
        and not o.get('supplementOnly')
        and not NON_ADULT_OPTION_RE.search(o.get('name', ''))
    ]
    annuals = [
        o for o in opts
        if any(k in (o.get('name', '') + ' ' + (o.get('duration') or '')).lower()
               for k in ('annual', 'year', 'season', '365', '12 month', 'august', 'march', 'december', 'general fishing'))
        and 'day' not in o.get('name', '').lower()
        and '3-year' not in o.get('name', '').lower()
    ]
    chosen = None
    if annuals:
        non_hunt = [o for o in annuals if 'hunt' not in o.get('name', '').lower()]
        pool = non_hunt or annuals
        chosen = min(pool, key=lambda o: float(o['price']))
    elif opts:
        chosen = min(opts, key=lambda o: float(o['price']))
    if chosen:
        return float(chosen['price']), chosen['name']
    return None, 'See state agency'


def _resident_short(rec, res_annual_price, res_annual_label):
    rid = rec['id']
    if rid in RESIDENT_SHORT_VERIFIED:
        return RESIDENT_SHORT_VERIFIED[rid]
    opts = [
        o for o in rec.get('options', [])
        if o.get('who') in ('resident', 'any')
        and o.get('price') is not None
        and not o.get('supplementOnly')
        and not NON_ADULT_OPTION_RE.search(o.get('name', ''))
        and any(k in (o.get('name', '') + ' ' + (o.get('duration') or '')).lower()
                for k in ('1-day', 'one-day', 'daily', '2-day', '3-day', '5-day', '7-day', 'short-term', '24-hour', '72-hour'))
    ]
    if opts:
        best = min(opts, key=lambda o: float(o['price']))
        return float(best['price']), best['name']
    return res_annual_price, res_annual_label


def _short_summary(items, fallback='Check official state agency exemptions'):
    if not items:
        return fallback
    cleaned = []
    for raw in items[:2]:
        txt = ' '.join(str(raw).split())
        if len(txt) > 155:
            txt = txt[:152].rstrip(' ,;') + '…'
        cleaned.append(txt)
    return ' '.join(cleaned)


def build_state_records(root):
    recs = json.loads((root / 'src/licenses.json').read_text(encoding='utf-8'))['jurisdictions']
    cmp_by_id = {x['r']['id']: x for x in compare_rows(recs)}
    no_fd_by_id = {x['id']: x for x in NO_STATEWIDE_FREE_DAY}
    us_recs = sorted(
        (r for r in recs if r['id'].startswith('us-') and r['id'] != 'us-federal'),
        key=lambda r: r['name'],
    )
    states = []
    for r in us_recs:
        rid = r['id']
        code, region, is_coastal = STATE_META[rid]
        c = cmp_by_id[rid]
        res_ann_price, res_ann_label = _resident_annual(r)
        res_short_price, res_short_label = _resident_short(r, res_ann_price, res_ann_label)

        nr_ann_price = float(c['year'][0]) if c.get('year') else None
        nr_ann_label = c['year'][1]['name'] if c.get('year') else 'See state agency'
        if c.get('year') and c['year'][2]:
            stamp_names = ', '.join(s['name'] for s in c['year'][2])
            nr_ann_label = f'{nr_ann_label} (incl. {stamp_names})'

        nr_d3_price = float(c['d3'][0]) if c.get('d3') else nr_ann_price
        nr_d3_label = c['d3'][1] if c.get('d3') else nr_ann_label
        nr_d7_price = float(c['d7'][0]) if c.get('d7') else nr_ann_price
        nr_d7_label = c['d7'][1] if c.get('d7') else nr_ann_label

        # Find cheapest non-resident 1-day option if offered
        nr_1d_opts = [
            o for o in r.get('options', [])
            if o.get('who') in ('non-resident', 'any')
            and o.get('price') is not None
            and not o.get('supplementOnly')
            and not NON_ADULT_OPTION_RE.search(o.get('name', ''))
            and (o.get('tripDays') == 1 or any(k in o.get('name', '').lower() for k in ('1-day', 'one-day', '24-hour', 'daily')))
        ]
        nr_1d = min(nr_1d_opts, key=lambda o: float(o['price'])) if nr_1d_opts else None

        fd_raw = dict(r.get('freeDays') or {})
        if rid in FREE_DAY_UPDATES:
            fd_raw.update(FREE_DAY_UPDATES[rid])

        has_free_day = fd_raw.get('has') == 'yes'
        if has_free_day:
            dates_2027 = fd_raw.get('dates2027') or ''
            dates_2026 = fd_raw.get('dates2026') or ''
            rule = fd_raw.get('rule') or 'Set annually by state agency'
            free_visitor = fd_raw.get('nonResidents') if fd_raw.get('nonResidents') in ('yes', 'no') else 'unknown'
            free_source = fd_raw.get('source') or r['authority']['url']
            free_notes = fd_raw.get('notes') or ''
            free_checked = fd_raw.get('checked') or r.get('checked', REVIEWED)
        else:
            no_info = no_fd_by_id.get(rid, {})
            dates_2027 = ''
            dates_2026 = ''
            rule = 'No statewide adult free fishing day'
            free_visitor = 'none'
            free_source = (no_info.get('sources') or [(r['authority']['url'], '')])[0][0]
            free_notes = no_info.get('summary') or 'Verify youth, senior, and resident marine exemptions on the state agency site.'
            free_checked = no_info.get('checked') or r.get('checked', REVIEWED)

        water_type = 'both' if is_coastal else 'freshwater'
        water_label = 'Freshwater & Saltwater' if is_coastal else 'Freshwater Only'

        states.append({
            'id': rid,
            'code': code,
            'name': r['name'],
            'region': region,
            'waterType': water_type,
            'hasSaltwater': is_coastal,
            'waterLabel': water_label,
            'resAnnual': res_ann_price,
            'resAnnualLabel': res_ann_label,
            'resShort': res_short_price,
            'resShortLabel': res_short_label,
            'nr1Day': float(nr_1d['price']) if nr_1d else None,
            'nr1DayLabel': nr_1d['name'] if nr_1d else '',
            'nr3Day': nr_d3_price,
            'nr3DayLabel': nr_d3_label,
            'nr7Day': nr_d7_price,
            'nr7DayLabel': nr_d7_label,
            'nrAnnual': nr_ann_price,
            'nrAnnualLabel': nr_ann_label,
            'hasFreeDay': has_free_day,
            'dates2027': dates_2027,
            'dates2026': dates_2026,
            'freeRule': rule,
            'freeVisitor': free_visitor,
            'freeNotes': free_notes,
            'freeSource': free_source,
            'exemptions': _short_summary(r.get('exemptions') or r.get('whoNeedsOne') or []),
            'authorityName': r['authority']['name'],
            'authorityUrl': r['authority']['url'],
            'buyUrl': r.get('buyUrl') or r['authority']['url'],
            'statePath': page_path(r),
            'checked': max(r.get('checked', '2026-11-15'), free_checked),
        })
    assert len(states) == 50, f'Expected 50 US states, got {len(states)}'
    return states


FAQS = [
    (
        'How much does a non-resident fishing license cost across all 50 US states in 2026–2027?',
        'Across all 50 US states, a 3-day weekend non-resident fishing license has a median cost around $30–$36 (starting as low as $8 for Connecticut 3-day marine or $10–$17 in Hawaii freshwater, Delaware, Florida, and Georgia), while an annual non-resident license runs from $20 in Delaware up to $174.14 in California.'
    ),
    (
        'Which US states offer 2027 Free Fishing Days for non-residents and tourists?',
        '48 US states hold statewide Free Fishing Days (Alaska and Hawaii do not list a statewide adult free day). Most participating states welcome both residents and out-of-state visitors without a base license, while a small group (such as Minnesota and several resident-only programs) restrict free days to state residents. Always verify whether trout stamps, salmon harvest cards, or state park entry fees still apply.'
    ),
    (
        'When is it cheaper to buy a non-resident annual license instead of two weekend passes?',
        'In many states—such as Texas ($58 annual vs $16/day), Florida ($47 annual vs $17 3-day / $30 7-day), Delaware ($20 annual vs $12.50 7-day), and Virginia ($72 annual vs $36 5-day)—taking just two weekend or week-long fishing trips in a 12-month period makes the annual non-resident pass cheaper than buying separate short-term tourist permits.'
    ),
    (
        'Do youth anglers or seniors need a fishing license when visiting another state?',
        'Almost every US state exempts children under age 16 (with thresholds ranging from under 10 in Arizona to under 17 in Texas/Michigan and under 18 in Oklahoma/Louisiana). However, senior discounts and 65+ free exemptions usually apply to state residents only—non-resident seniors generally pay standard non-resident rates unless a state explicitly notes a reciprocal agreement.'
    ),
    (
        'Do I need a separate saltwater fishing license in coastal US states?',
        'It depends on the coastal state. States like California, Alaska, Delaware, and Georgia cover fresh and salt water under one license, while states like Florida, Texas, Virginia, North Carolina, Maryland, and Washington offer separate freshwater, saltwater, and combination permits. Maine, New Jersey, and New York use free saltwater registries alongside paid inland licenses.'
    ),
    (
        'How should I verify 2027 free fishing dates and license fees before my trip?',
        'Every row in this finder links directly to the official state Department of Natural Resources (DNR) or Fish & Wildlife agency fee schedule and purchase portal. State commissions occasionally publish or adjust 2027 free fishing weekends and stamp fees mid-year, so confirm the live agency page before launching.'
    ),
]


def install(pages, root, add):
    states = build_state_records(root)
    data_json = json.dumps(states, ensure_ascii=False).replace('</', '<\\/')

    nr3_vals = sorted(s['nr3Day'] for s in states if s['nr3Day'] is not None)
    nr_ann_vals = sorted(s['nrAnnual'] for s in states if s['nrAnnual'] is not None)
    res_ann_vals = sorted(s['resAnnual'] for s in states if s['resAnnual'] is not None)
    med_nr3 = statistics.median(nr3_vals)
    med_nr_ann = statistics.median(nr_ann_vals)
    med_res_ann = statistics.median(res_ann_vals)

    min_nr_ann = min(states, key=lambda s: s['nrAnnual'])
    max_nr_ann = max(states, key=lambda s: s['nrAnnual'])
    free_states = [s for s in states if s['hasFreeDay']]
    pub_2027 = [s for s in free_states if s['dates2027']]
    open_visitors = [s for s in free_states if s['freeVisitor'] == 'yes']
    res_only_free = [s for s in free_states if s['freeVisitor'] == 'no']
    coastal_count = sum(1 for s in states if s['hasSaltwater'])
    inland_count = len(states) - coastal_count

    state_opts_html = ''.join(
        f'<option value="{E(s["id"], quote=True)}"{" selected" if s["id"] == "us-florida" else ""}>{E(s["name"])} ({E(s["code"])}) — {E(s["waterLabel"])}</option>'
        for s in states
    )
    jump_opts_html = '<option value="">All 50 US states</option>' + ''.join(
        f'<option value="{E(s["id"], quote=True)}">{E(s["name"])} ({E(s["code"])})</option>'
        for s in states
    )

    rows_html = []
    for s in states:
        water_cls = 'both' if s['hasSaltwater'] else 'fresh'
        water_tag = 'Fresh + Salt' if s['hasSaltwater'] else 'Freshwater'
        if not s['hasFreeDay']:
            free_badge = '<span class="ffd-badge free-none">No statewide free day</span>'
            free_text = E(s['freeRule'])
        else:
            if s['freeVisitor'] == 'yes':
                free_badge = '<span class="ffd-badge free-yes">Visitors OK</span>'
            elif s['freeVisitor'] == 'no':
                free_badge = '<span class="ffd-badge free-no">Residents only</span>'
            else:
                free_badge = '<span class="ffd-badge free-none">Confirm w/ agency</span>'
            if s['dates2027']:
                free_text = f'<strong>2027: {E(s["dates2027"])}</strong><span class="ffd-sub">Rule: {E(s["freeRule"])}</span>'
            else:
                d26 = f' (2026: {E(s["dates2026"])})' if s['dates2026'] else ''
                free_text = f'<span>{E(s["freeRule"])}</span><span class="ffd-sub">2027 date TBA{d26}</span>'

        short_parts = []
        if s['nr1Day'] is not None:
            short_parts.append(f'1-day: {fmt_usd(s["nr1Day"])}')
        short_parts.append(f'3-day: {fmt_usd(s["nr3Day"])}')
        if s['nr7Day'] is not None and s['nr7Day'] != s['nr3Day']:
            short_parts.append(f'7-day: {fmt_usd(s["nr7Day"])}')
        short_summary = ' · '.join(short_parts)

        rows_html.append(
            f'<tr data-ffd-row="{E(s["id"], quote=True)}" data-region="{E(s["region"], quote=True)}" '
            f'data-water="{E(s["waterType"], quote=True)}" data-salt="{1 if s["hasSaltwater"] else 0}" '
            f'data-pub27="{1 if s["dates2027"] else 0}" data-vis="{E(s["freeVisitor"], quote=True)}">'
            f'<th scope="row" class="ffd-state-cell">'
            f'<strong><a href="{E(s["statePath"], quote=True)}">{E(s["name"])}</a> ({E(s["code"])})</strong>'
            f'<span class="ffd-badge {water_cls}">{water_tag}</span>'
            f'<span class="ffd-sub">{E(s["region"])}</span>'
            f'<button type="button" class="ffd-row-btn" data-ffd-pick="{E(s["id"], quote=True)}">Estimate Trip Cost →</button>'
            f'</th>'
            f'<td><span class="ffd-fee">{fmt_usd(s["resAnnual"])}</span>'
            f'<span class="ffd-sub">{E(s["resAnnualLabel"])}</span></td>'
            f'<td><span class="ffd-fee">{fmt_usd(s["nrAnnual"])}</span>'
            f'<span class="ffd-sub">{E(s["nrAnnualLabel"])}</span></td>'
            f'<td><span class="ffd-fee">{fmt_usd(s["nr3Day"])}</span>'
            f'<span class="ffd-sub">{E(short_summary)}</span></td>'
            f'<td>{free_text}<div>{free_badge}</div>'
            f'<span class="ffd-sub"><a href="{E(s["freeSource"], quote=True)}" target="_blank" rel="noopener noreferrer">Agency free-day notice ↗</a></span></td>'
            f'<td><span class="ffd-sub" style="margin-top:0;color:var(--navy,#0b253a)">{E(s["exemptions"])}</span>'
            f'<span class="ffd-sub"><a href="{E(s["buyUrl"], quote=True)}" target="_blank" rel="noopener noreferrer">Buy online ↗</a> · '
            f'<a href="{E(s["authorityUrl"], quote=True)}" target="_blank" rel="noopener noreferrer">{E(s["authorityName"])} ↗</a> · Checked {E(s["checked"])}</span></td>'
            f'</tr>'
        )

    pub27_cards = ''.join(
        f'<article class="ffd-note-card"><h3><a href="{E(s["statePath"], quote=True)}">{E(s["name"])}</a></h3>'
        f'<p><strong>{E(s["dates2027"])}</strong></p>'
        f'<p>Non-resident 3-day pass: <strong>{fmt_usd(s["nr3Day"])}</strong> · Annual: <strong>{fmt_usd(s["nrAnnual"])}</strong> · '
        f'Visitors: <strong>{"Welcome" if s["freeVisitor"] == "yes" else ("Residents only" if s["freeVisitor"] == "no" else "Confirm w/ agency")}</strong></p>'
        f'<p class="small"><a href="{E(s["freeSource"], quote=True)}" target="_blank" rel="noopener noreferrer">Official agency source ↗</a></p></article>'
        for s in pub_2027[:8]
    )

    sources_lis = ''.join(
        f'<li><a href="{E(s["authorityUrl"], quote=True)}" target="_blank" rel="noopener noreferrer">{E(s["name"])}: {E(s["authorityName"])}</a> (checked {E(s["checked"])})</li>'
        for s in states
    )

    faq_html = ''.join(
        f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>'
        for q, a in FAQS
    )

    json_ld = {
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': '2027 US Non-Resident Fishing License & Free-Fishing-Day Finder',
                'url': SHARE_URL,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'isAccessibleForFree': True,
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': (
                    'Interactive 50-state US fishing license finder and 1-to-6 angler weekend trip cost calculator '
                    'comparing 2026–2027 resident annual fees, non-resident annual and 1-to-7-day tourist permits, '
                    '2027 free fishing days, youth and senior exemptions, and official state DNR links.'
                ),
            },
            {
                '@type': 'Dataset',
                'name': '2026–2027 US 50-State Fishing License Fees & Free Fishing Days Dataset',
                'description': (
                    'Structured 50-state dataset of official US resident annual fishing license fees, non-resident '
                    'annual and 1-to-7-day tourist license fees, 2027 free fishing day dates and visitor eligibility, '
                    'and youth/senior exemptions verified against state fish and wildlife agencies.'
                ),
                'url': SHARE_URL,
                'license': 'https://creativecommons.org/licenses/by/4.0/',
                'temporalCoverage': '2026/2027',
                'spatialCoverage': {'@type': 'Place', 'name': 'United States (all 50 states)'},
                'creator': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'dateModified': REVIEWED,
                'distribution': [
                    {
                        '@type': 'DataDownload',
                        'encodingFormat': 'text/csv',
                        'contentUrl': 'https://castward.app/data/castward-2026-us-state-fishing-license-fees.csv',
                    },
                    {
                        '@type': 'DataDownload',
                        'encodingFormat': 'application/json',
                        'contentUrl': 'https://castward.app/data/castward-2026-fishing-benchmarks.json',
                    },
                ],
            },
            {
                '@type': 'WebPage',
                'name': '2027 US Non-Resident Fishing License & Free-Fishing-Day Finder',
                'url': SHARE_URL,
                'dateModified': REVIEWED,
                'speakable': {
                    '@type': 'SpeakableSpecification',
                    'cssSelector': ['h1', '.geo-answer-box', '.tide-lead', 'details summary'],
                },
            },
            {
                '@type': 'BreadcrumbList',
                'itemListElement': [
                    {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': 'https://castward.app/'},
                    {'@type': 'ListItem', 'position': 2, 'name': 'Fishing Tools', 'item': 'https://castward.app/tools/'},
                    {'@type': 'ListItem', 'position': 3, 'name': '2027 US License & Free-Fishing-Day Finder', 'item': SHARE_URL},
                ],
            },
            {
                '@type': 'FAQPage',
                'mainEntity': [
                    {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                    for q, a in FAQS
                ],
            },
        ],
    }

    body = (
        STYLE
        + '<div class="tide-page"><section class="tide-hero"><div class="wrap">'
        + '<span class="eyebrow">CASTWARD / ALL 50 US STATES · OFFICIAL DNR &amp; F&amp;W DATA</span>'
        + '<h1>2027 US Non-Resident Fishing License &amp; Free-Fishing-Day Finder</h1>'
        + '<p class="tide-lead">Search all 50 US states by freshwater or saltwater access, compare 2026–2027 resident and non-resident tourist fees, check 2027 Free Fishing Days and youth/senior exemptions, and calculate your 1–6 angler weekend trip license cost in seconds.</p>'
        + '</div></section>'
        + '<section class="wrap cal-page">'
        + '<nav class="field-local-nav" aria-label="2027 license finder sections">'
        + '<a href="#weekend-estimator">Weekend trip cost calculator</a> · '
        + '<a href="#state-finder">All 50 states explorer</a> · '
        + '<a href="#free-day-highlights">2027 free-day highlights</a> · '
        + '<a href="#related-tools">Tide predictor &amp; timeline</a> · '
        + '<a href="#license-finder-faq">Questions</a></nav>'
        + '<aside class="geo-answer-box" aria-label="Quick 2027 US fishing license answer"><p>'
        + f'<strong>Quick answer:</strong> Across all <strong>50 US states</strong>, the median 2026–2027 resident annual fishing license is '
        + f'<strong>{fmt_usd(med_res_ann)}</strong>, the median non-resident 3-day weekend pass is <strong>{fmt_usd(med_nr3)}</strong>, '
        + f'and the median non-resident annual license is <strong>{fmt_usd(med_nr_ann)}</strong> '
        + f'(ranging from <strong>{fmt_usd(min_nr_ann["nrAnnual"])}</strong> in {E(min_nr_ann["name"])} to '
        + f'<strong>{fmt_usd(max_nr_ann["nrAnnual"])}</strong> in {E(max_nr_ann["name"])}). '
        + f'<strong>{len(free_states)} states</strong> offer Free Fishing Days ({len(pub_2027)} have published exact 2027 dates; '
        + f'{len(open_visitors)} open free days to non-resident visitors; Alaska and Hawaii list no statewide adult free day). '
        + 'Every fee and rule below links directly to its official state DNR or Fish &amp; Wildlife agency.'
        + '</p></aside>'
        + '<div class="ffd-kpis">'
        + f'<div class="ffd-kpi"><span>US States Covered</span><strong>50 / 50</strong><small>{inland_count} freshwater-only · {coastal_count} coastal (fresh + salt)</small></div>'
        + f'<div class="ffd-kpi"><span>Non-Res Weekend Median</span><strong>{fmt_usd(med_nr3)}</strong><small>3-day tourist pass incl. mandatory stamps</small></div>'
        + f'<div class="ffd-kpi"><span>Non-Res Annual Median</span><strong>{fmt_usd(med_nr_ann)}</strong><small>{fmt_usd(min_nr_ann["nrAnnual"])} ({E(min_nr_ann["code"])}) to {fmt_usd(max_nr_ann["nrAnnual"])} ({E(max_nr_ann["code"])})</small></div>'
        + f'<div class="ffd-kpi"><span>2027 Free Fishing Days</span><strong>{len(free_states)} States</strong><small>{len(pub_2027)} exact 2027 dates live · {len(open_visitors)} open to visitors</small></div>'
        + '</div>'
        # Inline Weekend Trip License Cost Estimator
        + '<section id="weekend-estimator" class="ffd-shell" data-ffd-app aria-label="Calculate Weekend Trip License Cost">'
        + '<span class="eyebrow">INLINE GROUP BUDGET ESTIMATOR · 1–6 ANGLERS</span>'
        + '<h2 style="margin:.25rem 0 .45rem">Calculate Weekend Trip License Cost</h2>'
        + '<p class="small" style="margin:0 0 1rem">Pick your destination state, party size (1–6 adult anglers), residency, and trip length—or check whether a 2027 Free Fishing Day drops your base permit cost to $0.</p>'
        + '<div class="ffd-est-grid">'
        + '<form class="ffd-est-form" id="ffd-estimator-form" aria-label="Weekend trip license cost inputs">'
        + '<div class="ffd-field"><label for="ffd-est-state">1. Destination State (All 50 States)</label>'
        + f'<select id="ffd-est-state" name="state">{state_opts_html}</select></div>'
        + '<div class="ffd-field"><span class="ffd-field-label" id="ffd-anglers-lbl">2. Adult Anglers (1–6)</span>'
        + '<div class="ffd-seg" role="group" aria-labelledby="ffd-anglers-lbl">'
        + '<button type="button" data-ffd-anglers="1" aria-pressed="false">1</button>'
        + '<button type="button" data-ffd-anglers="2" class="is-active" aria-pressed="true">2</button>'
        + '<button type="button" data-ffd-anglers="3" aria-pressed="false">3</button>'
        + '<button type="button" data-ffd-anglers="4" aria-pressed="false">4</button>'
        + '<button type="button" data-ffd-anglers="5" aria-pressed="false">5</button>'
        + '<button type="button" data-ffd-anglers="6" aria-pressed="false">6</button>'
        + '</div></div>'
        + '<div class="ffd-field"><span class="ffd-field-label" id="ffd-res-lbl">3. Residency</span>'
        + '<div class="ffd-seg two" role="group" aria-labelledby="ffd-res-lbl">'
        + '<button type="button" data-ffd-res="non-resident" class="is-active" aria-pressed="true">Non-Resident (Visiting)</button>'
        + '<button type="button" data-ffd-res="resident" aria-pressed="false">State Resident</button>'
        + '</div></div>'
        + '<div class="ffd-field"><span class="ffd-field-label" id="ffd-term-lbl">4. Trip Length</span>'
        + '<div class="ffd-seg three" role="group" aria-labelledby="ffd-term-lbl">'
        + '<button type="button" data-ffd-term="weekend" class="is-active" aria-pressed="true">Weekend (1–3d)</button>'
        + '<button type="button" data-ffd-term="week" aria-pressed="false">Week (4–7d)</button>'
        + '<button type="button" data-ffd-term="annual" aria-pressed="false">Annual Pass</button>'
        + '</div></div>'
        + '<label class="ffd-check" for="ffd-est-freeday">'
        + '<input type="checkbox" id="ffd-est-freeday" name="freeday"> Fishing on this state’s 2027 Free Fishing Day?</label>'
        + '</form>'
        + '<div class="ffd-est-card" aria-live="polite">'
        + '<span class="ffd-est-eyebrow" data-ffd-est-eyebrow>FLORIDA · 2 NON-RESIDENT ANGLERS · WEEKEND (1–3D)</span>'
        + '<div class="ffd-est-total-row">'
        + '<div class="ffd-est-total" data-ffd-est-total>$34</div>'
        + '<div class="ffd-est-per" data-ffd-est-per>$17 / angler</div>'
        + '</div>'
        + '<p class="ffd-est-pass" data-ffd-est-pass>Recommended pass: <strong>Non-resident freshwater 3-day</strong> ($17 each). Compare with Annual ($47 each).</p>'
        + '<div class="ffd-est-meta">'
        + '<div data-ffd-est-breakeven><strong>Annual break-even:</strong> 3 weekend trips ($51/angler) exceed the $47 annual license.</div>'
        + '<div data-ffd-est-freeday-note><strong>2027 Free Fishing Days:</strong> First consecutive Saturday and Sunday in April (freshwater), June (saltwater), Sept &amp; Nov — open to non-residents.</div>'
        + '<div data-ffd-est-exempt><strong>Youth &amp; Senior exemptions:</strong> Children under 16 fish free (residents &amp; non-residents); FL residents 65+ exempt.</div>'
        + '</div>'
        + '<div class="ffd-est-actions">'
        + '<a class="btn btn-light" data-ffd-est-buy href="https://gooutdoorsflorida.com/" target="_blank" rel="noopener noreferrer">Official State Buy Portal ↗</a>'
        + '<a class="btn btn-ghost" data-ffd-est-guide href="/fishing-licenses/us-florida/">Full State Rules →</a>'
        + '<button type="button" class="btn btn-ghost" data-ffd-copy-budget>Copy Trip Budget</button>'
        + '</div>'
        + '<p class="small" data-ffd-est-status role="status" aria-live="polite" style="margin:.6rem 0 0;color:#cbd5e1">Official agency fees exclude optional species stamps (trout, salmon, reef fish) and vendor convenience fees where noted.</p>'
        + '</div>'
        + '</div>'
        + '</section>'
        # Interactive 50-State Explorer
        + '<section id="state-finder" class="ffd-shell" aria-label="Interactive 50-state fishing license and free fishing day explorer">'
        + '<span class="eyebrow">INSTANT 50-STATE DIRECTORY &amp; FILTER</span>'
        + '<h2 style="margin:.25rem 0 .45rem">Filter All 50 States: Fees, 2027 Free Fishing Days &amp; Exemptions</h2>'
        + '<p class="small" style="margin:0 0 1rem">Filter by state, freshwater vs. saltwater access, US region, or 2027 free-day publication status. Click <strong>Estimate Trip Cost →</strong> on any state to calculate your 1–6 angler group total above.</p>'
        + '<div class="ffd-filter-bar">'
        + '<div class="ffd-field"><label for="ffd-search">Instant Search (state, code, date, agency)</label>'
        + '<input id="ffd-search" type="search" placeholder="Try Florida, TX, June, Montana, trout…" autocomplete="off"></div>'
        + '<div class="ffd-field"><label for="ffd-jump-state">State Selector</label>'
        + f'<select id="ffd-jump-state">{jump_opts_html}</select></div>'
        + '<div class="ffd-field"><label for="ffd-region">US Region</label>'
        + '<select id="ffd-region">'
        + '<option value="all">All US Regions (50)</option>'
        + '<option value="Northeast">Northeast</option>'
        + '<option value="Southeast">Southeast</option>'
        + '<option value="Midwest">Midwest</option>'
        + '<option value="Southwest">Southwest</option>'
        + '<option value="West">West</option>'
        + '</select></div>'
        + '</div>'
        + '<div class="ffd-pills" role="group" aria-label="Filter states by water type">'
        + '<span class="ffd-field-label" style="margin-right:.2rem">Water Type:</span>'
        + '<button type="button" class="ffd-pill is-active" data-ffd-water="all" aria-pressed="true">All Waters (50)</button>'
        + f'<button type="button" class="ffd-pill" data-ffd-water="freshwater" aria-pressed="false">Freshwater Only ({inland_count})</button>'
        + f'<button type="button" class="ffd-pill" data-ffd-water="saltwater" aria-pressed="false">Saltwater / Coastal ({coastal_count})</button>'
        + f'<button type="button" class="ffd-pill" data-ffd-water="both" aria-pressed="false">Both Fresh &amp; Salt ({coastal_count})</button>'
        + '</div>'
        + '<div class="ffd-pills">'
        + '<label class="ffd-check" for="ffd-only-2027"><input type="checkbox" id="ffd-only-2027"> 2027 free dates published only</label>'
        + '<label class="ffd-check" for="ffd-only-visitors"><input type="checkbox" id="ffd-only-visitors"> Free days open to non-residents</label>'
        + '<button type="button" class="ffd-pill" id="ffd-reset" style="margin-left:auto">Reset All Filters</button>'
        + '</div>'
        + '<div class="ffd-toolbar">'
        + '<strong id="ffd-count" role="status" aria-live="polite">Showing 50 of 50 US states</strong>'
        + '<span>Sorted A–Z · Official state agency verification dates shown per row</span>'
        + '</div>'
        + '<div class="ffd-table-wrap" role="region" tabindex="0" aria-label="All 50 US states fishing license fees and 2027 free fishing days">'
        + '<table class="ffd-table" id="ffd-table"><thead><tr>'
        + '<th scope="col">State &amp; Water</th>'
        + '<th scope="col">2026–2027 Resident Annual</th>'
        + '<th scope="col">Non-Resident Annual</th>'
        + '<th scope="col">Non-Res 1–7 Day Tourist</th>'
        + '<th scope="col">2027 Free Fishing Days</th>'
        + '<th scope="col">Youth/Senior Exemptions &amp; Official Source</th>'
        + '</tr></thead><tbody>'
        + ''.join(rows_html)
        + '</tbody></table></div>'
        + '<div class="ffd-empty" id="ffd-empty" hidden>'
        + '<p><strong>No US states match that exact filter combination.</strong></p>'
        + '<button type="button" class="btn outline" id="ffd-empty-reset">Reset All Filters</button>'
        + '</div>'
        + '</section>'
        # 2027 Free-Day Highlights
        + '<section id="free-day-highlights">'
        + f'<h2>Published 2027 Free Fishing Days Highlights ({len(pub_2027)} States Live)</h2>'
        + f'<p>{len(pub_2027)} state agencies have already published exact 2027 Free Fishing Day dates, while the remaining {len(free_states) - len(pub_2027)} participating states follow recurring statutory weekends (most commonly the first or second full weekend of June during National Fishing and Boating Week). Alaska and Hawaii do not hold a statewide adult free fishing day, though both offer statutory youth, senior, or resident marine exemptions.</p>'
        + f'<div class="ffd-note-grid">{pub27_cards}</div>'
        + '<p class="small" style="margin:.9rem 0 0">Verification note: Free Fishing Days waive base fishing licenses only—always confirm trout stamps, salmon/sturgeon harvest record cards, bag/size limits, and state park parking fees on the official agency notice before fishing.</p>'
        + '</section>'
        # Cross-links
        + '<section id="related-tools"><h2>Pair Your License With Live Bite Physics &amp; 2026–2030 Marine Data</h2>'
        + '<div class="ffd-note-grid">'
        + '<article class="ffd-note-card"><span class="eyebrow">BITE PHYSICS + EMBED WIDGET</span><h3><a href="/tools/tide-moon-bite-predictor/">Tide, Moon &amp; Current Bite Predictor</a></h3><p>Once your license is sorted, score your 0–100 bite window from moon phase, tidal current, barometer trend, and water temperature—or grab our 1-click free embeddable widget for your fishing blog or club site.</p><a class="link" href="/tools/tide-moon-bite-predictor/">Open Bite Predictor ↗</a></article>'
        + '<article class="ffd-note-card"><span class="eyebrow">OPEN CC-BY-4.0 DATASET</span><h3><a href="/data/2026-2030-fishing-and-marine-timeline/">2026–2030 Fishing &amp; Marine Timeline</a></h3><p>Track the Dec 31, 2026 RBFF-to-ASA custody transition, Forward-Facing Sonar tournament rules, USGS >68°F Hoot-Owl trout closures, and our 20-species thermal/current matrix in HTML, JSON, and CSV.</p><a class="link" href="/data/2026-2030-fishing-and-marine-timeline/">Open 2026–2030 Timeline ↗</a></article>'
        + '<article class="ffd-note-card"><span class="eyebrow">DEEP-DIVE LICENSE GUIDES</span><h3><a href="/fishing-licenses/">All 191 US &amp; International Licences</a></h3><p>Need Canadian provinces, Mexico CONAPESCA permits, or state-by-state stamp breakdowns? Open our full <a href="/fishing-licenses/non-resident-prices/">50-state non-resident comparator</a>, <a href="/fishing-licenses/free-fishing-days/">free-days calendar</a>, or <a href="/tools/">all Castward calculators</a>.</p><a class="link" href="/fishing-licenses/">Browse Licence Hub ↗</a></article>'
        + '</div></section>'
        # FAQ
        + '<section id="license-finder-faq"><h2>2027 US Fishing License &amp; Free Fishing Day Questions</h2>'
        + faq_html
        + '</section>'
        # Official Sources
        + '<details class="cal-sources"><summary>Official State DNR &amp; Fish &amp; Wildlife Sources (All 50 States)</summary>'
        + f'<ol class="field-sources">{sources_lis}</ol>'
        + f'<p class="small">Dataset reviewed {REVIEWED}. Fees, mandatory conservation/habitat stamps, and 2027 free fishing weekend announcements can change by agency commission vote; confirm directly on the linked state portal before purchasing.</p></details>'
        + f'<script type="application/json" id="ffd-data">{data_json}</script>'
        + '<script type="application/ld+json">'
        + json.dumps(json_ld, ensure_ascii=False).replace('</', '<\\/')
        + '</script></section></div>'
    )

    add(
        PATH,
        '2027 US Fishing License & Free-Fishing-Day Finder (All 50 States) | Castward',
        'Compare all 50 US states: 2026–2027 resident & non-resident fishing license fees, 1-to-7-day tourist permits, 2027 Free Fishing Days, youth/senior exemptions & 1–6 angler trip cost calculator.',
        body,
        'tool',
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'free-fishing-days-2027.js') + '" defer></script>'
    )
    pages[PATH]['ogImage'] = OG_IMAGE
    pages[PATH]['ogImageAlt'] = OG_IMAGE_ALT
    pages[PATH]['modified'] = REVIEWED
    return len(states)
