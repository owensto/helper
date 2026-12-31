"""Fishing calendar: dated moon phases (NASA) and the tide strength that follows from them (NOAA)."""
import hashlib
import json
from datetime import datetime
from html import escape as E

PATH = '/tools/fishing-calendar/'
REVIEWED = '2026-12-30'
NOAA_SPRING = 'https://oceanservice.noaa.gov/facts/springtide.html'
NOAA_MOON = 'https://oceanservice.noaa.gov/facts/moon-tide.html'
NOAA_LAKES = 'https://oceanservice.noaa.gov/facts/gltides.html'
LABEL = {'new': 'New moon', 'first-quarter': 'First quarter', 'full': 'Full moon', 'last-quarter': 'Last quarter'}
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
CC_BY = 'https://creativecommons.org/licenses/by/4.0/'
CALENDAR_VIDEO = {
    'id': 'NpmaoGQxxlQ',
    'title': 'Fishing Lures Explained: Every Lure Type (All 20), When, Where and How',
    'description': 'Match your 2026–2027 moon-phase and spring or neap tide trip dates to the right lure style. This Castward video walks through all 20 fishing lure types, covering depth, water clarity, current strength, and how each bait runs.',
    'upload_date': '2026-11-28T10:31:07-08:00',
    'duration': 'PT10M11S',
}


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root/'public/assets'/name).read_bytes()).hexdigest()[:12]


def stamp(utc):
    d = datetime.strptime(utc, '%Y-%m-%dT%H:%MZ')
    return '<time datetime="' + utc + '" data-utc>' + str(d.day) + ' ' + MONTHS[d.month - 1][:3] + ', ' + d.strftime('%H:%M') + '</time>'


def day_list(rows):
    return ', '.join(str(datetime.strptime(r['utc'], '%Y-%m-%dT%H:%MZ').day) + ' ' + MONTHS[int(r['utc'][5:7]) - 1] for r in rows)


def clock(r):
    d = datetime.strptime(r['utc'], '%Y-%m-%dT%H:%MZ')
    return str(d.day) + ' ' + MONTHS[d.month - 1] + ' at ' + d.strftime('%H:%M') + ' UT'


def month_sections(phases):
    """One short dated section per month from the current month to December 2027."""
    keys = ['2026-12'] + ['2027-' + str(m).zfill(2) for m in range(1, 13)]
    out = ''
    for key in keys:
        rows = [r for r in phases if r['utc'].startswith(key)]
        name = MONTHS[int(key[5:]) - 1] + ' ' + key[:4]
        spring = [r for r in rows if r['phase'] in ('new', 'full')]
        neap = [r for r in rows if r['phase'] in ('first-quarter', 'last-quarter')]
        items = ''.join('<li><strong>' + LABEL[r['phase']] + ':</strong> ' + clock(r) + '</li>' for r in rows)
        days = lambda rs: ' and '.join(str(int(r['utc'][8:10])) for r in rs)
        out += ('<h3 id="cal-' + key + '">' + name + ' fishing calendar</h3><ul class="cal-month-list">' + items + '</ul>'
                '<p>Spring tides start near ' + days(spring) + ' ' + name.split()[0] + '. Neap tides come near ' + days(neap) + ' ' + name.split()[0] + '.</p>')
    return out


