"""Interactive finder and 50-state agency helpers for /fishing-licenses/free-fishing-days/."""
from html import escape as E
import json
import re

MONTH_ORDER = [
    'january', 'february', 'march', 'april', 'may', 'june',
    'july', 'august', 'september', 'october', 'november', 'december',
]
MONTH_LABELS = {m: m.capitalize() for m in MONTH_ORDER}
_MONTH_MAP = {
    'jan': 'january', 'january': 'january',
    'feb': 'february', 'february': 'february',
    'mar': 'march', 'march': 'march',
    'apr': 'april', 'april': 'april',
    'may': 'may',
    'jun': 'june', 'june': 'june',
    'jul': 'july', 'july': 'july',
    'aug': 'august', 'august': 'august',
    'sep': 'september', 'sept': 'september', 'september': 'september',
    'oct': 'october', 'october': 'october',
    'nov': 'november', 'november': 'november',
    'dec': 'december', 'december': 'december',
}
_MONTH_RE = re.compile(
    r'\b(january|february|march|april|may|june|july|august|september|october|november|december'
    r'|jan\.?|feb\.?|mar\.?|apr\.?|jun\.?|jul\.?|aug\.?|sept\.?|sep\.?|oct\.?|nov\.?|dec\.?)\b',
    re.I,
)

# Live-verified 2026-12-11 agency overrides scoped strictly to /fishing-licenses/free-fishing-days/
# so protected indexed state/hub pages remain untouched during their cooldown window.
FREE_DAY_UPDATES = {
    'us-tennessee': {
        'dates2027': 'Saturday, June 12, 2027 (Bobby Wilson Free Fishing Day); youth 15 and under June 12–18, 2027',
        'nonResidents': 'yes',
        'notes': 'Public waters, TWRA-owned lakes, and state park facilities; private pay lakes may still charge.',
        'source': 'https://www.tn.gov/twra/fishing.html',
        'checked': '2026-12-11',
    },
}

NO_STATEWIDE_FREE_DAY = [
    {
        'id': 'us-alaska',
        'name': 'Alaska',
        'path': '/fishing-licenses/us-alaska/',
        'summary': (
            'Alaska does not list a general adult statewide free fishing day. '
            'Residents age 18 or older and non-residents age 16 or older need a sport fishing license. '
            'Resident children under 18, non-resident children under 16, and eligible Alaska resident seniors (60+) '
            'or disabled veterans holding a free ADF&G Identification Card do not pay for a license; '
            'species with annual harvest limits still require a free Sport Fishing Harvest Record Card.'
        ),
        'sources': [
            ('https://www.adfg.alaska.gov/index.cfm?adfg=sportlicense.main', 'Alaska Department of Fish and Game: sport fishing licenses'),
        ],
        'checked': '2026-12-11',
    },
    {
        'id': 'us-hawaii',
        'name': 'Hawaii',
        'path': '/fishing-licenses/us-hawaii/',
        'summary': (
            'Hawaii does not list a statewide free fishing day. '
            'Hawaii residents do not need a general marine fishing license for ocean fishing, '
            'while non-residents age 15 or older need a Nonresident Recreational Marine Fishing License. '
            'Freshwater game fishing requires a license. Seniors age 65 or older get it free, and children under 9 may fish without one when a licensed angler is with them.'
        ),
        'sources': [
            ('https://dlnr.hawaii.gov/dar/fishing/freshwater-game-fishing-license/', 'Hawaii DLNR DAR: freshwater game fishing license'),
            ('https://dlnr.hawaii.gov/dar/fishing/fishing-regulations/', 'Hawaii DLNR DAR: marine fishing regulations'),
            ('https://dlnr.hawaii.gov/dar/fishing/fishing-regulations/special-provisions-licenses-and-permits/', 'Hawaii DLNR DAR: license special provisions'),
        ],
        'checked': '2026-12-11',
    },
]


def apply_updates(rows):
    """Return shallow copies of freeDays rows with verified updates merged in."""
    out = []
    for r in rows:
        upd = FREE_DAY_UPDATES.get(r['id'])
        if upd:
            copy = dict(r)
            merged_fd = dict(r['freeDays'])
            merged_fd.update(upd)
            copy['freeDays'] = merged_fd
            out.append(copy)
        else:
            out.append(r)
    return out


def extract_published_months(dates2027='', dates2026=''):
    """Extract sorted unique month slugs strictly from published 2027/2026 date strings."""
    found = set()
    for text in (dates2027 or '', dates2026 or ''):
        for match in _MONTH_RE.finditer(text):
            token = match.group(1).lower().rstrip('.')
            if token in _MONTH_MAP:
                found.add(_MONTH_MAP[token])
    return [m for m in MONTH_ORDER if m in found]


