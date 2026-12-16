"""Interactive US Non-Resident Fishing License Cost Calculator & 50-State Comparator
for /fishing-licenses/non-resident-prices/.
All fees, license labels, expiration types, and agency links come strictly from src/licenses.json.
"""
from html import escape as E
import json
import re


def classify_expiry(ann):
    """Classify an annual non-resident licence expiration rule from its duration string."""
    dur = (ann or {}).get('duration') or ''
    if re.search(r'december 31|calendar year', dur, re.I):
        return 'calendar'
    if re.search(r'^(365 days|1 year|12 months)$', dur.strip(), re.I):
        return 'rolling'
    return 'fixed'


def build_state_payload(rows, page_path_fn):
    """Build deterministic JSON records for all states from compare_rows(recs)."""
    out = []
    for x in rows:
        r = x['r']
        d3 = x['d3']
        d7 = x['d7']
        yr = x['year']
        ann = x['ann']
        expiry = classify_expiry(ann)
        out.append({
            'id': r['id'],
            'name': r['name'],
            'path': page_path_fn(r),
            'buyUrl': r.get('buyUrl') or (r.get('sources') or [{}])[0].get('url') or '',
            'agency': (r.get('authority') or {}).get('name') or (r['name'] + ' fish and wildlife agency'),
            'checked': r.get('checked') or '',
            'expiry': expiry,
            'expiryLabel': (ann or {}).get('duration') or 'See state rules',
            'd3': {
                'price': d3[0],
                'label': d3[1],
                'notes': list(d3[2]),
            } if d3 else None,
            'd7': {
                'price': d7[0],
                'label': d7[1],
                'notes': list(d7[2]),
            } if d7 else None,
            'year': {
                'price': yr[0],
                'label': yr[1]['name'],
                'notes': [f'Includes required {a["name"]} (${a["price"]:g})' for a in yr[2]],
            } if yr else None,
        })
    return out


