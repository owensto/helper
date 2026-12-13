"""Home page location card: weather now and the next tides for a chosen place."""
import hashlib
import json
from html import escape as E


def install(pages, root):
    from tide_stations import STATES, slug, tidy
    stations = [[tidy(s['name']) + ', ' + s['state'], '/tides/' + slug(STATES[s['state']]) + '/' + slug(tidy(s['name'])) + '/', s['lat'], s['lon']] for s in json.loads((root/'src/tide-stations.json').read_text())['stations']]
    stations = [s for s in stations if s[1] in pages]
    v = lambda name: '/assets/' + name + '?v=' + hashlib.sha256((root/'public/assets'/name).read_bytes()).hexdigest()[:12]
    card = ('<section class="wrap home-conditions" data-home-conditions aria-label="Weather and tides for your place"><div class="home-conditions-head"><div><span class="eyebrow">YOUR WATER TODAY</span><h2>Live weather &amp; tides by ZIP or location</h2>'
            '<p>Enter any U.S. ZIP code, town, or coast—or tap Use my location—for live marine weather and your nearest tide curve.</p></div>'
            '<form class="home-conditions-form" data-home-form novalidate><label for="home-place">ZIP code, town, or coast</label><div class="hc-input-row"><input id="home-place" type="search" minlength="2" maxlength="100" placeholder="90210, Key West, Seattle, Homer…" autocomplete="postal-code"><button class="btn" type="submit">Show conditions</button><button class="btn btn-ghost" type="button" data-home-locate>Use my location</button></div>'
            '<div class="home-conditions-chips" data-home-chips><button type="button" data-lat="24.5557" data-lon="-81.8079" data-name="Key West, Florida">Key West</button><button type="button" data-lat="59.6014" data-lon="-151.4106" data-name="Homer, Alaska">Homer</button><button type="button" data-lat="29.31" data-lon="-94.7933" data-name="Galveston, Texas">Galveston</button><button type="button" data-lat="32.7157" data-lon="-117.1611" data-name="San Diego, California">San Diego</button><button type="button" data-lat="45.68" data-lon="-111.04" data-name="Bozeman, Montana">Bozeman</button></div>'
            '<div class="home-conditions-results" data-home-results></div><p class="home-conditions-status" data-home-status role="status"></p></form></div>'
            '<div class="conditions-card home-conditions-card" data-home-card hidden><div class="hc-card-top"><h3 data-home-name></h3><div class="hc-badges"><span class="hc-bite-pill" data-home-bite hidden></span><span class="hc-live-badge">Live Forecast</span></div></div><div class="home-conditions-grid"><div class="hc-col"><span class="eyebrow">WEATHER NOW</span><div data-card-weather></div></div><div class="hc-col"><span class="eyebrow">NEXT TIDES &amp; 24-HOUR CURVE</span><div data-card-tides></div><div class="hc-mini-curve" data-card-curve hidden></div><div class="home-conditions-chart" data-home-chart hidden></div></div></div>'
            '<div class="conditions-controls hc-footer-links"><a data-home-weather href="/tools/weather/">7-day weather forecast ↗</a><a data-home-tides href="/tools/tides/">Full 3-day &amp; 30-day tides ↗</a><a href="/tools/fishing-calendar/">Fishing calendar ↗</a><a href="/near-me/">Fish near me ↗</a></div>'
            '<p class="conditions-safety">Tide and weather data are forecasts. Check official NOAA marine forecasts before you go.</p></div>'
            '<script type="application/json" data-home-stations>' + json.dumps(stations, separators=(',', ':')).replace('</', '<\\/') + '</script></section>')
    body = pages['/']['body']
    for marker in ('<section class="section home-tools"', '<section class="wrap section shorts-strip"', '<section class="outdoor-intro'):
        at = body.find(marker)
        if at >= 0:
            pages['/']['body'] = body[:at] + card + body[at:]
            break
    else:
        raise AssertionError('home page: no place for the conditions card')
    pages['/']['atlasAssets'] = pages['/'].get('atlasAssets', '') + '<link rel="stylesheet" href="' + v('conditions.css') + '"><link rel="stylesheet" href="' + v('home-conditions.css') + '"><script src="' + v('home-conditions.js') + '" defer></script>'
