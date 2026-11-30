"""Local tide chart pages: one page for each NOAA tide prediction station near a Castward saltwater trip."""
import hashlib
import json
import math
import re
from datetime import date, datetime, timedelta
from html import escape as E

STATES = {'AK': 'Alaska', 'AL': 'Alabama', 'CA': 'California', 'DE': 'Delaware', 'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'LA': 'Louisiana', 'MA': 'Massachusetts', 'MD': 'Maryland', 'ME': 'Maine', 'MS': 'Mississippi', 'NC': 'North Carolina', 'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NY': 'New York', 'OR': 'Oregon', 'RI': 'Rhode Island', 'SC': 'South Carolina', 'TX': 'Texas', 'WA': 'Washington'}
DATUM_URL = 'https://tidesandcurrents.noaa.gov/datum_options.html'
SPRING_URL = 'https://oceanservice.noaa.gov/facts/springtide.html'
DAYS = 45
SMALL = {'Of', 'The', 'And', 'At', 'In', 'On'}


def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def tidy(name):
    """NOAA writes some station names in capitals. Keep abbreviations such as USCG."""
    if name != name.upper():
        return name
    words = [w if w in ('USCG', 'NOAA', 'USS', 'ICWW') else w.capitalize() for w in name.split(' ')]
    return ' '.join(w.lower() if w in SMALL and i else w for i, w in enumerate(words))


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
    pts = [(datetime.strptime(t, '%Y-%m-%d %H:%M'), v) for t, v, _ in rows]
    start, end = pts[0][0].replace(hour=0, minute=0), pts[-1][0]
    span = (end - start).total_seconds()
    lo, hi = min(v for _, v in pts), max(v for _, v in pts)
    pad = (hi - lo) * 0.12 or 0.5
    X = lambda t: 50 + 930 * (t - start).total_seconds() / span
    Y = lambda v: 20 + 190 * (1 - (v - (lo - pad)) / ((hi + pad) - (lo - pad)))
    path = []
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        for i in range(13):
            f = i / 12
            path.append('%.1f,%.1f' % (X(t0 + (t1 - t0) * f), Y(v0 + (v1 - v0) * (1 - math.cos(math.pi * f)) / 2)))
    grid = ''
    day = start
    while day <= end:
        grid += '<line x1="%.1f" y1="20" x2="%.1f" y2="210" stroke="#d1d9c8"/><text x="%.1f" y="232" font-size="12" fill="#46654e">%s</text>' % (X(day), X(day), X(day) + 4, day.strftime('%a') + ' ' + str(day.day))
        day += timedelta(days=1)
    zero = '<line x1="50" y1="%.1f" x2="980" y2="%.1f" stroke="#9aa5b5" stroke-dasharray="4 4"/><text x="4" y="%.1f" font-size="12" fill="#46654e">0 ft</text>' % (Y(0), Y(0), Y(0) + 4) if lo - pad < 0 < hi + pad else ''
    return ('<figure class="tide-figure"><svg viewBox="0 0 1000 240" role="img" aria-label="Seven-day tide chart for ' + E(name, quote=True) + '">' + grid + zero
            + '<text x="4" y="%.1f" font-size="12" fill="#46654e">%.1f ft</text><text x="4" y="%.1f" font-size="12" fill="#46654e">%.1f ft</text>' % (Y(hi) + 4, hi, Y(lo) + 4, lo)
            + '<polyline fill="none" stroke="#26776d" stroke-width="2.5" points="' + ' '.join(path) + '"/></svg><figcaption>Seven days of tide at ' + E(name) + '. The curve is drawn between the NOAA predicted highs and lows. Heights are in feet above MLLW.</figcaption></figure>')


def install(pages, root, add, trips):
    data = json.loads((root/'src/tide-stations.json').read_text())
    moon = json.loads((root/'src/moon-phases.json').read_text())['phases']
    today = date.today().isoformat()
    last = (date.today() + timedelta(days=DAYS)).isoformat()
    trip_by = {t['id']: t for t in trips}
    css = '/assets/tide-stations.css?v=' + hashlib.sha256((root/'public/assets/tide-stations.css').read_bytes()).hexdigest()[:12]
    assets = '<link rel="stylesheet" href="/assets/field-reference.css"><link rel="stylesheet" href="' + css + '">'
    stations = []
    for s in data['stations']:
        rows = [r for r in s['predictions'] if today <= r[0][:10] <= last]
        if len(rows) < 30:
            continue  # data file is out of date for this station: do not publish an empty table
        s = dict(s, rows=rows, name=tidy(s['name']), stateName=STATES[s['state']])
        s['path'] = '/tides/' + slug(s['stateName']) + '/' + slug(s['name']) + '/'
        stations.append(s)
    assert len({s['path'] for s in stations}) == len(stations)
    by_id = {s['id']: s for s in stations}
    all_names = {s['id']: tidy(s['name']) for s in data['stations']}
    for s in stations:
        name, state, rows = s['name'], s['stateName'], s['rows']
        short = name.split(',')[0]
        days = {}
        for t, v, k in rows:
            days.setdefault(t[:10], []).append((t, v, k))
        first_day = next(iter(days))
        today_cells = ''.join('<div><small>' + ('High' if k == 'H' else 'Low') + '</small><strong>' + clock(t) + '</strong><span>' + ('%.1f' % v) + ' ft</span></div>' for t, v, k in days[first_day])
        phase_by = {}
        for p in moon:
            phase_by[p['utc'][:10]] = p['phase']
        table = ''
        for day, items in days.items():
            ph = phase_by.get(day)
            mark = {'new': ' 🌑 New moon', 'full': ' 🌕 Full moon'}.get(ph, '')
            table += '<tr><th scope="row">' + day_label(day) + ('<small>' + mark + '</small>' if mark else '') + '</th><td>' + '</td><td>'.join(('<b>H</b> ' if k == 'H' else '<b>L</b> ') + clock(t) + ' · ' + ('%.1f' % v) + ' ft' for t, v, k in items[:4]) + '</td>' + '<td></td>' * (4 - len(items[:4])) + '</tr>'
        top = max(rows, key=lambda r: r[1])
        low = min(rows, key=lambda r: r[1])
        per_day = round(len(rows) / len(days))
        pattern = 'two high tides and two low tides' if per_day >= 4 else ('one high tide and one low tide' if per_day <= 2 else 'a mix of one and two high tides')
        mn, gt = s['datums'].get('MN'), s['datums'].get('GT')
        kind = 'a harmonic station: NOAA computes its predictions from the tidal constituents measured there' if s['type'] == 'R' else 'a subordinate station: NOAA computes its predictions from a reference station' + (' (' + E(all_names.get(s['reference_id'], 'station ' + s['reference_id'])) + ', ' + s['reference_id'] + ')' if s.get('reference_id') else '') + ' with time and height offsets'
        noaa = 'https://tidesandcurrents.noaa.gov/noaatidepredictions.html?id=' + s['id']
        facts = [('NOAA station', '<a href="' + noaa + '">' + s['id'] + ' — ' + E(name) + '</a>'), ('Station type', kind[0].upper() + kind[1:] + '.'), ('Position', '%.4f, %.4f' % (s['lat'], s['lon']))]
        if mn:
            facts.append(('Mean range of tide', '%.2f ft (the difference between mean high water and mean low water)' % mn))
        if gt:
            facts.append(('Great diurnal range', '%.2f ft (mean higher high water to mean lower low water)' % gt))
        facts += [('Highest predicted tide, next ' + str(len(days)) + ' days', '%.1f ft on %s at %s' % (top[1], day_label(top[0][:10]), clock(top[0]))), ('Lowest predicted tide, next ' + str(len(days)) + ' days', '%.1f ft on %s at %s' % (low[1], day_label(low[0][:10]), clock(low[0]))), ('Height datum', '<a href="' + DATUM_URL + '">MLLW, Mean Lower Low Water</a>'), ('Times', 'Local time at the station, with daylight time when it applies')]
        near_trips = [(trip_by[t['id']], t['km']) for t in s['trips'] if t['id'] in trip_by]
        near_trips = [(t, d) for t, d in near_trips if t.get('canonicalPath', '/trips/' + t['id'] + '/') in pages and not pages[t.get('canonicalPath', '/trips/' + t['id'] + '/')].get('redirectTo')]
        trip_html = ''.join('<li><a href="' + t.get('canonicalPath', '/trips/' + t['id'] + '/') + '">' + E(t['title']) + '</a> <span class="small">· about ' + str(max(1, round(d * 0.621))) + ' mi from the station</span></li>' for t, d in near_trips[:6])
        lic = '/fishing-licenses/us-' + slug(state) + '/'
        others = sorted((o for o in stations if o['id'] != s['id']), key=lambda o: km(s, o))[:5]
        other_html = ''.join('<li><a href="' + o['path'] + '">' + E(o['name']) + ', ' + o['state'] + '</a> <span class="small">· ' + str(round(km(s, o) * 0.621)) + ' mi</span></li>' for o in others if km(s, o) < 400)
        spring = [day_label(p['utc'][:10]) + ' (' + ('new' if p['phase'] == 'new' else 'full') + ' moon)' for p in moon if p['phase'] in ('new', 'full') and today <= p['utc'][:10] <= last]
        faq = [('What are the tide times at ' + short + ' today?', 'On ' + day_label(first_day) + ' the NOAA predictions for ' + name + ' are: ' + '; '.join(('high' if k == 'H' else 'low') + ' tide at ' + clock(t) + ' (' + ('%.1f' % v) + ' ft)' for t, v, k in days[first_day]) + '. The table on this page gives the next ' + str(len(days)) + ' days.'),
               ('How many tides a day does ' + short + ' have?', 'The NOAA predictions for this station show ' + pattern + ' on most days in this period.')]
        if mn:
            faq.append(('What is the tidal range at ' + short + '?', 'NOAA gives a mean range of tide of %.2f feet for station %s. In the next %d days the predicted tides go from %.1f feet to %.1f feet above MLLW.' % (mn, s['id'], len(days), low[1], top[1])))
        faq += [('When are the biggest tides at ' + short + '?', 'NOAA explains that tidal ranges are slightly larger at new moon and full moon. In this period those dates are ' + ', '.join(spring) + ' (Universal Time dates). The highest predicted tide in the table is %.1f feet on %s.' % (top[1], day_label(top[0][:10]))),
                ('Can I use this tide chart for navigation?', 'No. These are NOAA predictions for trip planning. Wind, pressure and river flow change the real water level. Check the official marine forecast and the NOAA station page before you go on the water.')]
        body = ('<section class="wrap tide-page"><span class="eyebrow">TIDE CHART / ' + E(state.upper()) + '</span><h1>Tide chart for ' + E(name) + ', ' + E(state) + '</h1>'
                '<p class="tide-lead">Tide times for ' + E(name) + ' from NOAA station ' + s['id'] + '. The table gives each predicted high and low tide for the next ' + str(len(days)) + ' days, in local time, with the height in feet above MLLW. Updated ' + day_label(today) + ', ' + today[:4] + '.</p>'
                '<nav class="field-local-nav" aria-label="Page sections"><a href="#today">Today</a> · <a href="#tide-table">Tide table</a> · <a href="#station">Station facts</a> · <a href="#fishing">Fishing near here</a> · <a href="#questions">Questions</a></nav>'
                '<section id="today"><h2>Tide times on ' + day_label(first_day) + '</h2><div class="tide-today">' + today_cells + '</div>' + chart([r for r in rows if r[0][:10] <= (date.today() + timedelta(days=7)).isoformat()], name) + '</section>'
                '<section id="tide-table"><h2>' + E(short) + ' tide table: next ' + str(len(days)) + ' days</h2><div class="field-table-scroll"><table class="tide-table"><caption>H = high tide, L = low tide. Source: NOAA CO-OPS predictions for station ' + s['id'] + ', retrieved ' + data['fetched'] + '.</caption><thead><tr><th>Date</th><th colspan="4">Tides (local time · height above MLLW)</th></tr></thead><tbody>' + table + '</tbody></table></div></section>'
                '<section id="station"><h2>About the ' + E(short) + ' tide station</h2><div class="field-table-scroll"><table class="tide-table"><tbody>' + ''.join('<tr><th scope="row">' + k + '</th><td>' + v + '</td></tr>' for k, v in facts) + '</tbody></table></div>'
                '<p>A tide height is measured from MLLW, the average of the lower low water of each tidal day. A negative height is water below that level. NOAA explains that <a href="' + SPRING_URL + '">tidal ranges are slightly larger at new moon and full moon</a>. See the dates for the year in the <a href="/tools/fishing-calendar/">fishing calendar</a>.</p></section>'
                '<section id="fishing"><h2>Fishing near ' + E(short) + '</h2>' + ('<p>Castward trip guides near this station:</p><ul>' + trip_html + '</ul>' if trip_html else '')
                + '<p>Before you fish, check the ' + ('<a href="' + lic + '">' + E(state) + ' fishing licence</a>' if lic in pages else '<a href="/fishing-licenses/">fishing licence for your destination</a>') + ', the <a href="/tools/weather/">fishing weather forecast</a> and the <a href="/tools/tides/">tide times for any other place</a>.</p>'
                + ('<h3>Tide charts for nearby stations</h3><ul>' + other_html + '</ul>' if other_html else '') + '<p><a href="/tides/">All Castward tide charts</a></p></section>'
                '<section id="questions"><h2>' + E(short) + ' tide questions</h2>' + ''.join('<details><summary>' + E(q) + '</summary><p>' + E(a) + '</p></details>' for q, a in faq) + '</section>'
                '<p class="small">Source: <a href="' + noaa + '">NOAA tide predictions for station ' + s['id'] + '</a>, ' + E(data['sourceName']) + '. Predictions are not observations and are not for navigation.</p>'
                '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': [
                    {'@type': 'Article', 'headline': 'Tide chart for ' + name + ', ' + state, 'mainEntityOfPage': 'https://castward.app' + s['path'], 'dateModified': today, 'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'}, 'citation': [noaa, DATUM_URL, SPRING_URL], 'contentLocation': {'@type': 'Place', 'name': name + ', ' + state, 'geo': {'@type': 'GeoCoordinates', 'latitude': s['lat'], 'longitude': s['lon']}}},
                    {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]}).replace('</', '<\\/') + '</script></section>')
        title = short + ' tide chart: tide times today, ' + s['state']
        if len(title) > 60:
            title = short + ' tide chart, ' + s['state']
        add(s['path'], title, 'Tide chart for ' + name + ', ' + state + ': high and low tide times today and for the next ' + str(len(days)) + ' days, from NOAA station ' + s['id'] + '.', body, 'tool')
        pages[s['path']]['atlasAssets'] = assets
        pages[s['path']]['modified'] = today
        for t, d in near_trips:
            path = t.get('canonicalPath', '/trips/' + t['id'] + '/')
            pages[path]['body'] += '<section class="wrap tide-link"><p>Tide chart for this trip: <a href="' + s['path'] + '">' + E(name) + ', ' + s['state'] + ' tide times</a> (NOAA station, about ' + str(max(1, round(d * 0.621))) + ' mi away).</p></section>'
    groups = {}
    for s in stations:
        groups.setdefault(s['stateName'], []).append(s)
    hub = ('<section class="wrap tide-page"><span class="eyebrow">CASTWARD / TIDE CHARTS</span><h1>Tide charts for fishing places</h1>'
           '<p class="tide-lead">Castward has a tide chart for ' + str(len(stations)) + ' NOAA tide stations in ' + str(len(groups)) + ' US states, each next to a fishing trip in the atlas. Each page gives the high and low tide times for the next ' + str(DAYS) + ' days, the station facts and the trips near it. For any other coast, use the <a href="/tools/tides/">tide times tool</a>.</p>'
           + ''.join('<h2 id="' + slug(g) + '">' + E(g) + ' tide charts</h2><ul class="tide-list">' + ''.join('<li><a href="' + s['path'] + '">' + E(s['name']) + '</a></li>' for s in sorted(groups[g], key=lambda s: s['name'])) + '</ul>' for g in sorted(groups))
           + '<p class="small">Source: ' + E(data['sourceName']) + '. See also the <a href="/tools/fishing-calendar/">fishing calendar</a> for new moon and full moon dates.</p></section>')
    add('/tides/', 'Tide charts for fishing: tide times by station', 'Tide charts for ' + str(len(stations)) + ' NOAA stations next to Castward fishing trips: high and low tide times for the next ' + str(DAYS) + ' days, by state.', hub, 'tool')
    pages['/tides/']['atlasAssets'] = assets
    pages['/tides/']['modified'] = today
    return len(stations)
