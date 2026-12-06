"""Tide page parts computed from the NOAA predictions: station text, week table, month calendar, fishing windows.

Sun and moon times use the low-precision series in Meeus, Astronomical Algorithms (chapters 25 and 47, main terms).
tests/tide_windows_test.py checks them against US Naval Observatory values.
"""
import calendar
import math
from bisect import bisect_left
from datetime import date, datetime, timedelta
from html import escape as E
from statistics import mean, median

CYCLE_URL = 'https://oceanservice.noaa.gov/education/tutorial_tides/tides07_cycles.html'
WEATHER_URL = 'https://oceanservice.noaa.gov/education/tutorial_tides/tides08_othereffects.html'
CURRENT_URL = 'https://oceanservice.noaa.gov/education/tutorial_currents/02tidal1.html'
MOON_ICON = {'new': '🌑', 'full': '🌕', 'first-quarter': '🌓', 'last-quarter': '🌗'}
# NOAA names that hide the place people search for, or hold a spelling slip. The URL keeps the NOAA name.
DISPLAY = {
    'Oceanographic Institution': 'Woods Hole (Oceanographic Institution)', 'Springmaid Pier, Myrtle beach': 'Myrtle Beach (Springmaid Pier)',
    'Hampton Roads (Sewells Point)': 'Norfolk (Sewells Point, Hampton Roads)', 'CBBT, Chesapeake Channel': 'Chesapeake Bay Bridge-Tunnel (Chesapeake Channel)',
    'Vaca Key, USCG Station, Florida Bay': 'Marathon (Vaca Key, Florida Bay)', 'Virginia Key, Biscayne Bay': 'Miami (Virginia Key, Biscayne Bay)',
    'South Port Everglades, ICWW': 'Fort Lauderdale (South Port Everglades)', 'Manchester, Houston Ship Channel': 'Houston (Manchester, Ship Channel)',
    'Texas State Aquarium, USS Lexington': 'Corpus Christi (Texas State Aquarium)', 'Moku O Loe': 'Kaneohe Bay (Moku o Loe)', 'Moku o Loe': 'Kaneohe Bay (Moku o Loe)',
    'New Canal USCG station, Lake Pontchartrain': 'New Orleans (New Canal, Lake Pontchartrain)', 'I-295 bridge (west end)': 'Jacksonville (I-295 bridge, west end)',
    'East Bay, Tampa Bay': 'Tampa (East Bay)', 'Yaquina USCG Sta, Newport': 'Newport (Yaquina USCG Station)',
    'Realitos Pennisula, Laguna Madre': 'Realitos Peninsula, Laguna Madre', 'La Qunita Channel North': 'La Quinta Channel North',
    'William Brooks Park, Chichasaw Creek': 'William Brooks Park, Chickasaw Creek',
}


# ---------- sun and moon ----------
def _moon(T):
    r = math.radians
    Lp, D, M, Mp, F = (218.3164477 + 481267.88123421 * T, 297.8501921 + 445267.1114034 * T, 357.5291092 + 35999.0502909 * T, 134.9633964 + 477198.8675055 * T, 93.2720950 + 483202.0175233 * T)
    s = lambda *k: math.sin(r(k[0] * D + k[1] * M + k[2] * Mp + k[3] * F))
    lon = Lp + (6.288774 * s(0, 0, 1, 0) + 1.274027 * s(2, 0, -1, 0) + .658314 * s(2, 0, 0, 0) + .213618 * s(0, 0, 2, 0) - .185116 * s(0, 1, 0, 0) - .114332 * s(0, 0, 0, 2) + .058793 * s(2, 0, -2, 0) + .057066 * s(2, -1, -1, 0) + .053322 * s(2, 0, 1, 0) + .045758 * s(2, -1, 0, 0) - .040923 * s(0, 1, -1, 0) - .034720 * s(1, 0, 0, 0) - .030383 * s(0, 1, 1, 0) + .015327 * s(2, 0, 0, -2))
    lat = 5.128122 * s(0, 0, 0, 1) + .280602 * s(0, 0, 1, 1) + .277693 * s(0, 0, 1, -1) + .173237 * s(2, 0, 0, -1) + .055413 * s(2, 0, -1, 1) + .046271 * s(2, 0, -1, -1) + .032573 * s(2, 0, 0, 1) + .017198 * s(0, 0, 2, 1)
    par = .950724 + .051818 * math.cos(r(Mp)) + .009531 * math.cos(r(2 * D - Mp)) + .007843 * math.cos(r(2 * D))
    return r(lon), r(lat), par