def render_finder(rows):
    """Render the interactive US Free Fishing Days Finder controls, status bar, empty state, and schema."""
    present_months = set()
    for r in rows:
        f = r['freeDays']
        present_months.update(extract_published_months(f.get('dates2027', ''), f.get('dates2026', '')))
    month_opts = ['<option value="">All months</option>']
    for m in MONTH_ORDER:
        if m in present_months:
            month_opts.append(f'<option value="{m}">{MONTH_LABELS[m]}</option>')
    month_opts.append('<option value="none">No specific date listed</option>')

    controls = (
        '<link rel="stylesheet" href="/assets/free-days.css">'
        '<form class="fd-controls" id="fd-controls" role="search" aria-label="Filter US free fishing days">'
        '<div class="fd-grid">'
        '<label for="fd-search"><span>State</span>'
        '<input id="fd-search" type="search" placeholder="Texas, Michigan, Florida" autocomplete="off" data-free-q></label>'
        '<label for="fd-month"><span>Published month</span>'
        '<select id="fd-month" data-free-m>' + ''.join(month_opts) + '</select></label>'
        '<label for="fd-visitor"><span>Visitor access</span>'
        '<select id="fd-visitor" data-free-v>'
        '<option value="">All states</option>'
        '<option value="yes">Open to visitors</option>'
        '<option value="no">Residents only</option>'
        '<option value="unknown">Confirm with agency</option>'
        '</select></label>'
        '</div>'
        '<div class="fd-bar">'
        '<label class="fd-check" for="fd-2027"><input id="fd-2027" type="checkbox" data-free-27> 2027 dates published only</label>'
        '<div class="fd-actions">'
        '<button type="button" class="btn fd-btn-secondary" id="fd-reset" data-free-reset>Reset filters</button>'
        '<button type="button" class="btn fd-btn-secondary" id="fd-print" data-free-print>Print table</button>'
        '</div></div>'
        '<p class="fd-status" id="fd-status" role="status" aria-live="polite" data-free-status>'
        f'Showing {len(rows)} of {len(rows)} states with free fishing days.</p>'
        '<noscript><p class="fd-status">JavaScript is off. All 48 states with free fishing days are shown in the table below.</p></noscript>'
        '</form>'
    )
    empty_state = (
        '<div class="fd-empty" id="fd-empty" data-free-empty hidden>'
        '<p>No states match the selected filters. Month filtering uses published 2027 and 2026 dates only.</p>'
        '<button type="button" class="btn fd-btn-secondary" id="fd-empty-reset" data-free-reset>Reset filters</button>'
        '</div>'
    )
    schema = {
        '@context': 'https://schema.org',
        '@type': 'WebApplication',
        'name': 'US Free Fishing Days Finder',
        'applicationCategory': 'UtilitiesApplication',
        'operatingSystem': 'Any',
        'isAccessibleForFree': True,
        'description': (
            'Filter 48 US states with free fishing days by state name, published month, '
            'visitor eligibility, and 2027 publication status, with official state agency links '
            'and exemption details for Alaska and Hawaii.'
        ),
    }
    footer_assets = (
        '<script src="/assets/free-days.js" defer></script>'
        '<script type="application/ld+json">'
        + json.dumps(schema, ensure_ascii=False).replace('</', '<\\/')
        + '</script>'
    )
    return controls, empty_state, footer_assets


def render_no_free_day_section():
    """Render sourced agency cards for Alaska and Hawaii."""
    cards = []
    for item in NO_STATEWIDE_FREE_DAY:
        src_links = ' · '.join(
            f'<a class="link" href="{E(url, quote=True)}" rel="noopener noreferrer">{E(label)}</a>'
            for url, label in item['sources']
        )
        cards.append(
            f'<article class="fd-note-card">'
            f'<h3><a class="link" href="{E(item["path"], quote=True)}">{E(item["name"])}</a></h3>'
            f'<p>{E(item["summary"])}</p>'
            f'<p class="small">{src_links} · Checked {E(item["checked"])}</p>'
            f'</article>'
        )
    return (
        '<section class="lic-step" id="states-without-free-days">'
        '<h2>States without a statewide free fishing day (2)</h2>'
        '<div class="fd-note-grid">' + ''.join(cards) + '</div>'
        '</section>'
    )


def extra_source_items():
    """Return (url, label) tuples for Alaska and Hawaii agency citations."""
    out = []
    for item in NO_STATEWIDE_FREE_DAY:
        out.extend(item['sources'])
    return out
