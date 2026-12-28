"""Local tide chart pages: one page for each NOAA tide prediction station near a Castward saltwater trip."""
import hashlib
import json
import math
import re
from datetime import date, datetime, timedelta
from html import escape as E

import tide_extras as X
from tide_images import tide_state_figure

STATES = {'AK': 'Alaska', 'AL': 'Alabama', 'CA': 'California', 'CT': 'Connecticut', 'DE': 'Delaware', 'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'LA': 'Louisiana', 'MA': 'Massachusetts', 'MD': 'Maryland', 'ME': 'Maine', 'MS': 'Mississippi', 'NC': 'North Carolina', 'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NY': 'New York', 'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina', 'TX': 'Texas', 'VA': 'Virginia', 'WA': 'Washington'}
DATUM_URL = 'https://tidesandcurrents.noaa.gov/datum_options.html'
SPRING_URL = 'https://oceanservice.noaa.gov/facts/springtide.html'
DAYS = 45
SMALL = {'Of', 'The', 'And', 'At', 'In', 'On'}


def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def word_count(text):
    return len(re.findall(r"[A-Za-z0-9]+(?:[.'’-][A-Za-z0-9]+)*", text))


def station_answer(short, state, sid, pattern, mn, top_ft):
    """40–60 word NOAA answer. The same plain text is the Article description."""
    if mn is None:
        range_bit = 'NOAA does not list a mean tide range for this station.'
    else:
        range_bit = 'NOAA lists a mean tide range of %.2f feet.' % mn
    high_bit = 'The highest tide in this table is %.1f feet.' % top_ft
    variants = [
        '%s tide times come from NOAA CO-OPS station %s in %s. The station shows %s, with heights in feet above MLLW. %s %s' % (short, sid, state, pattern, range_bit, high_bit),
        '%s tide times come from NOAA CO-OPS station %s in %s. Heights are in feet above MLLW. The station shows %s. %s %s' % (short, sid, state, pattern, range_bit, high_bit),
        '%s tide times come from NOAA CO-OPS station %s in %s. Heights are in feet above MLLW. %s %s' % (short, sid, state, range_bit, high_bit),
    ]
    for text in variants:
        if word_count(text) <= 60:
            if word_count(text) < 40:
                text += ' Times on this page are local time at the station.'
            if word_count(text) < 40:
                text += ' These predictions are for planning, not for navigation.'
            return text
    return variants[-1]


def station_answer_html(plain, noaa, sid):
    html = E(plain)
    needle = 'NOAA CO-OPS station ' + sid
    html = html.replace(needle, '<a href="' + noaa + '">' + needle + '</a>', 1)
    html = html.replace('MLLW', '<a href="' + DATUM_URL + '">MLLW</a>', 1)
    return html


def tidy(name):
    """NOAA writes some station names in capitals. Keep abbreviations such as USCG."""
    keep = ('USCG', 'NOAA', 'USS', 'ICWW')
    def word(w, i):
        core = w.strip('(),')
        if core in keep or core != core.upper() or len(core) < 2:
            return w
        fixed = re.sub(r"^O'([a-z])", lambda m: "O'" + m.group(1).upper(), core.capitalize())
        return w.replace(core, fixed.lower() if fixed in SMALL and i else fixed)
    return ' '.join(word(w, i) for i, w in enumerate(name.split(' ')))


def km(a, b):
    p = math.pi / 180
    x = math.sin((b['lat'] - a['lat']) * p / 2) ** 2 + math.cos(a['lat'] * p) * math.cos(b['lat'] * p) * math.sin((b['lon'] - a['lon']) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))


def clock(stamp):
    t = datetime.strptime(stamp, '%Y-%m-%d %H:%M')
    return t.strftime('%I:%M %p').lstrip('0')


def day_label(day):
    d = datetime.strptime(day, '%Y-%m-%d')
    return d.strftime('%a') + ', ' + d.strftime('%b') + ' ' + str(d.day)


def chart(rows, name):
    """Seven-day curve drawn between the predicted highs and lows (cosine between turning points)."""
    pts = [(datetime.strptime(t, '%Y-%m-%d %H:%M'), v, k) for t, v, k in rows]
    start = pts[0][0].replace(hour=0, minute=0)
    end = pts[-1][0].replace(hour=0, minute=0) + timedelta(days=1)
    span = (end - start).total_seconds()
    lo, hi = min(v for _, v, _ in pts), max(v for _, v, _ in pts)
    pad = (hi - lo) * 0.22 or 0.5
    X = lambda t: 46 + 944 * (t - start).total_seconds() / span
    Y = lambda v: 34 + 190 * (1 - (v - (lo - pad)) / ((hi + pad) - (lo - pad)))
    path = []
    for (t0, v0, _), (t1, v1, _) in zip(pts, pts[1:]):
        for i in range(13):
            f = i / 12
            path.append('%.1f,%.1f' % (X(t0 + (t1 - t0) * f), Y(v0 + (v1 - v0) * (1 - math.cos(math.pi * f)) / 2)))
    grid, day, n = '', start, 0
    while day < end:
        x0, x1 = X(day), X(day + timedelta(days=1))
        if n % 2 == 0:
            grid += '<rect x="%.1f" y="24" width="%.1f" height="210" fill="#eef2e6"/>' % (x0, x1 - x0)
        grid += '<text x="%.1f" y="16" font-size="12" font-weight="600" fill="#244536" text-anchor="middle">%s</text>' % ((x0 + x1) / 2, day.strftime('%a') + ' ' + str(day.day))
        day += timedelta(days=1)
        n += 1
    axis = '<text x="40" y="%.1f" font-size="11" fill="#5e7063" text-anchor="end">%.1f</text><text x="40" y="%.1f" font-size="11" fill="#5e7063" text-anchor="end">%.1f</text>' % (Y(hi) + 4, hi, Y(lo) + 4, lo)
    if lo < 0 < hi:
        axis += '<line x1="46" y1="%.1f" x2="990" y2="%.1f" stroke="#9aa5b5" stroke-dasharray="4 4"/>' % (Y(0), Y(0))
        if abs(Y(0) - Y(lo)) > 14 and abs(Y(0) - Y(hi)) > 14:
            axis += '<text x="40" y="%.1f" font-size="11" fill="#5e7063" text-anchor="end">0</text>' % (Y(0) + 4)
    dots = ''.join('<circle cx="%.1f" cy="%.1f" r="3.5" fill="%s" stroke="#fcfcf6" stroke-width="1.5"/><text x="%.1f" y="%.1f" font-size="10.5" fill="#244536" text-anchor="middle" data-v="%.1f" data-bare>%.1f</text>' % (X(t), Y(v), '#1f6b62' if k == 'H' else '#b0832f', X(t), Y(v) - 8 if k == 'H' else Y(v) + 16, v, v) for t, v, k in pts)
    line = ' '.join(path)
    first, lastx = path[0].split(',')[0], path[-1].split(',')[0]
    return ('<figure class="tide-figure"><svg viewBox="0 0 1000 244" role="img" aria-label="Seven-day tide chart for ' + E(name, quote=True) + '" data-tide-chart data-start="' + start.strftime('%Y-%m-%d %H:%M') + '" data-days="' + str(n) + '">'
            '<defs><linearGradient id="tide-fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#26776d" stop-opacity=".38"/><stop offset="1" stop-color="#26776d" stop-opacity=".04"/></linearGradient></defs>'
            + grid + axis + '<polygon fill="url(#tide-fill)" points="' + first + ',234 ' + line + ' ' + lastx + ',234"/><polyline fill="none" stroke="#1f6b62" stroke-width="2.5" stroke-linejoin="round" points="' + line + '"/>' + dots
            + '<line data-now-line x1="0" y1="24" x2="0" y2="234" stroke="#aa3c2e" stroke-width="2" hidden/></svg>'
            '<figcaption><span class="dot dot-H"></span> High tide <span class="dot dot-L"></span> Low tide <span class="dot dot-now"></span> Now · Heights in <span data-unit-name>feet</span> above MLLW. The curve is drawn between the NOAA predicted highs and lows.</figcaption></figure>')