def _sun(T):
    r = math.radians
    M = r(357.52911 + 35999.05029 * T)
    C = 1.914602 * math.sin(M) + .019993 * math.sin(2 * M)
    return r(280.46646 + 36000.76983 * T + C)


def _equatorial(lon, lat, eps):
    return (math.atan2(math.sin(lon) * math.cos(eps) - math.tan(lat) * math.sin(eps), math.cos(lon)),
            math.asin(math.sin(lat) * math.cos(eps) + math.cos(lat) * math.sin(eps) * math.sin(lon)))


def sky_grid(day0, days):
    """Sun and moon position every 10 minutes (UTC), shared by every station."""
    out, t = [], datetime(day0.year, day0.month, day0.day) - timedelta(hours=12)
    end = t + timedelta(days=days + 2)
    while t < end:
        jd = 2451545.0 + (t - datetime(2000, 1, 1, 12)).total_seconds() / 86400
        T = (jd + 69.2 / 86400 - 2451545.0) / 36525
        eps = math.radians(23.439291 - .0130042 * T)
        ml, mb, par = _moon(T)
        out.append((t, math.radians((280.46061837 + 360.98564736629 * (jd - 2451545.0)) % 360), *_equatorial(ml, mb, eps), par, *_equatorial(_sun(T), 0, eps)))
        t += timedelta(minutes=10)
    return out


def utc_offset(s, t):
    """Standard offset from NOAA plus one hour inside United States daylight time."""
    if s['state'] == 'HI':
        return s['tz']
    nth = lambda m, n: date(t.year, m, 1 + (6 - date(t.year, m, 1).weekday()) % 7 + 7 * (n - 1))
    return s['tz'] + (1 if nth(3, 2) <= t.date() < nth(11, 1) else 0)


def sky_events(s, grid):
    """[(local time, kind)] with kind in sunrise sunset moonrise moonset overhead underfoot."""
    lat, lon = math.radians(s['lat']), math.radians(s['lon'])
    wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
    events, prev = [], None
    for t, gmst, mra, mdec, par, sra, sdec in grid:
        H, Hs = wrap(gmst + lon - mra), wrap(gmst + lon - sra)
        alt = lambda h, d: math.degrees(math.asin(math.sin(lat) * math.sin(d) + math.cos(lat) * math.cos(d) * math.cos(h)))
        ma, sa = alt(H, mdec) - (.7275 * par - .5667), alt(Hs, sdec) + .8333
        if prev:
            pt, pH, pma, psa = prev
            def mark(a, b, kind):
                u = pt + (t - pt) * (a / (a - b))
                events.append((u + timedelta(hours=utc_offset(s, u + timedelta(hours=s['tz']))), kind))
            if pma < 0 <= ma: mark(pma, ma, 'moonrise')
            if ma < 0 <= pma: mark(pma, ma, 'moonset')
            if psa < 0 <= sa: mark(psa, sa, 'sunrise')
            if sa < 0 <= psa: mark(psa, sa, 'sunset')
            if pH < 0 <= H: mark(pH, H, 'overhead')
            if pH > 2 and H < -2: mark(pH - math.pi, H + math.pi, 'underfoot')
        prev = (t, H, ma, sa)
    return events


# ---------- helpers ----------
stamp = lambda x: datetime.strptime(x, '%Y-%m-%d %H:%M')


def hm(t):
    return t.strftime('%I:%M %p').lstrip('0')


def r5(t):
    t = t.replace(second=0, microsecond=0) + timedelta(minutes=2)
    return t - timedelta(minutes=t.minute % 5)