def render_calculator(rows, page_path_fn, usd_fn):
    """Render the above-the-fold Trip Cost Calculator, 50-state filter bar, empty state, and WebApplication JSON-LD."""
    payload = build_state_payload(rows, page_path_fn)
    state_opts_a = ''.join(
        f'<option value="{E(s["id"], quote=True)}">{E(s["name"])}</option>'
        for s in payload
    )
    state_opts_b = '<option value="">None (single state)</option>' + state_opts_a

    # Default initial readout (first state alphabetically) so SSR HTML is useful before JS runs
    first = payload[0] if payload else None
    if first and first['d3']:
        init_price = usd_fn(first['d3']['price'])
        init_note = f' ({first["d3"]["label"]})'
        init_readout = (
            f'<strong>{E(first["name"])} · 3-day weekend: {E(init_price)}</strong>{E(init_note)} '
            f'— <a class="link" href="{E(first["path"], quote=True)}">Full {E(first["name"])} rules &amp; stamps</a>.'
        )
    else:
        init_readout = 'Select any US state and trip length to see the lowest adult non-resident base license cost.'

    widget = (
        '<link rel="stylesheet" href="/assets/non-resident-finder.css">'
        '<section class="nr-tool" id="nr-calculator" aria-label="US non-resident fishing license cost calculator">'
        '<div class="nr-tool-head">'
        '<h2>Calculate your out-of-state license cost</h2>'
        '<p class="nr-sub">Pick a state and trip length to see the lowest adult non-resident base license price from official agency schedules, or compare two states side by side.</p>'
        '</div>'
        '<form class="nr-calc-form" id="nr-calc-form">'
        '<div class="nr-grid">'
        '<label for="nr-state"><span>Destination state</span>'
        f'<select id="nr-state" data-nr-state>{state_opts_a}</select></label>'
        '<label for="nr-days"><span>Trip length</span>'
        '<select id="nr-days" data-nr-days>'
        '<option value="d3">3-day weekend</option>'
        '<option value="d7">7-day week</option>'
        '<option value="year">Full year (annual)</option>'
        '</select></label>'
        '<label for="nr-state-b"><span>Compare with a second state</span>'
        f'<select id="nr-state-b" data-nr-state-b>{state_opts_b}</select></label>'
        '</div>'
        f'<div class="nr-result" id="nr-result" role="status" aria-live="polite" data-nr-result>{init_readout}</div>'
        '</form>'
        '<form class="nr-filter-form" id="nr-filter-form" role="search" aria-label="Filter and sort 50-state non-resident table">'
        '<div class="nr-filter-grid">'
        '<label for="nr-search"><span>Filter state</span>'
        '<input id="nr-search" type="search" placeholder="Florida, Montana, Texas" autocomplete="off" data-nr-q></label>'
        '<label for="nr-budget"><span>Budget cap</span>'
        '<select id="nr-budget" data-nr-budget>'
        '<option value="">Any price</option>'
        '<option value="d3-25">Under $25 (3-day weekend)</option>'
        '<option value="d7-40">Under $40 (7-day week)</option>'
        '<option value="year-60">Under $60 (full year)</option>'
        '</select></label>'
        '<label for="nr-expiry"><span>Annual expiry rule</span>'
        '<select id="nr-expiry" data-nr-expiry>'
        '<option value="">All expiry types</option>'
        '<option value="rolling">Rolling 12 months / 365 days</option>'
        '<option value="calendar">Calendar year (ends Dec 31)</option>'
        '<option value="fixed">Fixed licence year (other date)</option>'
        '</select></label>'
        '<label for="nr-sort"><span>Sort table</span>'
        '<select id="nr-sort" data-nr-sort>'
        '<option value="name-asc">State (A–Z)</option>'
        '<option value="d3-asc">Cheapest 3-day weekend</option>'
        '<option value="d7-asc">Cheapest 7-day week</option>'
        '<option value="year-asc">Cheapest full year</option>'
        '<option value="year-desc">Highest full year</option>'
        '</select></label>'
        '</div>'
        '<div class="nr-bar">'
        f'<p class="nr-status" id="nr-status" role="status" aria-live="polite" data-nr-status>Showing {len(payload)} of {len(payload)} states.</p>'
        '<div class="nr-actions">'
        '<button type="button" class="btn nr-btn-secondary" id="nr-reset" data-nr-reset>Reset filters</button>'
        '<button type="button" class="btn nr-btn-secondary" id="nr-print" data-nr-print>Print table</button>'
        '</div></div>'
        '<noscript><p class="nr-status">JavaScript is off. All 50 states are listed in the official price table below.</p></noscript>'
        '</form>'
        '</section>'
    )

    empty_state = (
        '<div class="nr-empty" id="nr-empty" data-nr-empty hidden>'
        '<p>No states match the selected price cap and expiry filters.</p>'
        '<button type="button" class="btn nr-btn-secondary" id="nr-empty-reset" data-nr-reset>Reset filters</button>'
        '</div>'
    )

    schema = {
        '@context': 'https://schema.org',
        '@type': 'WebApplication',
        'name': 'US Non-Resident Fishing License Cost Calculator',
        'url': 'https://castward.app/fishing-licenses/non-resident-prices/',
        'applicationCategory': 'UtilitiesApplication',
        'operatingSystem': 'Any',
        'isAccessibleForFree': True,
        'description': (
            'Compare adult non-resident fishing license costs across all 50 US states for 3-day weekend, '
            '7-day week, and full-year trips, filter by budget cap and annual expiry rule, and compare '
            'two states side by side using official state fish and wildlife agency fee schedules.'
        ),
    }

    footer_assets = (
        '<script id="nr-data" type="application/json">'
        + json.dumps(payload, ensure_ascii=False).replace('</', '<\\/')
        + '</script>'
        '<script src="/assets/non-resident-finder.js" defer></script>'
        '<script type="application/ld+json">'
        + json.dumps(schema, ensure_ascii=False).replace('</', '<\\/')
        + '</script>'
    )
    return widget, empty_state, footer_assets
