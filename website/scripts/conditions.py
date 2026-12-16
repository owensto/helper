"""Forecast pages and lightweight trip entry points share the atlas location contract."""
import hashlib
import json
import math
from html import escape as E
from urllib.parse import urlencode
from tool_images import TOOL_HERO_CSS, tool_hero_figure

SAFETY = 'Tide and weather data are forecasts. Check official marine forecasts before you go.'


META = {
    'tides': ('Tide Chart for Fishing: Free 3-Day NOAA Tide Table', 'Free 3-day fishing tide chart from the nearest NOAA CO-OPS station: high and low times, MLLW heights, and spring and neap tide dates.'),
    'weather': ('Fishing Weather Forecast: 7-Day Wind, Pressure & Rain', 'Free 7-day fishing weather forecast for any water: hourly wind speed, gusts, rain, barometric pressure, and sunrise and sunset times.'),
}
_SPRING = 'https://oceanservice.noaa.gov/facts/springtide.html'
_DATUM = 'https://tidesandcurrents.noaa.gov/datum_options.html'
_MOON = 'https://oceanservice.noaa.gov/facts/moon-tide.html'
_TIDE_FAQ = [
    ('What is the best tide for fishing?', 'The sources for this page do not name one best tide. The table shows when the water moves: the hours between each high and low. The flow is weakest near the turn of the tide. Ask a local guide or tackle shop which stage is best on your water.'),
    ('Where do the tide times come from?', 'For United States coasts the tool uses predictions from the nearest NOAA CO-OPS tide station. For other coasts, or where no station is near, it shows a modelled sea-level estimate from Open-Meteo. The result names the source each time.'),
    ('What does MLLW mean on a tide table?', 'MLLW is Mean Lower Low Water. NOAA defines it as the average of the lower low water height of each tidal day over the National Tidal Datum Epoch. Tide heights on the station table are measured from this level, so a negative height is water below that average.'),
    ('Why are some tides bigger than others?', 'NOAA explains that average tidal ranges are slightly larger at new moon and full moon. These are spring tides. Seven days later the sun and moon are at right angles and the range is moderate. These are neap tides.'),
    ('Is high tide when the moon is overhead?', 'No. NOAA states that high tides do not coincide with the location of the moon. Each coast has its own tide times. Use the nearest station.'),
    ('Can I use these tide times for navigation?', 'No. The times are predictions for trip planning. Wind and pressure change the real water level. Check the official marine forecast and local notices before you go on the water.'),
]
EXTRA = {
    'weather': '<section class="tool-guide"><h2>How to read the forecast for a fishing day</h2><p>The forecast shows seven days for the place you choose. Each day gives the wind, gusts, rain and pressure by the hour, with sunrise and sunset. Compare the days, then open one day for its hours. On the coast, check the <a href="/tools/tides/">tide times for the same place</a>. For the moon phase on your dates, open the <a href="/tools/fishing-calendar/">fishing calendar</a>.</p></section>',
    'tides': '<link rel="stylesheet" href="/assets/field-reference.css"><section class="tool-guide"><h2>How to read the tide table for fishing</h2>'
        '<p>Search for a coastal town. The tool finds the nearest tide station and shows each high and low water for the next three days, with the height and the local time. The chart shows the rise and fall between them.</p>'
        '<div class="field-table-scroll"><table><thead><tr><th>On the table</th><th>What it means</th><th>Why it matters on a trip</th></tr></thead><tbody>'
        '<tr><th scope="row">High and low times</th><td>The predicted turn of the tide at the station</td><td>The water moves most in the hours between them. Plan the launch and the return around low water.</td></tr>'
        '<tr><th scope="row">Height</th><td>Water level above the station datum. NOAA tables use <a href="' + _DATUM + '">MLLW, the average of the lower low water of each tidal day</a>.</td><td>A low or negative height uncovers flats, bars and ramps. Check it before you wade or launch.</td></tr>'
        '<tr><th scope="row">Range</th><td>The difference between a high and the next low</td><td>NOAA: <a href="' + _SPRING + '">ranges are slightly larger at new and full moon</a> (spring tides) and moderate seven days later (neap tides).</td></tr>'
        '<tr><th scope="row">Station or estimate</th><td>A NOAA station prediction, or a modelled sea-level estimate where no station is near</td><td>An estimate is less exact near inlets, rivers and bays. Use a local table when you have one.</td></tr>'
        '</tbody></table></div>'
        '<h2>Tide charts for fishing places</h2><p>Castward has a 45-day tide chart for NOAA stations next to its fishing trips, from Homer and Yakutat to Key West and Galveston. Open <a href="/tides/">all tide charts by state</a>.</p>'
        '<h2>Plan further ahead with the moon</h2><p>The tool shows three days. For a trip weeks or months away, use the <a href="/tools/fishing-calendar/">fishing calendar for 2026 and 2027</a>. It gives each new moon and full moon date, when the spring tides come. <a href="' + _MOON + '">The moon overhead does not give the time of high tide</a>, so read the table for your place when the dates are close. Add the <a href="/tools/weather/">fishing weather forecast</a>, the <a href="/fishing-licenses/">fishing licence for your destination</a> and the <a href="/guides/first-offshore-fishing-charter-checklist/">first offshore charter checklist</a> to complete the plan.</p>'
        '<h2>Tide questions</h2>' + ''.join('<details><summary>' + E(q) + '</summary><p>' + E(a) + '</p></details>' for q, a in _TIDE_FAQ)
        + '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in _TIDE_FAQ]}).replace('</', '<\\/') + '</script></section>',
}