def span(a, b):
    a, b = r5(a), r5(b)
    left = hm(a)
    if a.strftime('%p') == b.strftime('%p') and a.date() == b.date():
        left = left[:-3]
    return left + '–' + hm(b)


def nice(day):
    d = datetime.strptime(day, '%Y-%m-%d')
    return d.strftime('%B') + ' ' + str(d.day)


def feet(v):
    return ('%.1f' % v).replace('-', '−') if round(v, 1) else '0.0'


def listed(items):
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]


# ---------- fishing windows ----------
def windows(s, grid, days):
    """One record for each local day: daylight, the tide that moves most water in daylight, moon windows and overlaps."""
    ev = sky_events(s, grid)
    tides = [(stamp(t), v, k) for t, v, k in s['predictions']]
    out = []
    for day in days:
        d0 = datetime.strptime(day, '%Y-%m-%d'); d1 = d0 + timedelta(days=1)
        rise = next((t for t, k in ev if k == 'sunrise' and d0 <= t < d1), None)
        sset = next((t for t, k in ev if k == 'sunset' and d0 <= t < d1), None)
        # The far-north winter has days with no sunrise: then use the whole day and say so.
        dark = rise is None or sset is None
        a, b = (d0, d1) if dark else (rise, sset)
        moves = []
        for (t0, v0, _), (t1, v1, k1) in zip(tides, tides[1:]):
            third = (t1 - t0) / 3
            if a <= t0 + (t1 - t0) / 2 < b:
                moves.append({'from': t0 + third, 'to': t1 - third, 'change': v1 - v0, 'dir': 'rising' if k1 == 'H' else 'falling'})
        moon = []
        for t, k in ev:
            if k in ('overhead', 'underfoot', 'moonrise', 'moonset'):
                half = timedelta(minutes=60 if k in ('overhead', 'underfoot') else 30)
                if d0 <= t < d1:
                    moon.append((t, k, t - half, t + half))
        best = max(moves, key=lambda m: abs(m['change'])) if moves else None
        over = []
        for m in moves:
            for t, k, x, y in moon:
                lo, hi = max(m['from'], x, a), min(m['to'], y, b)
                if (hi - lo).total_seconds() >= 1200:
                    over.append((lo, hi, m, k))
        out.append({'day': day, 'rise': rise, 'set': sset, 'dark': dark, 'best': best, 'moon': moon, 'over': sorted(over, key=lambda o: o[0])})
    return out


MOON_WORD = {'overhead': 'moon overhead', 'underfoot': 'moon underfoot', 'moonrise': 'moonrise', 'moonset': 'moonset'}


def windows_section(s, short, win, label):
    rows = ''
    for w in win:
        sun = ('Sun stays up' if 4 <= int(w['day'][5:7]) <= 8 else 'Sun stays down') if w['dark'] else hm(r5(w['rise'])) + '–' + hm(r5(w['set']))
        b = w['best']
        move = (span(b['from'], b['to']) + '<small>' + b['dir'] + ', ' + '%.1f ft' % abs(b['change']) + (' (any hour)' if w['dark'] else '') + '</small>') if b else 'None in daylight'
        moon = ''.join('<span>' + hm(r5(t)) + ' ' + MOON_WORD[k] + '</span>' for t, k, _, _ in sorted(w['moon']))
        over = ''.join('<strong>' + span(x, y) + '</strong><small>' + m['dir'] + ' tide, ' + MOON_WORD[k] + '</small>' for x, y, m, k in w['over']) or '—'
        rows += '<tr data-fday="' + w['day'] + '"><th scope="row">' + label(w['day']) + '</th><td>' + sun + '</td><td>' + move + '</td><td class="moon-times">' + moon + '</td><td>' + over + '</td></tr>'
    both = [w for w in win if w['over']]
    lead = ('This week the two line up on ' + listed([label(w['day']) for w in both]) + '.' if 0 < len(both) < len(win) else 'This week the two line up every day.' if both else 'The two don’t line up in daylight this week, so plan around the moving water.')
    return ('<section id="windows"><h2>Fishing times at ' + E(short) + ' this week</h2><p>Two clocks matter to a tide angler: when the water moves, and where the moon is. ' + lead + '</p>'
            '<div class="field-table-scroll"><table class="tide-table tide-windows"><thead><tr><th>Day</th><th>Sunrise–sunset</th><th>Biggest daylight tide move</th><th>Moon times</th><th>Both at once</th></tr></thead><tbody>' + rows + '</tbody></table></div>'
            '<details><summary>How we work out these times</summary><p><strong>Moving water</strong> is the middle third of the rise or fall between two NOAA tides. On a smooth tide curve, half the height change falls in that third. The table gives the largest one centered between sunrise and sunset. NOAA says slack water <a href="' + CURRENT_URL + '">generally coincides with high or low tide</a>, though a narrow inlet can run on its own clock.</p>'
            '<p><strong>Moon times</strong> follow the solunar tradition: an hour either side of the moon overhead or underfoot, and half an hour either side of moonrise and moonset. We calculate them for %.2f, %.2f and round to five minutes. Solunar times are angling lore. They don’t rate the day or promise a bite, and neither do we.</p></details></section>' % (s['lat'], s['lon']))