def install(pages, root, add, trips):
    data = json.loads((root/'src/tide-stations.json').read_text())
    moon = json.loads((root/'src/moon-phases.json').read_text())['phases']
    # US Central date: the Vercel build clock is UTC and gave tomorrow's date (a future sitemap lastmod) on evening deploys.
    from datetime import datetime
    from zoneinfo import ZoneInfo
    day0 = datetime.now(ZoneInfo('America/Chicago')).date()
    today = day0.isoformat()
    last = (day0 + timedelta(days=DAYS)).isoformat()
    trip_by = {t['id']: t for t in trips}
    css = '/assets/tide-stations.css?v=' + hashlib.sha256((root/'public/assets/tide-stations.css').read_bytes()).hexdigest()[:12]
    assets = '<link rel="stylesheet" href="/assets/field-reference.css"><link rel="stylesheet" href="' + css + '">'
    assets += '<script src="/assets/tide-stations.js?v=' + hashlib.sha256((root/'public/assets/tide-stations.js').read_bytes()).hexdigest()[:12] + '" defer></script>'
    stations = []
    for s in data['stations']:
        rows = [[r[0], 0.0 if -0.05 < r[1] < 0.05 else r[1], r[2]] for r in s['predictions'] if today <= r[0][:10] <= last]
        if len(rows) < 30:
            continue  # data file is out of date for this station: do not publish an empty table
        noaa_name = tidy(s['name'])
        s = dict(s, rows=rows, name=X.DISPLAY.get(noaa_name, noaa_name), noaaName=noaa_name, stateName=STATES[s['state']])
        s['path'] = '/tides/' + slug(s['stateName']) + '/' + slug(noaa_name) + '/'
        stations.append(s)
    assert len({s['path'] for s in stations}) == len(stations)
    pr = {s['id']: X.profile(s, today) for s in stations}
    grid = X.sky_grid(day0, 11)
    phase_by = {p['utc'][:10]: p['phase'] for p in moon}
    all_names = {s['id']: tidy(s['name']) for s in data['stations']}
    for s in stations:
        name, state, rows = s['name'], s['stateName'], s['rows']
        short = name.split(',')[0]
        if sum(t['state'] == s['state'] and t['name'].split(',')[0] == short for t in stations) > 1:
            short = name
        elif short.count('(') > short.count(')'):
            short += ')'  # the comma was inside the brackets, e.g. 'Miami (Virginia Key, Biscayne Bay)'
        days = {}
        for t, v, k in rows:
            days.setdefault(t[:10], []).append((t, v, k))
        first_day = next(iter(days))
        pill = lambda t, v, k: '<span class="pill pill-' + k + '" data-t="' + t + '"><b>' + ('High' if k == 'H' else 'Low') + '</b> ' + clock(t) + ' <i data-v="%.1f">%.1f ft</i></span>' % (v, v)
        chip = lambda t, v, k: '<div class="tide-chip tide-' + k + '"><small>' + ('High tide' if k == 'H' else 'Low tide') + '</small><strong>' + clock(t) + '</strong><span data-v="%.1f">%.1f ft</span></div>' % (v, v)
        today_cells = ''.join(chip(t, v, k) for t, v, k in days[first_day])
        win = X.windows(s, grid, list(days)[:8])
        table = ''
        ranges = {day: max(v for _, v, _ in items) - min(v for _, v, _ in items) for day, items in days.items()}
        widest = max(ranges.values()) or 1
        for day, items in days.items():
            ph = phase_by.get(day)
            mark = {'new': '🌑 New moon', 'full': '🌕 Full moon', 'first-quarter': '🌓 First quarter', 'last-quarter': '🌗 Last quarter'}.get(ph, '')
            weekend = datetime.strptime(day, '%Y-%m-%d').weekday() >= 5
            table += ('<tr tabindex="0" data-day="' + day + '" data-range="%.2f"' % ranges[day] + (' data-moon="1"' if ph in ('new', 'full') else '') + (' class="weekend"' if weekend else '') + '><th scope="row">' + day_label(day) + ('<small>' + mark + '</small>' if mark else '') + '</th><td class="pills">' + ''.join(pill(t, v, k) for t, v, k in items)
                      + '</td><td class="range"><span class="bar"><i style="width:%d%%"></i></span><em data-v="%.1f">%.1f ft</em></td></tr>' % (round(100 * ranges[day] / widest), ranges[day], ranges[day]))
        top = max(rows, key=lambda r: r[1])
        low = min(rows, key=lambda r: r[1])
        two_days = one_days = 0
        for items in days.values():
            highs = sum(k == 'H' for _, _, k in items)
            lows = sum(k == 'L' for _, _, k in items)
            if highs == 2 and lows == 2:
                two_days += 1
            elif highs == 1 and lows == 1:
                one_days += 1
        if two_days * 2 > len(days):
            pattern = 'two high tides and two low tides on most days'
        elif one_days * 2 > len(days):
            pattern = 'one high tide and one low tide on most days'
        else:
            pattern = 'a mix of one and two high tides'
        tide_count_label = '2 high, 2 low' if pattern.startswith('two') else ('1 high, 1 low' if pattern.startswith('one') else 'Mixed')
        mn, gt = s['datums'].get('MN'), s['datums'].get('GT')
        kind = 'a harmonic station: NOAA computes its predictions from the tidal constituents measured there' if s['type'] == 'R' else 'a subordinate station: NOAA computes its predictions from a reference station' + (' (' + E(all_names.get(s['reference_id'], 'station ' + s['reference_id'])) + ', ' + s['reference_id'] + ')' if s.get('reference_id') else '') + ' with time and height offsets'
        noaa = 'https://tidesandcurrents.noaa.gov/noaatidepredictions.html?id=' + s['id']
        facts = [('NOAA station', '<a href="' + noaa + '">' + s['id'] + ' — ' + E(s['noaaName']) + '</a>'), ('Station type', kind[0].upper() + kind[1:] + '.'), ('Position', '%.4f, %.4f' % (s['lat'], s['lon']))]
        if mn:
            facts.append(('Mean range of tide', '%.2f ft (the difference between mean high water and mean low water)' % mn))
        if gt:
            facts.append(('Great diurnal range', '%.2f ft (mean higher high water to mean lower low water)' % gt))
        facts += [('Highest predicted tide, next ' + str(len(days)) + ' days', '%.1f ft on %s at %s' % (top[1], day_label(top[0][:10]), clock(top[0]))), ('Lowest predicted tide, next ' + str(len(days)) + ' days', '%.1f ft on %s at %s' % (low[1], day_label(low[0][:10]), clock(low[0]))), ('Height datum', '<a href="' + DATUM_URL + '">MLLW, Mean Lower Low Water</a>'), ('Times', 'Local time at the station, with daylight time when it applies')]
        if s.get('epoch'):
            facts.append(('Datum period', 'NOAA averages the ' + str(s['epoch']).replace('-', '–') + ' water levels'))
        near_trips = [(trip_by[t['id']], t['km']) for t in s['trips'] if t['id'] in trip_by]
        near_trips = [(t, d) for t, d in near_trips if t.get('canonicalPath', '/trips/' + t['id'] + '/') in pages and not pages[t.get('canonicalPath', '/trips/' + t['id'] + '/')].get('redirectTo')]
        trip_html = ''.join('<li><a href="' + t.get('canonicalPath', '/trips/' + t['id'] + '/') + '">' + E(t['title']) + '</a> <span class="small">· about ' + str(max(1, round(d * 0.621))) + ' mi from the station</span></li>' for t, d in near_trips[:6])
        lic = '/fishing-licenses/us-' + slug(state) + '/'
        others = sorted((o for o in stations if o['id'] != s['id']), key=lambda o: km(s, o))[:5]
        other_html = ''.join('<li><a href="' + o['path'] + '">' + E(o['name']) + ', ' + o['state'] + '</a> <span class="small">· ' + str(round(km(s, o) * 0.621)) + ' mi</span></li>' for o in others if km(s, o) < 400)
        spring = [day_label(p['utc'][:10]) + ' (' + ('new' if p['phase'] == 'new' else 'full') + ' moon)' for p in moon if p['phase'] in ('new', 'full') and today <= p['utc'][:10] <= last]
        faq = [('What are the tide times at ' + short + ' today?', 'On ' + day_label(first_day) + ' the NOAA predictions for ' + name + ' are: ' + '; '.join(('high' if k == 'H' else 'low') + ' tide at ' + clock(t) + ' (' + ('%.1f' % v) + ' ft)' for t, v, k in days[first_day]) + '. The table on this page gives the next ' + str(len(days)) + ' days.'),
               ('When are the best fishing times at ' + short + ' by tide and moon?', X.windows_answer(win[0], day_label)),
               ('How many tides a day does ' + short + ' have?', 'The NOAA predictions for this station show ' + pattern + ' in this period.')]
        if mn:
            faq.append(('What is the tidal range at ' + short + '?', 'NOAA gives a mean range of tide of %.2f feet for station %s. In the next %d days the predicted tides go from %.1f feet to %.1f feet above MLLW.' % (mn, s['id'], len(days), low[1], top[1])))
        faq += [('When are the biggest tides at ' + short + '?', 'NOAA explains that tidal ranges are slightly larger at new moon and full moon. In this period those dates are ' + ', '.join(spring) + ' (Universal Time dates). The highest predicted tide in the table is %.1f feet on %s.' % (top[1], day_label(top[0][:10]))),
                ('Can I use this tide chart for navigation?', 'No. These are NOAA predictions for trip planning. Wind, pressure and river flow change the real water level. Check the official marine forecast and the NOAA station page before you go on the water.')]
        def extremes(kind):
            seen, out = set(), []
            for t_, v_, k_ in sorted((r for r in rows if r[2] == kind), key=lambda r: r[1], reverse=kind == 'H'):
                if t_[:10] not in seen:
                    seen.add(t_[:10])
                    out.append('<li><strong data-v="%.1f">%.1f ft</strong><span>%s · %s</span></li>' % (v_, v_, day_label(t_[:10]), clock(t_)))
                if len(out) == 5:
                    break
            return ''.join(out)
        moon_names = {'new': ('🌑', 'New moon'), 'first-quarter': ('🌓', 'First quarter'), 'full': ('🌕', 'Full moon'), 'last-quarter': ('🌗', 'Last quarter')}
        moon_html = ''.join('<li><span>' + moon_names[p['phase']][0] + '</span><strong>' + moon_names[p['phase']][1] + '</strong><small>' + day_label(p['utc'][:10]) + (' · larger tides' if p['phase'] in ('new', 'full') else ' · smaller tides') + '</small></li>' for p in moon if today <= p['utc'][:10] <= last)
        answer = station_answer(short, state, s['id'], pattern, mn, top[1])
        answer_words = word_count(answer)
        assert 40 <= answer_words <= 60, (s['path'], answer_words, answer)
        answer_html = station_answer_html(answer, noaa, s['id'])
        next_spring = next((day_label(p['utc'][:10]) for p in moon if p['phase'] in ('new', 'full') and today <= p['utc'][:10] <= last), '—')
        stats = ('<div><small>Mean tide range</small><strong data-v="%.2f">%.2f ft</strong></div>' % (mn, mn) if mn else '<div><small>Tides on most days</small><strong>' + tide_count_label + '</strong></div>') + '<div><small>Highest in ' + str(len(days)) + ' days</small><strong data-v="%.1f">%.1f ft</strong><span>%s</span></div>' % (top[1], top[1], day_label(top[0][:10])) + '<div><small>Lowest in ' + str(len(days)) + ' days</small><strong data-v="%.1f">%.1f ft</strong><span>%s</span></div>' % (low[1], low[1], day_label(low[0][:10])) + '<div><small>Next new or full moon</small><strong>' + next_spring + '</strong><span>larger tides</span></div>'
        osm = 'https://www.openstreetmap.org/?mlat=%.4f&amp;mlon=%.4f#map=12/%.4f/%.4f' % (s['lat'], s['lon'], s['lat'], s['lon'])
        weather = '<section class="conditions-card tide-weather" data-conditions-card data-lat="%s" data-lon="%s" data-salt="false" data-name="%s"><span class="eyebrow">WEATHER AT THE STATION</span><h2>%s weather now</h2><div data-card-weather><p>Scroll to this card to load the forecast.</p></div><div class="conditions-controls"><a href="/tools/weather/">Full fishing weather forecast ↗</a></div></section>' % (s['lat'], s['lon'], E(name, quote=True), E(short))
        body = ('<div class="tide-page" data-tide-page data-tz="' + str(s.get('tz') or 0) + '" data-dst="' + ('0' if s['state'] == 'HI' else '1') + '">'
                '<section class="tide-hero"><div class="wrap"><span class="eyebrow"><a href="/tides/">TIDE CHARTS</a> / <a href="/tides/' + slug(state) + '/">' + E(state.upper()) + '</a></span><h1>Tide chart for ' + E(name) + ', ' + E(state) + '</h1>'
                '<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> ' + answer_html + '</p></aside>'
                '<p class="tide-lead">High and low tides from NOAA station ' + s['id'] + ', in local time and feet above MLLW. Updated ' + day_label(today) + ', ' + today[:4] + '.</p>'
                '<h2 id="today" data-today-title>Tide times on ' + day_label(first_day) + '</h2><div class="tide-today" data-today-chips>' + today_cells + '</div>'
                + X.week_table(days, today, day_label) +
                '<div class="tide-live"><div class="tide-gauge" data-gauge hidden><svg viewBox="0 0 120 120" aria-hidden="true"><defs><clipPath id="gauge-clip"><circle cx="60" cy="60" r="54"/></clipPath></defs><circle cx="60" cy="60" r="54" fill="#0b2420" stroke="#fff9e955" stroke-width="2"/><g clip-path="url(#gauge-clip)"><g data-gauge-water><path class="wave wave-b" d="M-120 0 q15 -8 30 0 t30 0 t30 0 t30 0 t30 0 t30 0 t30 0 t30 0 t30 0 t30 0 t30 0 t30 0 V130 H-120z"/><path class="wave wave-a" d="M-120 0 q15 -7 30 0 t30 0 t30 0 t30 0 t30 0 t30 0 t30 0 t30 0 t30 0 t30 0 t30 0 t30 0 V130 H-120z"/></g></g></svg><div><small>WATER LEVEL NOW (ESTIMATE)</small><strong data-gauge-value></strong><span data-gauge-trend></span></div></div><p class="tide-next" data-tide-next role="status"></p></div>'
                '<div class="tide-stats">' + stats + '</div></div></section>'
                '<div class="wrap tide-body"><nav class="tide-nav" aria-label="Page sections"><a href="#chart">Tide chart</a><a href="#windows">Fishing times</a><a href="#calendar">Print calendar</a><a href="#tide-table">45-day table</a><a href="#extremes">Highest and lowest</a><a href="#station">Station</a><a href="#fishing">Fishing</a><a href="#questions">Questions</a>'
                '<span class="tide-tools"><button type="button" data-unit-toggle aria-pressed="false">Show meters</button><button type="button" data-print>Print</button></span></nav>'
                '<section id="chart"><h2>' + E(short) + ' tide chart</h2><div class="tide-controls" data-chart-controls hidden><div class="seg" role="group" aria-label="Chart length"><button type="button" data-win="1">1 day</button><button type="button" data-win="3">3 days</button><button type="button" data-win="7" aria-pressed="true">7 days</button></div><div class="seg"><button type="button" data-step="-1" aria-label="Earlier">←</button><button type="button" data-goto-today>Today</button><button type="button" data-step="1" aria-label="Later">→</button></div><label>Go to date <input type="date" data-chart-date min="' + first_day + '" max="' + list(days)[-1] + '" value="' + first_day + '"></label></div><p class="tide-readout" data-chart-readout role="status" hidden>Move over the chart to read the water level at any time.</p><div data-chart-live>' + chart([r for r in rows if r[0][:10] < (datetime.strptime(first_day, '%Y-%m-%d') + timedelta(days=7)).strftime('%Y-%m-%d')], name) + '</div></section>'
                + X.windows_section(s, short, win, day_label) + X.calendar_section(s, short, name + ', ' + state, X.local_phases(s, moon), today) +
                '<section id="tide-table"><h2>' + E(short) + ' tide table: next ' + str(len(days)) + ' days</h2><p class="small">Select a day to see it on the chart. The bar shows the size of the tide on each day: the difference between the highest and the lowest water.</p><div class="seg tide-filter" data-table-filter hidden role="group" aria-label="Days to show"><button type="button" data-filter="all" aria-pressed="true">All days</button><button type="button" data-filter="weekend">Weekends</button><button type="button" data-filter="moon">New and full moon</button><button type="button" data-filter="big">Largest tides</button></div><div class="field-table-scroll"><table class="tide-table tide-days"><caption>Source: NOAA CO-OPS predictions for station ' + s['id'] + ', retrieved ' + data['fetched'] + '. Local time. Height above MLLW.</caption><thead><tr><th>Date</th><th>High and low tides</th><th>Range</th></tr></thead><tbody>' + table + '</tbody></table></div></section>'
                '<section id="extremes"><h2>Highest and lowest tides at ' + E(short) + '</h2><div class="tide-cards"><article><h3>Five lowest tides</h3><p class="small">The most ground uncovers at these times. Check the height before you wade or launch.</p><ol class="tide-rank">' + extremes('L') + '</ol></article><article><h3>Five highest tides</h3><p class="small">The water reaches furthest up the shore at these times.</p><ol class="tide-rank">' + extremes('H') + '</ol></article></div>'
                '<h3>Moon phases in this period</h3><ul class="tide-moons">' + moon_html + '</ul><p class="small">Moon dates are in Universal Time from the NASA table. NOAA explains that <a href="' + SPRING_URL + '">tidal ranges are slightly larger at new moon and full moon</a>. See the year in the <a href="/tools/fishing-calendar/">fishing calendar</a>.</p></section>'
                + weather +
                '<section id="station"><h2>How the tide runs at ' + E(short) + '</h2>' + X.station_text(s, short, stations, km, pr) + '<h3>Station facts</h3><div class="field-table-scroll"><table class="tide-table tide-facts"><tbody>' + ''.join('<tr><th scope="row">' + k + '</th><td>' + v + '</td></tr>' for k, v in facts) + '<tr><th scope="row">Map</th><td><a href="' + osm + '">Open the station position on a map</a></td></tr></tbody></table></div>'
                '<p>A tide height is measured from MLLW, the average of the lower low water of each tidal day. A negative height is water below that level.</p></section>'
                '<section id="fishing"><h2>Fishing near ' + E(short) + '</h2>' + ('<p>Castward trip guides near this station:</p><ul class="tide-links">' + trip_html + '</ul>' if trip_html else '')
                + '<p>Before you fish, check the ' + ('<a href="' + lic + '">' + E(state) + ' fishing licence</a>' if lic in pages else '<a href="/fishing-licenses/">fishing licence for your destination</a>') + ', the <a href="/tools/weather/">fishing weather forecast</a> and the <a href="/tools/tides/">tide times for any other place</a>.</p>'
                + ('<h3>Tide charts for nearby stations</h3><ul class="tide-links">' + other_html + '</ul>' if other_html else '') + '<p><a class="btn" href="/tides/">All Castward tide charts</a></p></section>'
                '<section id="questions"><h2>' + E(short) + ' tide questions</h2>' + ''.join('<details><summary>' + E(q) + '</summary><p>' + E(a) + '</p></details>' for q, a in faq) + '</section>'
                '<p class="small tide-source">Source: <a href="' + noaa + '">NOAA tide predictions for station ' + s['id'] + '</a>, ' + E(data['sourceName']) + '. Predictions are not observations and are not for navigation.</p></div>'
                '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': [
                    {'@type': 'Article', 'headline': 'Tide chart for ' + name + ', ' + state, 'description': answer, 'mainEntityOfPage': 'https://castward.app' + s['path'], 'dateModified': today, 'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'}, 'citation': [noaa, DATUM_URL, SPRING_URL], 'contentLocation': {'@id': 'https://castward.app' + s['path'] + '#place'}},
                    {'@type': 'Place', '@id': 'https://castward.app' + s['path'] + '#place', 'name': name + ', ' + state, 'identifier': {'@type': 'PropertyValue', 'propertyID': 'NOAA station', 'value': s['id']}, 'geo': {'@type': 'GeoCoordinates', 'latitude': round(s['lat'], 4), 'longitude': round(s['lon'], 4)}},
                    {'@type': 'Dataset', 'name': name + ', ' + state + ' tide predictions', 'description': 'Predicted high and low tide times and heights in feet above MLLW for NOAA station ' + s['id'] + ', ' + first_day + ' to ' + list(days)[-1] + '.', 'url': 'https://castward.app' + s['path'], 'temporalCoverage': first_day + '/' + list(days)[-1], 'variableMeasured': 'Predicted tide height, feet above MLLW', 'isBasedOn': noaa, 'isAccessibleForFree': True, 'creator': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'}, 'spatialCoverage': {'@id': 'https://castward.app' + s['path'] + '#place'}},
                    {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]}).replace('</', '<\\/') + '</script></div>')
        place = short + ', ' + s['state']
        title = next((x for x in (place + ' tide chart: tide times today and calendar', place + ' tide chart today and tide calendar', place + ' tide chart and tide calendar', place + ' tide chart and calendar') if len(x) <= 60), place + ' tide chart')
        desc = next((x for x in (
            short + ', ' + state + ' tides: high and low times today and for 7 days, a calendar to print and fishing times. NOAA station ' + s['id'] + '.',
            short + ', ' + state + ' tides: high and low times for 7 days, printable calendar and fishing times. NOAA station ' + s['id'] + '.',
            short + ', ' + s['state'] + ' tides: 7-day high/low times, printable calendar and fishing times. NOAA ' + s['id'] + '.',
        ) if len(x) <= 158), short + ', ' + s['state'] + ' tide times and 45-day calendar. NOAA station ' + s['id'] + '.')
        add(s['path'], title, desc, body, 'tool')
        pages[s['path']]['geoAnswer'] = answer
        pages[s['path']]['atlasAssets'] = assets
        pages[s['path']]['placeName'] = short
        pages[s['path']]['modified'] = today
        for t, d in near_trips:
            path = t.get('canonicalPath', '/trips/' + t['id'] + '/')
            pages[path]['body'] += '<section class="wrap tide-link"><p>Tide chart for this trip: <a href="' + s['path'] + '">' + E(name) + ', ' + s['state'] + ' tide times</a> (NOAA station, about ' + str(max(1, round(d * 0.621))) + ' mi away).</p></section>'
    def spark(s):
        day = s['rows'][0][0][:10]
        pts = [(datetime.strptime(t_, '%Y-%m-%d %H:%M'), v_) for t_, v_, _ in s['rows'] if t_[:10] <= (datetime.strptime(day, '%Y-%m-%d') + timedelta(days=1)).strftime('%Y-%m-%d')]
        t0 = pts[0][0]
        span = (pts[-1][0] - t0).total_seconds() or 1
        lo, hi = min(v for _, v in pts), max(v for _, v in pts)
        out = []
        for (a_, va), (b_, vb) in zip(pts, pts[1:]):
            for i in range(9):
                f = i / 8
                tt = a_ + (b_ - a_) * f
                vv = va + (vb - va) * (1 - math.cos(math.pi * f)) / 2
                out.append('%.1f,%.1f' % (2 + 116 * (tt - t0).total_seconds() / span, 26 - 22 * (vv - lo) / ((hi - lo) or 1)))
        return '<svg class="tide-spark" viewBox="0 0 120 30" aria-hidden="true"><polyline fill="none" stroke="#1f6b62" stroke-width="1.8" points="' + ' '.join(out) + '"/></svg>'

    def hub_card(s, state_name):
        items = s['rows'][:2]
        return ('<li data-lat="%s" data-lon="%s" data-name="%s">' % (s['lat'], s['lon'], E((s['name'] + ' ' + state_name).lower(), quote=True)) + spark(s) + '<a href="' + s['path'] + '">' + E(s['name']) + '</a><small>' + day_label(items[0][0][:10]) + ': '
                + ' · '.join(('High ' if k == 'H' else 'Low ') + clock(t_) + ' (%.1f ft)' % v_ for t_, v_, k in items) + '</small></li>')

    popular = [next((s for s in stations if s['name'].lower().startswith(n)), None) for n in ('key west', 'homer', 'galveston', 'san diego', 'charleston', 'boston', 'seward', 'juneau')]
    popular = [s for s in popular if s][:6]
    groups = {}
    for s in stations:
        groups.setdefault(s['stateName'], []).append(s)
    hub = ('<div class="tide-page" data-tide-hub><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / TIDE CHARTS</span><h1>Tide charts for fishing places</h1>'
           '<p class="tide-lead">Castward has a tide chart for ' + str(len(stations)) + ' NOAA tide stations in ' + str(len(groups)) + ' US states: the primary NOAA ports and the stations next to the fishing trips in the atlas. Each page gives the high and low tide times for the next ' + str(DAYS) + ' days, the station facts and the trips near it.</p>'
           '<div class="tide-find"><label for="tide-search">Find a tide station</label><div><input id="tide-search" type="search" placeholder="Key West, Homer, Galveston…" autocomplete="off" data-hub-search><button type="button" class="btn" data-hub-near>Nearest to me</button></div><p data-hub-status role="status"></p></div></div></section>'
           '<div class="wrap tide-body"><section data-hub-nearest hidden><h2>Nearest tide stations</h2><ul class="tide-list" data-hub-nearest-list></ul></section>'
           '<section data-hub-popular><h2>Popular tide stations</h2><ul class="tide-list">' + ''.join(hub_card(s, s['stateName']).replace('<li data-lat', '<li data-popular data-lat', 1) for s in popular) + '</ul></section>'
           '<nav class="tide-states" aria-label="States">' + ''.join('<a href="#' + slug(g) + '">' + E(g) + ' <small>' + str(len(groups[g])) + '</small></a>' for g in sorted(groups)) + '</nav>'
           + ''.join('<section data-hub-group><h2 id="' + slug(g) + '"><a href="/tides/' + slug(g) + '/">' + E(g) + ' tide charts</a></h2><ul class="tide-list">' + ''.join(hub_card(s, g) for s in sorted(groups[g], key=lambda s: s['name'])) + '</ul></section>' for g in sorted(groups))
           + '<p data-hub-empty hidden>No station matches. Use the <a href="/tools/tides/">tide times tool</a> for any other coast.</p>'
           '<p class="small tide-source">For any other coast, use the <a href="/tools/tides/">tide times tool</a>. Source: ' + E(data['sourceName']) + '. See also the <a href="/tools/fishing-calendar/">fishing calendar</a> for new moon and full moon dates.</p></div></div>')
    add('/tides/', 'Tide charts for fishing: tide times by station', 'Tide charts for ' + str(len(stations)) + ' NOAA tide stations in the United States: high and low tide times for the next ' + str(DAYS) + ' days, by state.', hub, 'tool')
    pages['/tides/']['atlasAssets'] = assets
    pages['/tides/']['modified'] = today
    for g, group in groups.items():
        path = '/tides/' + slug(g) + '/'
        group = sorted(group, key=lambda s: s['name'])
        lic = '/fishing-licenses/us-' + slug(g) + '/'
        ranged = [s for s in group if s['datums'].get('MN')]
        first_day = group[0]['rows'][0][0][:10]
        rows = ''.join('<tr><th scope="row"><a href="' + s['path'] + '">' + E(s['name']) + '</a></th><td>' + ' · '.join(('High ' if k == 'H' else 'Low ') + clock(t_) + ' (%.1f ft)' % v_ for t_, v_, k in [r for r in s['rows'] if r[0][:10] == s['rows'][0][0][:10]]) + '</td><td>' + ('%.2f ft' % s['datums']['MN'] if s['datums'].get('MN') else '—') + '</td><td>' + s['id'] + '</td></tr>' for s in group)
        trips_near, seen = [], set()
        for s in group:
            for x in s['trips']:
                tr = trip_by.get(x['id'])
                if tr and tr['id'] not in seen and tr.get('canonicalPath', '/trips/' + tr['id'] + '/') in pages:
                    seen.add(tr['id'])
                    trips_near.append(tr)
        many = 'station' if len(group) == 1 else 'stations'
        faq = [('How many tide charts does Castward have for ' + g + '?', 'Castward has a 45-day tide chart for ' + str(len(group)) + ' NOAA tide ' + many + ' in ' + g + ': ' + '; '.join(s['name'] for s in group).rstrip('.') + '.')]
        if len(ranged) > 1:
            big, small = max(ranged, key=lambda s: s['datums']['MN']), min(ranged, key=lambda s: s['datums']['MN'])
            faq.append(('Where is the tide range largest in ' + g + '?', 'Among these stations, NOAA gives the largest mean range of tide at ' + big['name'] + ' (%.2f feet)' % big['datums']['MN'] + ' and the smallest at ' + small['name'] + ' (%.2f feet).' % small['datums']['MN']))
        faq.append(('Where do the ' + g + ' tide times come from?', 'Each table uses NOAA CO-OPS tide predictions for the named station. Heights are in feet above MLLW and times are local time at the station. Predictions are not for navigation.'))
        order = {s['id']: n for n, s in enumerate(sorted(group, key=lambda s: (-s['lat'], s['lon'])), 1)}  # numbered north to south
        max_mn = max([s['datums']['MN'] for s in ranged] or [1])
        next_moon = next(((('New moon' if p_['phase'] == 'new' else 'Full moon'), day_label(p_['utc'][:10])) for p_ in moon if p_['phase'] in ('new', 'full') and today <= p_['utc'][:10] <= last), None)

        def spark_fill(s):
            svg = spark(s)
            pts = svg.split('points="')[1].split('"')[0]
            return ('<svg class="state-spark" viewBox="0 0 120 30" preserveAspectRatio="none" aria-hidden="true"><polygon fill="#26776d" opacity=".16" points="2,30 ' + pts + ' 118,30"/><polyline fill="none" stroke="#1f6b62" stroke-width="1.6" vector-effect="non-scaling-stroke" points="' + pts + '"/></svg>')

        def state_card(s):
            day = s['rows'][0][0][:10]
            todays = [r for r in s['rows'] if r[0][:10] == day]
            ev = [r for r in s['rows'] if r[0][:10] <= (datetime.strptime(day, '%Y-%m-%d') + timedelta(days=3)).strftime('%Y-%m-%d')]
            mn = s['datums'].get('MN')
            return ('<li class="state-card" data-n="' + str(order[s['id']]) + '" data-lat="%s" data-range="%s" data-name="%s" data-tz="%s" data-dst="%s" data-ev="%s">' % (s['lat'], mn or 0, E(s['name'].lower(), quote=True), s.get('tz') or 0, '0' if s['state'] == 'HI' else '1', E(json.dumps(ev, separators=(',', ':')), quote=True))
                    + '<a class="state-card-link" href="' + s['path'] + '"><span class="state-num">' + str(order[s['id']]) + '</span><span class="state-name">' + E(s['name']) + '</span></a>'
                    + '<p class="state-live" data-live>' + day_label(day) + '</p>' + spark_fill(s)
                    + '<div class="pills">' + ''.join('<span class="pill pill-' + k + '"><b>' + ('High' if k == 'H' else 'Low') + '</b> ' + clock(t_) + ' <i>%.1f ft</i></span>' % v_ for t_, v_, k in todays) + '</div>'
                    + '<p class="state-foot">' + ('<span class="range"><span class="bar"><i style="width:%d%%"></i></span><em>%.2f ft mean range</em></span>' % (round(100 * mn / max_mn), mn) if mn else '<span></span>') + '<a href="' + s['path'] + '">45-day chart →</a></p></li>')

        def state_map():
            lats, lons = [s['lat'] for s in group], [s['lon'] for s in group]
            mid = math.cos(math.radians((min(lats) + max(lats)) / 2))
            w, h = max((max(lons) - min(lons)) * mid, 0.3), max(max(lats) - min(lats), 0.3)
            scale = min(420 / w, 300 / h)
            ox, oy = (500 - w * scale) / 2, (360 - h * scale) / 2
            dots = ''
            for s in sorted(group, key=lambda s: order[s['id']]):
                x, y = ox + (s['lon'] - min(lons)) * mid * scale, oy + (max(lats) - s['lat']) * scale
                dots += '<a href="' + s['path'] + '" data-map-n="' + str(order[s['id']]) + '"><title>' + E(s['name']) + '</title><circle cx="%.1f" cy="%.1f" r="12"/><text x="%.1f" y="%.1f">' % (x, y, x, y + 4) + str(order[s['id']]) + '</text></a>'
            grid = ''.join('<line x1="0" y1="%d" x2="500" y2="%d"/>' % (y_, y_) for y_ in range(60, 360, 60)) + ''.join('<line x1="%d" y1="0" x2="%d" y2="360"/>' % (x_, x_) for x_ in range(100, 500, 100))
            return ('<figure class="state-map"><svg viewBox="0 0 500 360" role="img" aria-label="Positions of the ' + E(g, quote=True) + ' tide stations, north at the top"><g class="state-map-grid">' + grid + '</g><text class="state-map-n" x="484" y="22">N ↑</text>' + dots + '</svg><figcaption>Station positions by latitude and longitude, north at the top. The numbers match the cards. This is a position sketch, not a chart.</figcaption></figure>')

        tiles = '<div><small>Stations</small><strong>' + str(len(group)) + '</strong><span>NOAA predictions</span></div>'
        if len(ranged) > 1:
            tiles += '<div><small>Largest mean range</small><strong>%.2f ft</strong><span>' % big['datums']['MN'] + E(big['name'].split(',')[0] + (')' if big['name'].split(',')[0].count('(') > big['name'].split(',')[0].count(')') else '')) + '</span></div><div><small>Smallest mean range</small><strong>%.2f ft</strong><span>' % small['datums']['MN'] + E(small['name'].split(',')[0] + (')' if small['name'].split(',')[0].count('(') > small['name'].split(',')[0].count(')') else '')) + '</span></div>'
        if next_moon:
            tiles += '<div><small>Next ' + next_moon[0].lower() + '</small><strong>' + next_moon[1] + '</strong><span>larger tides</span></div>'
        cmp_rows = ''.join('<tr><th scope="row"><span class="state-num">' + str(order[s['id']]) + '</span> <a href="' + s['path'] + '">' + E(s['name']) + '</a><small>NOAA ' + s['id'] + '</small></th><td class="pills">' + ''.join('<span class="pill pill-' + k + '"><b>' + ('High' if k == 'H' else 'Low') + '</b> ' + clock(t_) + ' <i>%.1f ft</i></span>' % v_ for t_, v_, k in [r for r in s['rows'] if r[0][:10] == s['rows'][0][0][:10]]) + '</td><td class="range">' + ('<span class="bar"><i style="width:%d%%"></i></span><em>%.2f ft</em>' % (round(100 * s['datums']['MN'] / max_mn), s['datums']['MN']) if s['datums'].get('MN') else '<em>no value</em>') + '</td></tr>' for s in sorted(group, key=lambda s: -(s['datums'].get('MN') or 0)))
        if len(ranged) > 1:
            big_short = big['name'].split(',')[0] + (')' if big['name'].split(',')[0].count('(') > big['name'].split(',')[0].count(')') else '')
            small_short = small['name'].split(',')[0] + (')' if small['name'].split(',')[0].count('(') > small['name'].split(',')[0].count(')') else '')
            moon_clause = (' The next ' + next_moon[0].lower() + ' on ' + next_moon[1] + ' brings larger <a href="' + SPRING_URL + '">spring tides</a>.') if next_moon else ''
            geo_box = ('<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> '
                       + E(g) + ' has ' + str(len(group)) + ' official NOAA CO-OPS tide ' + many + ' on Castward with 45-day local times and heights in feet above <a href="' + DATUM_URL + '">MLLW</a>. '
                       + 'Mean tide range runs from %.2f ft at %s to %.2f ft at %s.' % (small['datums']['MN'], E(small_short), big['datums']['MN'], E(big_short))
                       + moon_clause + '</p></aside>')
        else:
            moon_clause = (' The next ' + next_moon[0].lower() + ' on ' + next_moon[1] + ' brings larger <a href="' + SPRING_URL + '">spring tides</a>.') if next_moon else ''
            geo_box = ('<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> '
                       + E(g) + ' includes ' + str(len(group)) + ' official NOAA CO-OPS tide ' + many + ' on Castward with 45-day local high and low times measured in feet above <a href="' + DATUM_URL + '">MLLW</a>.'
                       + moon_clause + ' Open any station card below for hourly tide windows and a printable 45-day chart.</p></aside>')
        state_ld = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'Article', 'headline': g + ' tide charts', 'mainEntityOfPage': 'https://castward.app' + path, 'dateModified': today, 'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'}, 'citation': [DATUM_URL, SPRING_URL]},
            {'@type': 'Dataset', 'name': g + ' NOAA tide predictions', 'description': 'Predicted 45-day high and low tide times and heights in feet above MLLW across ' + str(len(group)) + ' NOAA CO-OPS ' + many + ' in ' + g + '.', 'url': 'https://castward.app' + path, 'temporalCoverage': first_day + '/' + last, 'variableMeasured': 'Predicted tide height, feet above MLLW', 'isBasedOn': DATUM_URL, 'isAccessibleForFree': True, 'creator': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'}},
            {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a_}} for q, a_ in faq]},
        ]}
        body = ('<div class="tide-page" data-tide-state><section class="tide-hero"><div class="wrap"><span class="eyebrow"><a href="/tides/">TIDE CHARTS</a> / ' + E(g.upper()) + '</span><h1>' + E(g) + ' tide charts</h1>'
                + geo_box +
                '<p class="tide-lead">Tide times for ' + str(len(group)) + ' NOAA tide ' + many + ' in ' + E(g) + '. Each card gives the tides on ' + day_label(first_day) + ' and the mean tide range. Open a station for its 45-day tide chart.</p>'
                + X.state_text(g, group, pr).replace('<p>', '<p class="tide-lead">', 1) + '<div class="tide-stats">' + tiles + '</div></div></section>'
                '<div class="wrap tide-body">' + tide_state_figure(slug(g)) + '<section class="state-top"><div><h2>' + E(g) + ' tide times by station</h2>'
                + ('<div class="state-tools"><input type="search" placeholder="Filter stations" aria-label="Filter stations" data-state-filter><div class="seg" role="group" aria-label="Sort stations"><button type="button" data-sort="north" aria-pressed="true">North to south</button><button type="button" data-sort="name">A to Z</button><button type="button" data-sort="range">Largest range</button></div></div>' if len(group) > 3 else '')
                + '<p class="small" data-state-note>Times are local time at each station. Heights are in feet above MLLW.</p><div class="state-soon" data-state-soon hidden><h3>Next tides in ' + E(g) + '</h3><ol></ol></div></div>' + (state_map() if len(group) > 1 else '') + '</section>'
                '<ul class="state-cards" data-state-cards>' + ''.join(state_card(s) for s in sorted(group, key=lambda s: order[s['id']])) + '</ul>'
                '<section><h2>Compare ' + E(g) + ' tide stations</h2><p class="small">Stations are in order of mean tide range. The bar shows each range against the largest in ' + E(g) + '.</p><div class="field-table-scroll"><table class="tide-table tide-days state-compare"><thead><tr><th>Station</th><th>Tides on ' + day_label(first_day) + '</th><th>Mean range</th></tr></thead><tbody>' + cmp_rows + '</tbody></table></div><p class="small">Source: ' + E(data['sourceName']) + ', retrieved ' + data['fetched'] + '. Mean range is the NOAA difference between mean high water and mean low water.</p></section>'
                + ('<section><h2>Fishing trips near these stations</h2><ul class="tide-links state-trips">' + ''.join('<li><a href="' + tr.get('canonicalPath', '/trips/' + tr['id'] + '/') + '">' + E(tr['title']) + '</a></li>' for tr in trips_near[:8]) + '</ul></section>' if trips_near else '')
                + '<section><h2>Before you fish in ' + E(g) + '</h2><div class="state-next">' + ('<a href="' + lic + '"><strong>' + E(g) + ' fishing licence</strong><span>Who needs one, prices and the official link</span></a>' if lic in pages else '<a href="/fishing-licenses/"><strong>Fishing licence</strong><span>Prices and official links</span></a>') + '<a href="/tools/weather/"><strong>Fishing weather forecast</strong><span>Wind, rain and pressure for 7 days</span></a><a href="/tools/fishing-calendar/"><strong>Fishing calendar</strong><span>New moon and full moon dates</span></a><a href="/tools/tides/"><strong>Tide times for any coast</strong><span>For a place with no station here</span></a></div><p><a class="btn" href="/tides/">All tide charts</a></p></section>'
                '<section><h2>' + E(g) + ' tide questions</h2>' + ''.join('<details><summary>' + E(q) + '</summary><p>' + E(a_) + '</p></details>' for q, a_ in faq) + '</section></div>'
                '<script type="application/ld+json">' + json.dumps(state_ld).replace('</', '<\\/') + '</script></div>')
        add(path, g + ' tide charts: tide times by station', 'Tide charts for ' + g + ': tide times today and the mean tide range for ' + str(len(group)) + ' NOAA ' + many + ', each with a 45-day tide table.', body, 'tool')
        pages[path]['atlasAssets'] = assets
        pages[path]['modified'] = today
        pages[path]['noindex'] = len(group) < 2  # a one-station state repeats its station page
        if lic in pages and not pages[lic].get('noindex') and not pages[lic].get('redirectTo'):
            tide_target = path if len(group) >= 2 else group[0]['path']
            tide_label = E(g) + ' NOAA tide charts (' + str(len(group)) + ' ' + many + ')' if len(group) >= 2 else E(group[0]['name']) + ', ' + E(g) + ' NOAA tide chart'
            if tide_target not in pages[lic]['body']:
                if g == 'Pennsylvania':
                    tide_card = '<section class="lic-step tide-link"><h2>Tidal Delaware River charts for Pennsylvania</h2><p>Fishing tidal river waters? Check 45-day local high and low tide windows on the <a href="' + tide_target + '">' + tide_label + '</a> before heading out.</p></section>'
                else:
                    tide_card = '<section class="lic-step tide-link"><h2>Coastal tide charts for ' + E(g) + '</h2><p>Planning a saltwater trip? Check 45-day local high and low tide windows on the <a href="' + tide_target + '">' + tide_label + '</a> before heading out.</p></section>'
                marker = '<section class="lic-step lic-more"'
                if marker in pages[lic]['body']:
                    pages[lic]['body'] = pages[lic]['body'].replace(marker, tide_card + marker, 1)
                else:
                    pages[lic]['body'] += '<div class="wrap">' + tide_card + '</div>'
    return len(stations)
