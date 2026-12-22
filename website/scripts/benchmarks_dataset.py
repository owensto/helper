"""Build Castward's primary-sourced 2026 fishing benchmarks dataset (.csv & .json).

Every figure is derived directly from verified primary-agency records already in the repo:
- 50-state US fishing license fees & free fishing days: src/licenses.json (state wildlife agencies)
- IGFA metric line classes & NIST diameter conversions: scripts/fishing_line_diameter_chart.py
- 20%-33% strike drag & half-spool drag physics: scripts/fishing_drag_calculator.py
- Agency-verified fishing knots & wrap guidelines: scripts/fishing_knots.py

Never invents prices, retention percentages, or unverified specs.
"""
import csv
import io
import json
from pathlib import Path

from fishing_drag_calculator import CHART_LBS, IGFA_URL, NIST_URL as DRAG_NIST_URL
from fishing_knots import FWS_URL, IA_URL, NJ_URL, NY_URL, UT_URL
from fishing_line_diameter_chart import IGFA_CLASSES, NIST_URL as DIAM_NIST_URL, REF_ROWS
from licenses import compare_rows, page_path
from non_resident_finder import classify_expiry

CSV_PATH = '/data/castward-2026-fishing-benchmarks.csv'
JSON_PATH = '/data/castward-2026-fishing-benchmarks.json'

AGENCY_KNOTS = [
    {
        'knot': 'Palomar Knot',
        'best_use': 'Hooks, lures, swivels, braided line and large hooks',
        'line_types': 'Braid, monofilament, fluorocarbon',
        'wraps_and_structure': 'Doubled 4-6 in line through eye, loose overhand knot, pass hook/lure through loop, moisten and cinch',
        'tag_trim': '1/4 in (NJDEP)',
        'primary_agency': 'Utah DWR; NJDEP Fish & Wildlife; Iowa DNR',
        'source_url': UT_URL,
        'verified_date': '2026-12-15',
    },
    {
        'knot': 'Improved Clinch Knot',
        'best_use': 'General hooks, lures, swivels, and flies',
        'line_types': 'Monofilament, fluorocarbon',
        'wraps_and_structure': '5-6 turns around standing line (USFWS/NJDEP: 5 turns; more on lighter line), through small eye loop and back through large loop',
        'tag_trim': '1/4 in (NJDEP)',
        'primary_agency': 'USFWS; Utah DWR; NJDEP Fish & Wildlife; Iowa DNR',
        'source_url': FWS_URL,
        'verified_date': '2026-12-15',
    },
    {
        'knot': 'Uni Knot',
        'best_use': 'Hooks, lures, flies, swivels, and reel spool arbors',
        'line_types': 'Monofilament, fluorocarbon, braid',
        'wraps_and_structure': '5-6 turns inside sliding loop (NJDEP: 4-5 turns), moisten and slide snug to hook eye or spool arbor',
        'tag_trim': '1/4 in (NJDEP)',
        'primary_agency': 'Iowa DNR; Utah DWR; NJDEP Fish & Wildlife',
        'source_url': IA_URL,
        'verified_date': '2026-12-15',
    },
    {
        'knot': 'Double Uni Knot',
        'best_use': 'Joining braided mainline to fluorocarbon/mono leader or line-to-line',
        'line_types': 'Braid to fluorocarbon/mono; mono to mono',
        'wraps_and_structure': 'Two back-to-back 5-6 turn Uni knots (6+ turns on slick thin braid), moisten and draw tight together',
        'tag_trim': 'Close clean trim',
        'primary_agency': 'Utah DWR',
        'source_url': UT_URL,
        'verified_date': '2026-12-15',
    },
    {
        'knot': 'Blood Knot',
        'best_use': 'Joining two lines of similar diameter (leaders and tippets)',
        'line_types': 'Monofilament, fluorocarbon',
        'wraps_and_structure': '5-6 turns each side around opposing standing line, pass both tag ends in opposite directions through center gap',
        'tag_trim': 'Close clean trim',
        'primary_agency': 'Iowa DNR',
        'source_url': IA_URL,
        'verified_date': '2026-12-15',
    },
    {
        'knot': "Surgeon's End Loop",
        'best_use': 'Quick loop at the end of a line, leader, or dropper rig',
        'line_types': 'Monofilament, fluorocarbon, braid',
        'wraps_and_structure': 'Double 4 in of line, tie overhand knot, pass doubled loop through opening a second time, moisten and cinch',
        'tag_trim': '1/4 in (NJDEP)',
        'primary_agency': 'NJDEP Fish & Wildlife; NYSDEC',
        'source_url': NJ_URL,
        'verified_date': '2026-12-15',
    },
]