def windows_answer(w, label):
    text = 'On ' + label(w['day'])
    b = w['best']
    if b:
        text += ' the biggest ' + ('tide move' if w['dark'] else 'daylight tide move') + ' is ' + b['dir'] + ' water at about ' + span(b['from'], b['to']) + ' (%.1f ft)' % abs(b['change'])
    else:
        text += ' no tide change is centered in daylight'
    if w['over']:
        text += '. It meets a solunar moon time at ' if b and w['over'][0][2] is b else '. Moving water meets a solunar moon time at '
        text += listed([span(x, y) for x, y, _, _ in w['over']])
    return text + '. These times come from the NOAA tide predictions and the moon position only. They do not rate the day or forecast a catch.'


# ---------- month calendar ----------
def months(s, phase_by, today):
    have = {}
    for t, v, k in s['predictions']:
        have.setdefault(t[:10], []).append((t, v, k))
    first = date.fromisoformat(today).replace(day=1)
    nxt = (first + timedelta(days=32)).replace(day=1)
    out = []
    for m in (first, nxt):
        n = calendar.monthrange(m.year, m.month)[1]
        if sum(m.replace(day=i).isoformat() in have for i in range(1, n + 1)) >= n - 1:
            out.append(m)
    return out, have


def local_phases(s, moon):
    """Moon phase by the station's own date (the NASA times are Universal Time)."""
    out = {}
    for p in moon:
        t = datetime.strptime(p['utc'], '%Y-%m-%dT%H:%MZ')
        out[(t + timedelta(hours=utc_offset(s, t))).date().isoformat()] = p['phase']
    return out


def calendar_section(s, short, full, phase_by, today):
    ms, have = months(s, phase_by, today)
    if not ms:
        return ''
    tabs = '<div class="seg" role="group" aria-label="Month">' + ''.join('<button type="button" data-month="%s" aria-pressed="%s">%s</button>' % (m.isoformat()[:7], 'false' if i else 'true', m.strftime('%B %Y')) for i, m in enumerate(ms)) + '</div>'
    sheets = ''
    for i, m in enumerate(ms):
        rows = ''
        for week in calendar.Calendar(6).monthdatescalendar(m.year, m.month):
            rows += '<tr>'
            for d in week:
                if d.month != m.month:
                    rows += '<td class="off"></td>'
                    continue
                key = d.isoformat()
                rows += '<td' + (' class="now"' if key == today else '') + '><b>' + str(d.day) + '</b>' + (' ' + MOON_ICON[phase_by[key]] if key in phase_by else '')
                for t, v, k in have.get(key, []):
                    c = stamp(t)
                    rows += '<span class="c' + k + '">' + ('▲' if k == 'H' else '▼') + c.strftime('%I:%M').lstrip('0') + c.strftime('%p')[0].lower() + ' ' + feet(v) + '</span>'
                rows += '</td>'
            rows += '</tr>'
        title = full + ' tide calendar, ' + m.strftime('%B %Y')
        sheets += ('<div class="tide-month" data-sheet="' + m.isoformat()[:7] + '"' + (' hidden' if i else '') + '><h3>' + E(title) + '</h3><div class="month-scroll"><table data-tools="1" class="month-table"><thead><tr>' + ''.join('<th scope="col">' + x + '</th>' for x in ('Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat')) + '</tr></thead><tbody>' + rows + '</tbody></table></div>'
                   '<p class="small">▲ high, ▼ low, a = AM, p = PM. Feet above MLLW, local time. NOAA predictions, station ' + s['id'] + '. Not for navigation. castward.app' + s['path'] + '</p></div>')
    return '<section id="calendar"><h2>' + E(short) + ' tide calendar to print</h2><p>The whole month on one sheet. Print it landscape and stick it inside the tackle box lid.</p><div class="tide-controls">' + tabs + '<button type="button" class="btn" data-print-month>Print this month</button></div>' + sheets + '</section>'