def install(pages, root, add):
    data = json.loads((root/'src/moon-phases.json').read_text())
    phases = data['phases']
    src = '<a href="' + data['source'] + '">NASA Goddard Space Flight Center</a>'
    tables = ''
    for year in ('2026', '2027'):
        tables += '<h3 id="moon-' + year + '">Moon phases in ' + year + '</h3><div class="field-table-scroll"><table class="cal-table"><caption>Dates and times are in Universal Time (UT). Source: NASA, checked ' + REVIEWED + '.</caption><thead><tr><th>Month</th>' + ''.join('<th>' + LABEL[k] + '</th>' for k in LABEL) + '</tr></thead><tbody>'
        for m in range(1, 13):
            key = year + '-' + str(m).zfill(2)
            cells = ''.join('<td>' + ('<br>'.join(stamp(r['utc']) for r in phases if r['utc'].startswith(key) and r['phase'] == k) or '—') + '</td>' for k in LABEL)
            tables += '<tr><th scope="row">' + MONTHS[m - 1] + '</th>' + cells + '</tr>'
        tables += '</tbody></table></div>'
    full_27 = day_list([r for r in phases if r['utc'].startswith('2027') and r['phase'] == 'full'])
    new_27 = day_list([r for r in phases if r['utc'].startswith('2027') and r['phase'] == 'new'])
    faq = [
        ('How do you read a lunar fishing calendar for 2026?', 'Match your trip dates to the NASA moon phase table to find new and full moons (spring tides with slightly larger coastal tide ranges) versus first and last quarter moons (neap tides with moderate ranges). Then check your local tide station, legal fishing season, and weather forecast.'),
        ('When are the full moons in 2027?', 'The 2027 full moons are on ' + full_27 + '. These dates are in Universal Time from the NASA table. Your local date can be one day earlier or later.'),
        ('When is the first full moon of 2027?', 'The first full moon of 2027 is on ' + clock(next(r for r in phases if r['utc'].startswith('2027') and r['phase'] == 'full')) + '. The first new moon of 2027 is on ' + clock(next(r for r in phases if r['utc'].startswith('2027') and r['phase'] == 'new')) + '. Both times are in Universal Time from the NASA table.'),
        ('When are the new moons in 2027?', 'The 2027 new moons are on ' + new_27 + '. These dates are in Universal Time from the NASA table.'),
        ('How do moon phases affect spring and neap tides?', 'NOAA explains that at a new moon or full moon the pull of the sun adds to the pull of the moon. High tides are then a little higher and low tides a little lower than average: a spring tide. Seven days later the sun and moon are at right angles, and the tides are moderate: a neap tide. Each occurs twice in a lunar month. Use the moon dates here with the tide table for your nearest station.'),
        ('Is fishing better at a full moon or a new moon?', 'The sources for this page do not rate one moon phase above another for catching fish. They do show that the tide changes. NOAA states that average tidal ranges are slightly larger during full and new moons. On tidal water, those days move more water. Check the tide table for your place before you choose a day.'),
        ('What is a spring tide?', 'A spring tide is the larger tide at new moon and full moon. NOAA explains that high tides are a little higher and low tides are a little lower than average. It occurs twice each lunar month all year. The name has no connection to the season.'),
        ('What is a neap tide?', 'A neap tide is a period of moderate tides. NOAA places it seven days after a spring tide, when the sun and moon are at right angles to each other. The first quarter and last quarter dates in the calendar mark these periods.'),
        ('Do lakes have tides?', 'Large lakes have very small tides. NOAA reports that the Great Lakes spring tide is less than five centimeters and that the lakes are considered non-tidal. Water levels there change primarily because of meteorological effects. Use the weather forecast for a lake trip.'),
        ('Is high tide when the moon is overhead?', 'No. NOAA states that high tides do not coincide with the location of the moon. The shape of the coast and the sea floor changes the time of the tide at each place. Use a tide table for the nearest station.'),
        ('Does the calendar show sunrise and sunset?', 'Yes. Add your town in the month view. The day panel then shows sunrise, sunset and the day length for that place. The page calculates these times from the date and the position with a standard solar formula. They are correct to a few minutes and do not include hills or buildings on the horizon.'),
        ('What time zone does the calendar use?', 'The tables use Universal Time, as the NASA source does. The month view converts each moon phase to the time zone of your device. A phase close to midnight can fall on a different local date.'),
    ]
    vid = CALENDAR_VIDEO['id']
    video_section = (
        '<section class="section page-shorts" id="calendar-video" data-seo-skip aria-label="Watch">'
        '<div class="section-head"><div><span class="eyebrow">CASTWARD VIDEO · @CASTWARDAPP</span>'
        '<h2>' + E(CALENDAR_VIDEO['title']) + '</h2></div>'
        '<a class="link" href="/videos/">All videos ↗</a></div>'
        '<p class="small">Once you pick a spring-tide or neap-tide date on the calendar, match your tackle to water depth and current with Castward’s 10-minute guide to all 20 lure types.</p>'
        '<details class="page-short-item"><summary>Watch Castward video (10:11) — Fishing Lures Explained</summary>'
        '<div class="page-short-body">'
        '<div style="position:relative;width:100%;max-width:640px;aspect-ratio:16/9;overflow:hidden;border-radius:12px;background:#0b253a;">'
        '<iframe width="640" height="360" style="width:100%;height:100%;border:0;display:block;" loading="lazy" '
        'src="https://www.youtube-nocookie.com/embed/' + E(vid, quote=True) + '" '
        'title="' + E(CALENDAR_VIDEO['title'], quote=True) + '" '
        'allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div>'
        '<p><a class="link" href="https://www.youtube.com/watch?v=' + E(vid, quote=True) + '" target="_blank" rel="noopener noreferrer">Watch on YouTube (@castwardapp) ↗</a></p>'
        '</div></details></section>'
    )
    dataset_schema = {
        '@context': 'https://schema.org',
        '@type': 'Dataset',
        '@id': 'https://castward.app' + PATH + '#dataset',
        'name': 'Castward 2026–2027 NASA Moon Phases and NOAA Spring/Neap Tide Schedule',
        'description': 'Primary-sourced 2026 and 2027 new moon, first quarter, full moon, and last quarter dates and Universal Times from NASA Goddard Space Flight Center, paired with NOAA National Ocean Service spring-tide and neap-tide cycle definitions.',
        'url': 'https://castward.app' + PATH,
        'temporalCoverage': '2026-01-01/2027-12-31',
        'spatialCoverage': 'Worldwide',
        'variableMeasured': [
            'New moon date and time (UT)',
            'First quarter moon date and time (UT)',
            'Full moon date and time (UT)',
            'Last quarter moon date and time (UT)',
            'NOAA spring and neap tide period timing',
        ],
        'isAccessibleForFree': True,
        'license': CC_BY,
        'dateModified': REVIEWED,
        'creator': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
        'isBasedOn': [data['source'], NOAA_SPRING, NOAA_MOON, NOAA_LAKES],
    }
    video_schema = {
        '@context': 'https://schema.org',
        '@type': 'VideoObject',
        'name': CALENDAR_VIDEO['title'],
        'description': CALENDAR_VIDEO['description'],
        'thumbnailUrl': 'https://i.ytimg.com/vi/' + vid + '/hqdefault.jpg',
        'contentUrl': 'https://www.youtube.com/watch?v=' + vid,
        'embedUrl': 'https://www.youtube-nocookie.com/embed/' + vid,
        'uploadDate': CALENDAR_VIDEO['upload_date'],
        'duration': CALENDAR_VIDEO['duration'],
        'inLanguage': 'en',
        'isFamilyFriendly': True,
        'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
    }
    body = '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Fishing calendar 2026 and 2027</h1>