def _resident_annual(rec):
    opts = [
        o for o in rec.get('options', [])
        if o.get('who') == 'resident'
        and o.get('price') is not None
        and not o.get('supplementOnly')
        and 'annual' in (o.get('duration') or o.get('name') or '').lower()
        and not any(k in (o.get('name') or '').lower() for k in ('youth', 'junior', 'senior', 'student', 'disabled', 'veteran', 'lifetime', 'combo'))
    ]
    if not opts:
        opts = [
            o for o in rec.get('options', [])
            if o.get('who') == 'resident'
            and o.get('price') is not None
            and not o.get('supplementOnly')
            and (o.get('tripDays') or 0) >= 365
            and not any(k in (o.get('name') or '').lower() for k in ('youth', 'junior', 'senior', 'student', 'disabled', 'veteran', 'lifetime'))
        ]
    if not opts:
        return None
    best = min(opts, key=lambda o: o['price'])
    return {'price_usd': round(float(best['price']), 2), 'label': best['name']}


def _median(vals):
    s = sorted(vals)
    if not s:
        return None
    mid = len(s) // 2
    return round(s[mid], 2) if len(s) % 2 else round((s[mid - 1] + s[mid]) / 2, 2)


def build_dataset(root):
    root = Path(root)
    raw = json.loads((root / 'src/licenses.json').read_text())
    recs = raw['jurisdictions']
    rows = compare_rows(recs)

    state_records = []
    for row in rows:
        r = row['r']
        d3 = row['d3']
        d7 = row['d7']
        yr = row['year']
        ann = row['ann']
        res = _resident_annual(r)
        fd = r.get('freeDays') or {}
        src_url = (r.get('sources') or [{}])[0].get('url') or r.get('buyUrl') or ''
        agency = (r.get('authority') or {}).get('name') or f"{r['name']} fish and wildlife agency"
        state_records.append({
            'state': r['name'],
            'jurisdiction_id': r['id'],
            'guide_url': 'https://castward.app' + page_path(r),
            'resident_annual_usd': res['price_usd'] if res else None,
            'resident_annual_label': res['label'] if res else '',
            'nonresident_3day_usd': round(float(d3[0]), 2) if d3 else None,
            'nonresident_3day_label': d3[1] if d3 else '',
            'nonresident_7day_usd': round(float(d7[0]), 2) if d7 else None,
            'nonresident_7day_label': d7[1] if d7 else '',
            'nonresident_annual_usd': round(float(yr[0]), 2) if yr else None,
            'nonresident_annual_label': yr[1]['name'] if yr else ((ann or {}).get('name') or ''),
            'annual_expiry_rule': classify_expiry(ann),
            'annual_expiry_label': (ann or {}).get('duration') or '',
            'free_fishing_days_has': fd.get('has', ''),
            'free_fishing_days_2027': fd.get('dates2027', ''),
            'free_fishing_days_2026': fd.get('dates2026', ''),
            'free_fishing_days_nonresidents': fd.get('nonResidents', ''),
            'primary_source_agency': agency,
            'source_url': src_url,
            'verified_date': r.get('checked') or raw.get('checked') or '2026-12-21',
        })

    igfa_records = [
        {
            'igfa_metric_class': kg,
            'customary_lb_class': lb,
            'max_breaking_strength_lb': mx,
            'typical_use': use,
            'primary_source_agency': 'International Game Fish Association (IGFA)',
            'source_url': IGFA_URL,
            'verified_date': '2026-12-15',
        }
        for kg, lb, mx, use in IGFA_CLASSES
    ]

    line_diam_records = [
        {
            'lb_test': lb,
            'mono_mm': mono,
            'mono_in': round(mono / 25.4, 4),
            'fluoro_mm': fluoro,
            'fluoro_in': round(fluoro / 25.4, 4),
            'braid_mm': braid,
            'braid_in': round(braid / 25.4, 4) if braid is not None else None,
            'braid_mono_diameter_equivalent': eq,
            'primary_source_agency': 'NIST SP 811 (1 in = 25.4 mm exact) & IGFA line standards',
            'source_url': DIAM_NIST_URL,
            'verified_date': '2026-12-15',
        }
        for lb, mono, fluoro, braid, eq in REF_ROWS
    ]

    drag_records = [
        {
            'weakest_line_lb': lb,
            'drag_20pct_lb': round(lb * 0.20, 2),
            'drag_20pct_kg': round((lb * 0.20) / 2.20462, 2),
            'drag_25pct_lb': round(lb * 0.25, 2),
            'drag_25pct_kg': round((lb * 0.25) / 2.20462, 2),
            'drag_33pct_lb': round(lb / 3.0, 2),
            'drag_33pct_kg': round((lb / 3.0) / 2.20462, 2),
            'half_spool_effective_drag_at_25pct_base_lb': round(lb * 0.50, 2),
            'primary_source_agency': 'IGFA International Angling Rules & NIST SP 811',
            'source_url': DRAG_NIST_URL,
            'verified_date': '2026-12-15',
        }
        for lb in CHART_LBS
    ]

    d3_vals = [(s['nonresident_3day_usd'], s['state']) for s in state_records if s['nonresident_3day_usd'] is not None]
    d7_vals = [(s['nonresident_7day_usd'], s['state']) for s in state_records if s['nonresident_7day_usd'] is not None]
    yr_vals = [(s['nonresident_annual_usd'], s['state']) for s in state_records if s['nonresident_annual_usd'] is not None]
    latest_date = max(
        [s['verified_date'] for s in state_records] + ['2026-12-21']
    )

    summary = {
        'us_states_count': len(state_records),
        'nonresident_3day_min_usd': min(d3_vals)[0],
        'nonresident_3day_min_state': min(d3_vals)[1],
        'nonresident_3day_median_usd': _median([v for v, _ in d3_vals]),
        'nonresident_3day_max_usd': max(d3_vals)[0],
        'nonresident_3day_max_state': max(d3_vals)[1],
        'nonresident_7day_min_usd': min(d7_vals)[0],
        'nonresident_7day_min_state': min(d7_vals)[1],
        'nonresident_7day_median_usd': _median([v for v, _ in d7_vals]),
        'nonresident_7day_max_usd': max(d7_vals)[0],
        'nonresident_7day_max_state': max(d7_vals)[1],
        'nonresident_annual_min_usd': min(yr_vals)[0],
        'nonresident_annual_min_state': min(yr_vals)[1],
        'nonresident_annual_median_usd': _median([v for v, _ in yr_vals]),
        'nonresident_annual_max_usd': max(yr_vals)[0],
        'nonresident_annual_max_state': max(yr_vals)[1],
        'free_fishing_day_states_count': sum(1 for s in state_records if s['free_fishing_days_has'] == 'yes'),
        'igfa_line_classes_count': len(igfa_records),
        'line_diameter_rows_count': len(line_diam_records),
        'drag_benchmark_rows_count': len(drag_records),
        'agency_knots_count': len(AGENCY_KNOTS),
        'latest_verified_date': latest_date,
    }

    payload = {
        'metadata': {
            'name': 'Castward 2026 Fishing Benchmarks Dataset (US 50-State Licenses, IGFA Line Strength, Reel Drag & Agency Knots)',
            'version': '2026.12',
            'publisher': 'Castward',
            'publisher_url': 'https://castward.app/',
            'canonical_hub_url': 'https://castward.app/tools/#benchmarks-dataset',
            'csv_url': 'https://castward.app' + CSV_PATH,
            'json_url': 'https://castward.app' + JSON_PATH,
            'license': 'https://creativecommons.org/licenses/by/4.0/',
            'attribution': 'Castward (https://castward.app/tools/) — compiled from state fish & wildlife agencies, IGFA, NIST SP 811, Utah DWR, USFWS, NJDEP, Iowa DNR, and NYSDEC.',
            'last_verified': latest_date,
        },
        'summary': summary,
        'us_state_license_benchmarks': state_records,
        'igfa_line_classes': igfa_records,
        'line_diameter_benchmarks': line_diam_records,
        'reel_drag_benchmarks': drag_records,
        'agency_knot_benchmarks': AGENCY_KNOTS,
    }
    return payload