# ---------- week table (first screen) ----------
def week_table(days, today, label):
    out = ''
    for i, (day, items) in enumerate(list(days.items())[:10]):
        out += '<tr data-wday="' + day + '"' + (' hidden' if i > 7 else '') + '><th scope="row">' + label(day) + '</th><td>' + ''.join('<span class="wk wk-' + k + '"><em>' + ('High' if k == 'H' else 'Low') + '</em> ' + hm(stamp(t)) + ' <i data-v="%.1f">%.1f ft</i></span>' % (v, v) for t, v, k in items) + '</td></tr>'
    return '<table class="tide-week" data-tools="1"><caption>High and low tides: today and the next 7 days</caption><tbody>' + out + '</tbody></table>'


# ---------- station text ----------
def profile(s, today):
    """Numbers measured on the saved NOAA predictions for one station."""
    ev = [(stamp(t), v, k) for t, v, k in s['predictions']]
    days = {}
    for t, v, k in ev:
        days.setdefault(t.date().isoformat(), []).append((t, v, k))
    highs = lambda d: [v for _, v, k in d if k == 'H']
    lows = lambda d: [v for _, v, k in d if k == 'L']
    rise = [(b[0] - a[0]).total_seconds() / 60 for a, b in zip(ev, ev[1:]) if b[2] == 'H']
    fall = [(b[0] - a[0]).total_seconds() / 60 for a, b in zip(ev, ev[1:]) if b[2] == 'L']
    ahead = {d: x for d, x in days.items() if d >= today}
    rng = {d: max(v for _, v, _ in x) - min(v for _, v, _ in x) for d, x in ahead.items() if len(x) > 1}
    n = len(days)
    two = sum(len(highs(x)) >= 2 for x in days.values())
    one = sum(len(highs(x)) <= 1 and len(x) <= 2 for x in days.values())
    diff_h = [abs(x[0] - x[1]) for x in map(highs, days.values()) if len(x) == 2]
    diff_l = [abs(x[0] - x[1]) for x in map(lows, days.values()) if len(x) == 2]
    per = sum(k == 'H' for _, _, k in ev) / n
    return {'n': n, 'two': two, 'one': one, 'per': per, 'kind': 'two' if per >= 1.8 else 'one' if per <= 1.25 else 'mix',
            'dh': mean(diff_h) if diff_h else 0, 'dl': mean(diff_l) if diff_l else 0, 'rise': median(rise), 'fall': median(fall),
            'big': max(rng.items(), key=lambda x: x[1]), 'small': min(rng.items(), key=lambda x: x[1]),
            'neg': sum(any(v < -.05 for v in lows(x)) for x in ahead.values()), 'lowest': min((e for e in ev if e[0].date().isoformat() >= today), key=lambda e: e[1]), 'ahead': min(ahead), 'first': min(days), 'last': max(days)}


def lag(a, b):
    """Median minutes that high water at a comes after high water at b, or None when the match is not steady."""
    shift = timedelta(hours=a['tz'] - b['tz'])
    hb = [stamp(t) + shift for t, _, k in b['predictions'] if k == 'H']
    ha = [stamp(t) for t, _, k in a['predictions'] if k == 'H']
    gaps = []
    for t in ha:
        i = bisect_left(hb, t)
        near = min(hb[max(0, i - 1):i + 1], key=lambda x: abs(x - t))
        g = (t - near).total_seconds() / 60
        if abs(g) <= 180:
            gaps.append(g)
    if len(gaps) < .9 * len(ha):
        return None
    gaps.sort()
    if gaps[int(.9 * len(gaps))] - gaps[int(.1 * len(gaps))] > 30:
        return None
    return round(median(gaps))


