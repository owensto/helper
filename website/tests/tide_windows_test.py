"""Moon and sun times against US Naval Observatory values (aa.usno.navy.mil, read 2026-12-06)."""
import sys
from datetime import date, datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from tide_extras import sky_grid, sky_events

CASES = [
    (dict(lat=24.55, lon=-81.80, tz=-5, state='FL'), date(2026, 12, 8), {'moonrise': '06:44', 'overhead': '12:01', 'moonset': '17:17', 'sunrise': '06:59', 'sunset': '17:39'}),
    (dict(lat=61.23, lon=-149.88, tz=-9, state='AK'), date(2027, 1, 20), {'moonset': '09:55', 'moonrise': '13:13', 'sunrise': '09:47', 'sunset': '16:34'}),
]
for s, d, want in CASES:
    got = {k: t for t, k in sky_events(s, sky_grid(d, 2)) if t.date() == d}
    for k, v in want.items():
        off = abs((got[k] - datetime.combine(d, datetime.strptime(v, '%H:%M').time())).total_seconds()) / 60
        assert off <= 5, (k, v, got[k])
print('tide windows: sun and moon times within 5 minutes of USNO')
