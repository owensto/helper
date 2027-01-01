"""An extra day cannot be advertised as a complete visitor licence."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from licenses import cheapest, compare_rows, NON_ADULT_OPTION_RE
from non_resident_finder import classify_expiry

records = json.loads((ROOT / 'src/licenses.json').read_text())['jurisdictions']
by_id = {r['id']: r for r in records}
for key, expected in [('us-georgia', 10), ('us-idaho', 22.75), ('us-nevada', 18)]:
    assert cheapest(by_id[key])['price'] == expected, key
assert cheapest({'options': [{'who': 'non-resident', 'price': 7, 'supplementOnly': True}]}) is None
assert len(by_id['us-idaho']['options']) == 6
# A youth price never stands in for the adult visitor price.
for key, expected in [('us-vermont', 21), ('us-minnesota', 14), ('us-oregon', 29), ('us-arizona', 20), ('nz-taupo', 23)]:
    assert cheapest(by_id[key])['price'] == expected, key

# Verify adult non-resident comparator never leaks resident or youth/junior/senior options
rows = compare_rows(records)
assert len(rows) == 50, len(rows)
for x in rows:
    r = x['r']
    for col in ('d3', 'd7'):
        if x[col]:
            lbl = x[col][1]
            opt = next((o for o in r['options'] if o['name'] == lbl), {})
            assert opt.get('who') != 'resident', (r['id'], col, lbl)
            assert not NON_ADULT_OPTION_RE.search(lbl), (r['id'], col, lbl)
by_row = {x['r']['id']: x for x in rows}
assert by_row['us-alabama']['d3'][0] == 35.65
assert by_row['us-arizona']['d3'][0] == 55
assert by_row['us-missouri']['d3'][0] == 27

# Verify rolling annual expiry classification catches purchase/start-date variants
for dur in ('365 days', '365 days from purchase', '1 year (365 days)', '365 days from start date', '1 year from purchase', '12 months'):
    assert classify_expiry({'duration': dur}) == 'rolling', dur
assert classify_expiry({'duration': 'March 1 through March 31 (13 months)'}) == 'fixed'
assert classify_expiry({'duration': 'Calendar year (ends December 31)'}) == 'calendar'

print('Visitor starting prices exclude additional-day supplements, resident/youth leaks, and expiry misclassifications.')