def bearing(a, b):
    p = math.pi / 180
    dl = (b['lon'] - a['lon']) * p
    y = math.sin(dl) * math.cos(b['lat'] * p)
    x = math.cos(a['lat'] * p) * math.sin(b['lat'] * p) - math.sin(a['lat'] * p) * math.cos(b['lat'] * p) * math.cos(dl)
    return ('north', 'northeast', 'east', 'southeast', 'south', 'southwest', 'west', 'northwest')[round(math.degrees(math.atan2(y, x)) % 360 / 45) % 8]


def dur(minutes):
    h, m = divmod(5 * round(minutes / 5), 60)
    return '%d h %02d min' % (h, m)


def coord(s):
    return '%.4f° N, %.4f° %s' % (s['lat'], abs(s['lon']), 'W' if s['lon'] < 0 else 'E')


def station_text(s, short, stations, km, pr):
    """Paragraphs that come from this station's own numbers."""
    p = pr[s['id']]
    out = []
    # 1. Where it is, and how its clock differs from the next station.
    near = sorted((o for o in stations if o['id'] != s['id']), key=lambda o: km(s, o))[:4]
    n = near[0]
    mi = km(s, n) * .621
    text = 'The station is at ' + coord(s) + '. The closest tide chart to it is <a href="' + n['path'] + '">' + E(n['name']) + ', ' + n['state'] + '</a>, ' + ('%d miles' % round(mi) if mi >= 1.5 else 'about a mile') + ' to the ' + bearing(s, n) + '.'
    for o in near:
        if km(s, o) > 120:
            break
        g = lag(s, o)
        if g is not None:
            who = 'there' if o is n else 'at <a href="' + o['path'] + '">' + E(o['name']) + '</a>'
            text += (' High water comes at almost the same time in both places.' if o is n else ' High water comes at almost the same time as ' + who + '.') if abs(g) < 8 else ' High water at ' + E(short) + ' usually comes about ' + (str(5 * round(abs(g) / 5)) + ' minutes' if abs(g) < 90 else dur(abs(g))) + (' later than ' if g > 0 else ' earlier than ') + who + '.'
            break
    out.append(text)
    # 2. Pattern.
    link = lambda words: '<a href="' + CYCLE_URL + '">' + words + '</a>'
    period = nice(p['first']) + ' to ' + nice(p['last'])
    if p['kind'] == 'one':
        text = 'This is a once-a-day tide, what NOAA calls a ' + link('diurnal tide') + '. From ' + period + ', %d of %d days have a single high and a single low at most.' % (p['one'], p['n']) + ' Miss the moving water and the next one can be half a day off.'
    elif p['kind'] == 'mix':
        text = 'The tide here changes its habit. From ' + period + ', %d of %d days have two high tides; the rest have one.' % (p['two'], p['n']) + ' Check the day you’re going: last weekend’s pattern may not hold.'
    else:
        text = 'You get two highs and two lows on most days. '
        hi, lo = p['dh'], p['dl']
        ref = s['datums'].get('GT') or p['big'][1]
        if max(hi, lo) >= .25 * ref and max(hi, lo) >= .5:
            which = ('lows', lo) if lo >= hi else ('highs', hi)
            text += 'They aren’t equal: the day’s two ' + which[0] + ' differ by %.1f ft on average, a ' % which[1] + link('mixed tide') + '. Check which ' + which[0][:-1] + ' you’re planning around.'
        elif max(hi, lo) < min(.15 * ref, 1.5):
            text += 'They’re close to a matched pair: the two highs differ by %.1f ft on average and the two lows by %.1f ft.' % (hi, lo)
        else:
            text += 'On average the day’s two highs differ by %.1f ft and its two lows by %.1f ft.' % (hi, lo)
    if abs(p['rise'] - p['fall']) >= 25:
        slow = 'rise' if p['rise'] > p['fall'] else 'fall'
        text += ' The water takes longer to %s than to %s: ' % (slow, 'fall' if slow == 'rise' else 'rise') + dur(p[slow]) + ' against ' + dur(p['fall' if slow == 'rise' else 'rise']) + ' on a typical tide.'
    else:
        text += ' A typical rise takes ' + dur(p['rise']) + ' and a fall ' + dur(p['fall']) + '.'
    out.append(text)
    # 3. Size.
    mn = s['datums'].get('MN')
    bd, bv = p['big']; sd, sv = p['small']
    if mn:
        peers = sorted([o['datums']['MN'] for o in stations if o['state'] == s['state'] and o['datums'].get('MN')], reverse=True)
        text = 'The average tide moves %.1f ft between high and low water' % mn
        if len(peers) > 2:
            i = peers.index(mn) + 1
            text += (', the largest' if i == 1 else ', the smallest' if i == len(peers) else ', number %d by size' % i) + ' of the %d %s stations here with a NOAA range' % (len(peers), E(s['stateName']))
        text += '.'
        if mn >= 6 and p['kind'] == 'two':
            text += ' Spread over a %s fall, that’s %.1f ft an hour, so mark your exit before you walk out on a flat.' % (dur(p['fall']), mn / (p['fall'] / 60))
        elif mn < 1.2:
            text += ' That’s a small tide, and weather can outdo it: NOAA notes that <a href="' + WEATHER_URL + '">onshore and offshore winds</a> pile water up or push it away.'
    else:
        text = 'NOAA doesn’t list a mean range for this station, so we measured the daily swing on its predictions.'
    text += ' Between %s the widest day is %s at %.1f ft, and the flattest is %s at %.1f ft.' % (nice(p['ahead']) + ' and ' + nice(p['last']), nice(bd), bv, nice(sd), sv)
    if p['neg']:
        text += ' %s a low below the zero line (MLLW); the deepest is %s ft on %s.' % (('%d days have' % p['neg']) if p['neg'] > 1 else 'One day has', feet(p['lowest'][1]), nice(p['lowest'][0].date().isoformat()))
    else:
        text += ' No low in that time drops below the zero line (MLLW).'
    out.append(text)
    return ''.join('<p>' + t + '</p>' for t in out)