<p class="tide-lead">This fishing calendar gives the date and time of each new moon, first quarter, full moon and last quarter in 2026 and 2027, from the ''' + src + ''' table. It marks the spring tides that come with new and full moons and the neap tides that come with quarter moons. It does not rate days as good or bad. Your season, your licence, the tide table and the weather decide the day.</p>
<p class="tide-next" data-cal-next role="status">Next moon phase loads in your local time zone below.</p></div></section><section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Calendar sections"><a href="#month-view">Month view</a> · <a href="#moon-2026">2026 dates</a> · <a href="#moon-2027">2027 dates</a> · <a href="#by-month">By month</a> · <a href="#tide-strength">Moon and tide</a> · <a href="#trip-plan">Plan a trip</a> · <a href="#calendar-video">Video guide</a> · <a href="#calendar-questions">Questions</a></nav>
<section id="month-view" class="cal-tool" data-fishing-calendar><h2>Month view in your time zone</h2>
<p class="small">Select a day for its moon phase and trip tools. Moon times use your device’s time zone.</p>
<button type="button" class="btn btn-ghost" data-cal-print>Print this month</button>
<p class="cal-print-note">Castward · NASA moon phase dates · <span data-cal-print-zone></span> · Moon phases do not predict catches.</p>
<form class="cal-place" data-cal-place><label for="cal-place-input">Add your place for sunrise and sunset</label><div><input id="cal-place-input" type="search" minlength="2" maxlength="100" placeholder="Town or coast" autocomplete="off"><button class="btn" type="submit">Set place</button></div><div class="cal-place-results" data-cal-results></div><p class="small" data-cal-place-status role="status"></p></form>
<div class="cal-controls"><button type="button" class="btn" data-cal-prev>← Previous</button><strong data-cal-title></strong><span><button type="button" class="btn btn-ghost" data-cal-today>Today</button> <button type="button" class="btn" data-cal-next-month>Next →</button></span></div>
<div class="cal-layout"><div class="cal-grid" data-cal-grid></div><aside class="cal-day" data-cal-day aria-live="polite"><div class="cal-pack-card"><h4>Plan &amp; Pack This Day</h4><p class="small">Pick any date on the calendar to sync moon phase, tide range, and water-matched gear.</p><div class="cal-pack-actions"><a class="btn" href="/tools/tide-moon-bite-predictor/">Score bite window</a><a class="btn btn-ghost" href="/tools/free-fishing-days-2027/">2027 Free Fishing Days</a><a class="btn btn-ghost" href="/play/">Practice this tide stage in Cast &amp; Catch</a></div><ul class="cal-pack-list"><li><label><input type="checkbox"> <span>Polarized Copper/Amber Sunglasses</span></label> <a href="https://www.amazon.com/s?k=polarized+copper+amber+fishing+sunglasses&amp;tag=mediaatlas08-20&amp;ascsubtag=castward_fishing-calendar_polarized-sunglasses" target="_blank" rel="sponsored nofollow noopener noreferrer" data-outbound="shopping" data-track-src="cal-selected-day">Gear ↗</a></li><li><label><input type="checkbox"> <span>15–20 lb Braid + Fluorocarbon Leader</span></label> <a href="https://www.amazon.com/s?k=PowerPro+braided+fishing+line+fluorocarbon+leader&amp;tag=mediaatlas08-20&amp;ascsubtag=castward_fishing-calendar_braid-fluoro-leader" target="_blank" rel="sponsored nofollow noopener noreferrer" data-outbound="shopping" data-track-src="cal-selected-day">Gear ↗</a></li><li><label><input type="checkbox"> <span>Waterproof Tackle Dry Bag (20L)</span></label> <a href="https://www.amazon.com/s?k=waterproof+roll+top+dry+bag+20l+fishing&amp;tag=mediaatlas08-20&amp;ascsubtag=castward_fishing-calendar_tackle-dry-bag" target="_blank" rel="sponsored nofollow noopener noreferrer" data-outbound="shopping" data-track-src="cal-selected-day">Gear ↗</a></li></ul></div></aside></div>
<p class="small"><span class="cal-key cal-spring"></span> Spring tide period starts (new or full moon) · <span class="cal-key cal-neap"></span> Neap tide period (quarter moon) · <span class="cal-key cal-today"></span> Today</p>
<noscript><p>The month view needs JavaScript. The tables below show every date.</p></noscript></section>
<h2>Moon phase dates for anglers</h2><p>Each table row is one month. A month can hold two of the same phase. <button type="button" class="cal-zone" data-cal-zone hidden>Show Universal Time</button></p>''' + tables + '''
<section id="by-month"><h2>Fishing calendar by month: December 2026 to December 2027</h2>
<p>Each month below lists its moon phases in Universal Time from the NASA table, with the dates near which the spring tides and the neap tides come. NOAA places a spring tide at each new moon and full moon and a neap tide seven days later. Your local date can be one day earlier or later.</p>''' + month_sections(phases) + '''</section>
<section id="tide-strength"><h2>What does the moon change for fishing?</h2>
<p>The moon changes the tide, and the tide moves the water that fish feed in. NOAA explains that the earth, sun and moon are nearly in line at new moon and full moon. The pull of the sun adds to the pull of the moon, and <a href="''' + NOAA_SPRING + '''">average tidal ranges are slightly larger</a>. High tides are a little higher. Low tides are a little lower.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Moon phase</th><th>Tide</th><th>What it means for a coast trip</th><th>Source</th></tr></thead><tbody>
<tr><th scope="row">New moon and full moon</th><td>Spring tide: larger range</td><td>More water moves between high and low. Flats and bars uncover further at low tide. Check the tide height before you wade or launch.</td><td><a href="''' + NOAA_SPRING + '''">NOAA</a></td></tr>
<tr><th scope="row">First quarter and last quarter</th><td>Neap tide: moderate range</td><td>Less water moves between high and low. NOAA places the neap tide seven days after a spring tide.</td><td><a href="''' + NOAA_SPRING + '''">NOAA</a></td></tr>
<tr><th scope="row">Moon overhead</th><td>Not the time of high tide</td><td>The coast and the sea floor set the tide time at each place. Use the table for your nearest station.</td><td><a href="''' + NOAA_MOON + '''">NOAA</a></td></tr>
<tr><th scope="row">Any phase on a lake</th><td>Almost no tide</td><td>The Great Lakes spring tide is less than five centimeters. Wind and weather change the water level more.</td><td><a href="''' + NOAA_LAKES + '''">NOAA</a></td></tr>
</tbody></table></div>
<p>The calendar gives the date. The size and the time of the tide are different at each place. Open the <a href="/tools/tides/">tide times for your place</a> to see the high and low water for the next three days. To score how spring or neap range pairs with barometric trend and water temperature on your water, run the <a href="/tools/tide-moon-bite-predictor/">Tide, Moon &amp; Current Bite Predictor</a>, or track warming-water range shifts and 2026–2030 telemetry milestones in the <a href="/data/2026-2030-fishing-and-marine-timeline/">2026–2030 Fishing &amp; Marine Timeline</a>.</p></section>
<section id="trip-plan"><h2>How to use the calendar in a trip plan</h2>
<ol class="cal-steps"><li><strong>Check the legal season first.</strong> A season date or a closure overrides every calendar. See <a href="/seasons/">fishing seasons and their limits</a> and the <a href="/fishing-licenses/">fishing licence for your destination</a>.</li>
<li><strong>Find the moon phase for your dates.</strong> Use the month view. Note the new moon and full moon dates inside your trip.</li>
<li><strong>Coast trip: read the tide table.</strong> Use <a href="/tools/tides/">Castward tide times</a> for the nearest station. Plan the launch, the wade and the return around low water.</li>
<li><strong>Lake or river trip: read the weather.</strong> Use the <a href="/tools/weather/">seven-day fishing weather forecast</a> for wind, rain and pressure.</li>
<li><strong>Pack for the day you chose.</strong> Use the <a href="/guides/one-week-fishing-trip-checklist/">one-week fishing trip checklist</a>, match tackle with the <a href="/tools/fishing-hook-size-chart/">hook size chart</a> and <a href="/tools/fishing-line-spool-calculator/">line spool calculator</a>, or find water close to you with <a href="/near-me/">Fish near me</a>.</li></ol>
<p>Dated season pages on Castward include the <a href="/trip-types/gulf-red-snapper-season/">Gulf red snapper season</a> and the <a href="/guides/best-time-to-fish-florida-keys/">best time to fish the Florida Keys</a>. Before launch, sharpen your drag, knot, and lure-depth calls with the 60-second <a href="/tools/angler-iq-quiz/">Angler IQ Fishing Physics Quiz</a>.</p></section>''' + video_section + '''
<section id="calendar-questions"><h2>Fishing calendar questions</h2>''' + ''.join('<details><summary>' + E(q) + '</summary><p>' + E(a) + '</p></details>' for q, a in faq) + '''</section>
<details class="cal-sources"><summary>Sources (4)</summary><ul class="field-sources"><li><a href="''' + data['source'] + '''">''' + E(data['sourceName']) + '''</a></li><li><a href="''' + NOAA_SPRING + '''">NOAA National Ocean Service: What are spring and neap tides?</a></li><li><a href="''' + NOAA_MOON + '''">NOAA National Ocean Service: Are tides higher when the moon is directly overhead?</a></li><li><a href="''' + NOAA_LAKES + '''">NOAA National Ocean Service: Do the Great Lakes have tides?</a></li></ul><p class="small">Sources checked ''' + REVIEWED + '''. Moon phase times are astronomical data, not a fishing forecast.</p></details>
<script type="application/json" data-cal-data>''' + json.dumps([[r['phase'], r['utc']] for r in phases], separators=(',', ':')) + '''</script>
<script type="application/ld+json">''' + json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebApplication', 'name': 'Castward Fishing Calendar 2026–2027', 'url': 'https://castward.app' + PATH, 'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Any', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'description': 'Interactive 2026–2027 lunar fishing calendar with NASA moon phase dates, NOAA spring and neap tide periods, and local sunrise and sunset times.'},
        {'@type': 'Article', 'headline': 'Fishing calendar 2026 and 2027: moon phases and tide strength', 'mainEntityOfPage': 'https://castward.app' + PATH, 'dateModified': REVIEWED, 'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'}, 'citation': [data['source'], NOAA_SPRING, NOAA_MOON, NOAA_LAKES]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]}).replace('</', '<\\/') + '''</script>
<script type="application/ld+json">''' + json.dumps(dataset_schema).replace('</', '<\\/') + '''</script>
<script type="application/ld+json">''' + json.dumps(video_schema).replace('</', '<\\/') + '''</script></section></div>'''
    add(PATH, 'Fishing Calendar 2026–2027: Lunar Moon Phases & Tides', '2026–2027 lunar fishing calendar with NASA new and full moon dates, NOAA spring and neap tide cycles, and sunrise and sunset times for a place you add.', body, 'tool')
    pages[PATH]['atlasAssets'] = '<link rel="stylesheet" href="/assets/field-reference.css"><link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '"><link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '"><script src="' + asset(root, 'fishing-calendar.js') + '" defer></script>'
    pages[PATH]['modified'] = REVIEWED