def asset(root, name):
    digest = hashlib.sha256((root/'public/assets'/name).read_bytes()).hexdigest()[:12]
    return '/assets/' + name + '?v=' + digest


def install(pages, root, add, trips, data):
    for tool in ('weather', 'tides'):
        title = tool.title()
        geo_answer = (
            '<aside class="geo-answer-box" style="background:#eef3e7;border-left:4px solid #173a2f;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem" aria-label="Quick answer"><p style="margin:0;color:#1b2a1f;line-height:1.55"><strong>Quick answer:</strong> Check 7-day hourly wind speed, wind gusts, precipitation, barometric pressure, and sunrise or sunset times before launching on any lake, river, or coast. Forecasts come from <a href="https://open-meteo.com/">Open-Meteo</a> (CC BY 4.0) and <a href="https://www.geonames.org/">GeoNames</a>; always verify official NWS marine forecasts and local advisories before heading out.</p></aside>'
            if tool == 'weather' else
            f'<aside class="geo-answer-box" style="background:#eef3e7;border-left:4px solid #173a2f;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem" aria-label="Quick answer"><p style="margin:0;color:#1b2a1f;line-height:1.55"><strong>Quick answer:</strong> Check predicted high and low tide times and <a href="{_DATUM}">Mean Lower Low Water (MLLW)</a> heights from the nearest <a href="https://tidesandcurrents.noaa.gov/">NOAA CO-OPS</a> station before wading flats or launching boats. Water flows fastest between tides, with larger <a href="{_SPRING}">spring-tide ranges</a> at new and full moons and moderate neap tides seven days later.</p></aside>'
        )
        body = f'''<section class="wrap conditions-tool" data-conditions-tool="{tool}">
<span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>{"Fishing weather forecast" if tool == "weather" else "Tide times for fishing"}</h1>
<p>{'Seven days of weather. Check the wind, rain and pressure before you choose your day.' if tool == 'weather' else 'Three days of tides. Find a nearby NOAA station or view a modelled sea-level estimate.'}</p>
{geo_answer}
<form class="conditions-search" novalidate><label for="place-search">Find by ZIP code, town, or coast</label><div class="conditions-controls"><input id="place-search" name="place" type="search" minlength="2" maxlength="100" placeholder="90210, Key West, Seattle, Homer…" autocomplete="postal-code"><button class="btn" type="submit">Search</button><button class="btn outline" type="button" data-locate>Use my location</button></div></form>
<div data-place-results aria-label="Place results"></div><div class="conditions-places" data-places></div>
<div class="conditions-controls"><label for="conditions-units">Units</label><select id="conditions-units"><option value="us">°F / mph / ft</option><option value="metric">°C / km/h / m</option></select><a data-other-tool href="/tools/{'tides' if tool == 'weather' else 'weather'}/">{'Tides' if tool == 'weather' else 'Weather'} ↗</a></div>
<p data-conditions-status role="status">Enter your destination to see its forecast.</p><div data-conditions-output><div class="forecast-welcome"><span class="eyebrow">CHECK BEFORE YOU GO</span><h2>Check the forecast<br>for your water.</h2><p>Search for your destination, or try one of the places below.</p><div class="conditions-controls"><button type="button" data-example="keys">Key West ↗</button><button type="button" data-example="bozeman">Bozeman ↗</button></div></div></div>
<p class="conditions-safety">{SAFETY}</p><p class="conditions-source">Data: <a href="https://open-meteo.com/">Open-Meteo</a> (CC BY 4.0), <a href="https://www.geonames.org/">GeoNames</a> and <a href="https://tidesandcurrents.noaa.gov/">NOAA CO-OPS</a>.</p>
<noscript><p>These tools need JavaScript to fetch current forecasts.</p></noscript><style>{TOOL_HERO_CSS}</style>{tool_hero_figure(tool)}{EXTRA[tool]}</section>'''
        webapp_ld = {
            '@context': 'https://schema.org',
            '@type': 'WebApplication',
            'name': 'Castward Fishing Weather Forecast' if tool == 'weather' else 'Castward Tide Chart for Fishing',
            'url': 'https://castward.app/tools/' + tool + '/',
            'applicationCategory': 'UtilitiesApplication',
            'operatingSystem': 'Any',
            'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
            'description': META[tool][1],
        }
        body += '<script type="application/ld+json">' + json.dumps(webapp_ld).replace('</', '<\\/') + '</script>'
        add('/tools/'+tool+'/', *META[tool], body, 'tool')
        pages['/tools/'+tool+'/']['atlasAssets'] = '<script src="'+asset(root, 'conditions.js')+'" defer></script>'
        if tool == 'tides':
            from tide_stations import STATES, slug, tidy
            st = [[tidy(s['name']) + ', ' + s['state'], '/tides/' + slug(STATES[s['state']]) + '/' + slug(tidy(s['name'])) + '/', s['lat'], s['lon']] for s in json.loads((root/'src/tide-stations.json').read_text())['stations']]
            pages['/tools/tides/']['body'] += '<script type="application/json" data-tool-stations>' + json.dumps(st, separators=(',', ':')).replace('</', '<\\/') + '</script>'
            pages['/tools/tides/']['atlasAssets'] += '<script src="'+asset(root, 'tide-tool-link.js')+'" defer></script>'
        pages['/tools/'+tool+'/']['modified'] = '2026-12-16'

    from tide_stations import STATES, slug, tidy
    TIDE_ST = [[tidy(s['name']) + ', ' + s['state'], '/tides/' + slug(STATES[s['state']]) + '/' + slug(tidy(s['name'])) + '/', s['lat'], s['lon']] for s in json.loads((root/'src/tide-stations.json').read_text())['stations']]
    locations = json.loads((root/'src/atlas-locations.json').read_text())['locations']
    profiles = [(t['id'], t.get('canonicalPath', '/trips/'+t['id']+'/'), t.get('water') in ('Saltwater', 'Brackish')) for t in trips]
    profiles += [(d['id'], '/destinations/'+d['id']+'/', d['id'] in ('yakutat', 'florida-keys')) for d in data['destinations'] if not d.get('tripProfile')]
    for key, path, salt in profiles:
        loc = locations.get(key)
        if not loc or path not in pages or pages[path].get('redirectTo'):
            continue
        lat, lon = loc.get('lat'), loc.get('lon')
        if not isinstance(lat, (float, int)) or not isinstance(lon, (float, int)) or not -90 <= lat <= 90 or not -180 <= lon <= 180:
            continue
        name = loc.get('label', key)
        query = E(urlencode({'lat': lat, 'lon': lon, 'name': name}), quote=True)
        near = min(TIDE_ST, key=lambda s: (s[2] - lat) ** 2 + ((s[3] - lon) * math.cos(math.radians(lat))) ** 2) if salt and TIDE_ST else None
        close = near and math.hypot(near[2] - lat, (near[3] - lon) * math.cos(math.radians(lat))) * 111 <= 40
        tide_href = near[1] if close else '/tools/tides/?' + query
        tide_label = E(near[0]) + ' tide chart' if close else 'Tides'
        card = f'''<section class="wrap conditions-card" data-conditions-card data-lat="{lat}" data-lon="{lon}" data-salt="{str(salt).lower()}" data-name="{E(name, quote=True)}"><span class="eyebrow">BEFORE YOU GO</span><h2>Conditions</h2><p>{E(name)} · Forecast location near this trip</p><div data-card-weather><p>Scroll to this card to load today’s forecast.</p></div>{'<div data-card-tides></div>' if salt else ''}<div class="conditions-controls"><a href="/tools/weather/?{query}">Full weather forecast ↗</a><a href="{tide_href}">{tide_label} ↗</a></div><p class="conditions-safety">{SAFETY}</p></section>'''
        # Place the small card after the page introduction, before the long guide.
        marker = '<div class="guide-layout'
        offset = pages[path]['body'].find(marker)
        if offset < 0:
            marker = '<section class="section'
            offset = pages[path]['body'].find(marker)
        body = pages[path]['body']
        pages[path]['body'] = body[:offset] + card + body[offset:] if offset >= 0 else body + card
        pages[path]['modified'] = max(pages[path].get('modified', ''), '2026-11-14')