def state_text(g, group, pr):
    kinds = {k: [s for s in group if pr[s['id']]['kind'] == k] for k in ('one', 'two', 'mix')}
    n = len(group)
    bits = []
    if len(kinds['two']) == n:
        bits.append('Every station here has two highs and two lows on most days.')
    elif len(kinds['one']) == n:
        bits.append('Every station here runs on a once-a-day tide: one high and one low.')
    else:
        part = []
        for k, words in (('two', 'two highs on most days'), ('one', 'one high a day'), ('mix', 'a switch between one and two')):
            if kinds[k]:
                part.append(('%d stations have ' if len(kinds[k]) > 1 else '%d station has ') % len(kinds[k]) + words)
        bits.append('Tides aren’t the same along this coast: ' + listed(part) + '.')
    wide = max(group, key=lambda s: pr[s['id']]['big'][1]); bd, bv = pr[wide['id']]['big']
    low = min(group, key=lambda s: pr[s['id']]['lowest'][1]); lt, lv, _ = pr[low['id']]['lowest']
    bits.append('From ' + nice(pr[wide['id']]['ahead']) + ' to ' + nice(pr[wide['id']]['last']) + ' the widest single day is %.1f ft at ' % bv + '<a href="' + wide['path'] + '">' + E(wide['name']) + '</a> on ' + nice(bd) + '.')
    bits.append('The lowest predicted water is ' + feet(lv) + ' ft at <a href="' + low['path'] + '">' + E(low['name']) + '</a> on ' + nice(lt.date().isoformat()) + '.')
    return '<p>' + ' '.join(bits) + '</p>'