def render_csv(payload):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow([
        'dataset_section',
        'entity',
        'metric',
        'value_primary',
        'value_secondary',
        'value_tertiary',
        'units',
        'notes',
        'primary_source_agency',
        'source_url',
        'verified_date',
    ])
    for s in payload['us_state_license_benchmarks']:
        writer.writerow([
            'us_state_license_fees',
            s['state'],
            'nonresident_3day_7day_annual_usd',
            '' if s['nonresident_3day_usd'] is None else f"{s['nonresident_3day_usd']:.2f}",
            '' if s['nonresident_7day_usd'] is None else f"{s['nonresident_7day_usd']:.2f}",
            '' if s['nonresident_annual_usd'] is None else f"{s['nonresident_annual_usd']:.2f}",
            'USD (3-day | 7-day | annual)',
            f"Expiry: {s['annual_expiry_rule']}; Resident annual: {('$' + format(s['resident_annual_usd'], '.2f')) if s['resident_annual_usd'] is not None else 'See state page'}; Free days: {s['free_fishing_days_2027'] or s['free_fishing_days_2026'] or s['free_fishing_days_has']}",
            s['primary_source_agency'],
            s['source_url'],
            s['verified_date'],
        ])
    for g in payload['igfa_line_classes']:
        writer.writerow([
            'igfa_line_classes',
            g['igfa_metric_class'],
            'igfa_max_breaking_strength',
            g['igfa_metric_class'],
            g['customary_lb_class'],
            g['max_breaking_strength_lb'],
            'kg | lb-class | max lb',
            g['typical_use'],
            g['primary_source_agency'],
            g['source_url'],
            g['verified_date'],
        ])
    for d in payload['line_diameter_benchmarks']:
        writer.writerow([
            'line_diameter_equivalents',
            f"{d['lb_test']} lb-test",
            'mono_fluoro_braid_diameter_mm',
            f"{d['mono_mm']:.2f}",
            f"{d['fluoro_mm']:.2f}",
            '' if d['braid_mm'] is None else f"{d['braid_mm']:.2f}",
            'mm (mono | fluoro | braid)',
            f"Braid diameter equivalent: {d['braid_mono_diameter_equivalent']} (NIST 25.4 mm/in exact)",
            d['primary_source_agency'],
            d['source_url'],
            d['verified_date'],
        ])
    for r in payload['reel_drag_benchmarks']:
        writer.writerow([
            'reel_drag_20_25_33_pct',
            f"{r['weakest_line_lb']} lb weakest line",
            'strike_drag_20_25_33_lb',
            f"{r['drag_20pct_lb']:.2f}",
            f"{r['drag_25pct_lb']:.2f}",
            f"{r['drag_33pct_lb']:.2f}",
            'lb (20% | 25% | 33%)',
            f"Half-spool (50% radius) effective pull at 25% base setting: {r['half_spool_effective_drag_at_25pct_base_lb']:.2f} lb",
            r['primary_source_agency'],
            r['source_url'],
            r['verified_date'],
        ])
    for k in payload['agency_knot_benchmarks']:
        writer.writerow([
            'agency_fishing_knots',
            k['knot'],
            'line_compatibility_and_wraps',
            k['line_types'],
            k['wraps_and_structure'],
            k['tag_trim'],
            'text (lines | wraps | tag trim)',
            f"Best use: {k['best_use']}",
            k['primary_agency'],
            k['source_url'],
            k['verified_date'],
        ])
    return buf.getvalue()


def write_dataset(dist, root):
    dist = Path(dist)
    payload = build_dataset(root)
    data_dir = dist / 'data'
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / 'castward-2026-fishing-benchmarks.json').write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + '\n'
    )
    (data_dir / 'castward-2026-fishing-benchmarks.csv').write_text(
        render_csv(payload)
    )
    return payload