# ---------- links into the tide section ----------
# Top 20 Castward pages by impressions, Search Console 7-day read of 2026-12-06. One line each, at the page end, no date change.
TOP_PAGES = {
    '/fishing-licenses/ca-british-columbia/': ('Fishing salt water on either side of the border? Check the', ['washington', 'alaska']),
    '/species/shoal-bass/': ('Adding a coast day to a river bass trip? Check the', ['georgia', 'florida', 'alabama']),
    '/fishing-licenses/ca-ontario/': ('Driving to salt water instead? Check the', ['new-york', 'maine']),
    '/trip-types/buoy-10-salmon/': ('Pick your launch time for the river mouth with the', ['oregon/astoria-tongue-point-oreg', 'washington/cape-disappointment', 'oregon']),
    '/species/mahi-mahi/': ('Timing the run out of the inlet? Check the', ['florida', 'north-carolina', 'hawaii']),
    '/fishing-licenses/nz-fish-and-game/': (None, []),
    '/fishing-licenses/ph/': (None, []),
    '/fishing-licenses/au-western-australia/': (None, []),
    '/species/barramundi/': (None, []),
    '/north-america/united-states/maine/kennebec-river-upper-reach-river-trout-and-grayling/': ('Going on down to the Maine coast? Check the', ['maine']),
    '/fishing-licenses/us-virginia/': ('Fishing the Bay or the beach? Check the', ['virginia', 'maryland']),
    '/fishing-licenses/br-national/': (None, []),
    '/fishing-licenses/za/': (None, []),
    '/fishing-licenses/us-kansas/': ('Headed for the Gulf? Check the', ['texas', 'louisiana']),
    '/fishing-licenses/mz/': (None, []),
    '/fishing-licenses/au-victoria/': (None, []),
    '/fishing-licenses/us-west-virginia/': ('Headed for salt water? Check the', ['virginia', 'maryland']),
    '/tools/fishing-calendar/': ('The moon sets the size of the tide; your station sets the time. Check the', ['florida', 'texas', 'california', 'washington', 'massachusetts', 'alaska']),
    '/species/gummy-shark/': (None, []),
    '/species/giant-trevally/': ('Fishing a Hawaii shore? Check the', ['hawaii']),
}


def install_links(pages):
    ok = lambda p: p in pages and (not pages[p].get('noindex')) and not pages[p].get('redirectTo')
    states = sorted(p for p in pages if p.startswith('/tides/') and p.count('/') == 3 and ok(p))
    name = lambda p: pages[p]['title'].split(' tide charts')[0]
    home = pages['/']
    block = ('<section class="wrap home-tides" id="tide-charts"><h2><a href="/tides/">Tide charts by state</a></h2><p>Pick your coast for today’s high and low tides, the next 45 days and a month you can print.</p><nav aria-label="Tide charts by state">'
             + ''.join('<a href="' + p + '">' + E(name(p)) + '</a>' for p in states) + '</nav></section>')
    at = home['body'].find('<section class="section home-tools"')
    assert at >= 0, 'home page: no place for the tide links'
    home['body'] = home['body'][:at] + block + home['body'][at:]
    for path, (lead, targets) in TOP_PAGES.items():
        assert path in pages and not pages[path].get('redirectTo'), path
        hub = '<a href="/tides/">tide charts for US coasts</a>'
        if lead:
            links = []
            for t in targets:
                q = '/tides/' + t + '/'
                assert ok(q), q
                links.append('<a href="' + q + '">' + E(name(q) if t.count('/') == 0 else pages[q]['placeName']) + ' tide chart' + ('s' if t.count('/') == 0 else '') + '</a>')
            text = lead + ' ' + listed(links) + ', or find your station in all our ' + hub + '.'
        else:
            text = 'Fishing salt water here? Look up <a href="/tools/tides/">tide times for any coast</a>. We also keep station-by-station ' + hub + ': ' + listed(['<a href="/tides/' + t + '/">' + n + '</a>' for t, n in (('florida', 'Florida'), ('california', 'California'), ('hawaii', 'Hawaii'))]) + '.'
        pages[path]['body'] += '<section class="wrap tide-link" data-tide-links><h2>Tide charts</h2><p>' + text + '</p></section>'
    return len(states), len(TOP_PAGES)
