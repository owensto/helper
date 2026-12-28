"""Safe ice thickness chart & readiness checker backed by MN DNR, MI DNR, and WI DNR guidelines."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/ice-thickness-safety-chart/'
REVIEWED = '2026-12-16'

MN_URL = 'https://www.dnr.state.mn.us/safety/ice/thickness.html'
MI_URL = 'https://www.michigan.gov/dnr/education/safety-info/ice-safety'
WI_URL = 'https://dnr.wisconsin.gov/Education/OutdoorSkills/IceSafety'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:.85rem;margin-bottom:1rem}
.fw-field label{display:block;font-weight:600;font-size:.92rem;margin-bottom:.3rem;color:#1b2a1f}
.fw-field select,.fw-field input{width:100%;padding:.6rem .7rem;border:1px solid #b8c2a8;border-radius:8px;font-size:1rem;background:#fff;color:#1b2a1f;box-sizing:border-box}
.fw-out{background:#fff;border:1px solid #cad3bc;border-radius:10px;padding:1rem;margin-top:.75rem}
.fw-res-main{font-size:1.12rem;color:#163020;margin-bottom:.35rem}
.fw-actions{display:flex;flex-wrap:wrap;gap:.65rem;margin-top:.85rem}
.fw-svg-wrap{background:#fff;border:1px solid #d7dccb;border-radius:12px;padding:1rem;margin:1rem 0;overflow-x:auto}
.fw-svg-wrap svg{max-width:100%;height:auto;display:block;margin:0 auto}
.geo-answer-box{background:#eef3e7;border-left:4px solid #173a2f;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#1b2a1f;line-height:1.55}
@media print{.site-header,.site-footer,.field-local-nav,.fw-actions{display:none!important}}
''' + TOOL_HERO_CSS + '''
</style>'''


ICE_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 255" role="img" aria-label="Minnesota DNR clear-ice thickness thresholds from under 4 inches stay off to 20 inches plus heavy-duty truck with wheelhouse">
<rect width="680" height="255" rx="10" fill="#fbfcf8"/>
<text x="20" y="26" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">New, clear ice thickness thresholds (Minnesota DNR — double for white snow-ice)</text>
<!-- Gauge bar -->
<rect x="24" y="48" width="106" height="34" rx="4" fill="#c94040"/>
<rect x="132" y="48" width="60" height="34" rx="4" fill="#6b8e3d"/>
<rect x="194" y="48" width="84" height="34" rx="4" fill="#4f7c42"/>
<rect x="280" y="48" width="66" height="34" rx="4" fill="#3a6b48"/>
<rect x="348" y="48" width="76" height="34" rx="4" fill="#295a50"/>
<rect x="426" y="48" width="76" height="34" rx="4" fill="#1f4d57"/>
<rect x="504" y="48" width="74" height="34" rx="4" fill="#193f56"/>
<rect x="580" y="48" width="76" height="34" rx="4" fill="#13314a"/>
<!-- Bar labels -->
<text x="77" y="70" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#fff">&lt; 4"</text>
<text x="162" y="70" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#fff">4"</text>
<text x="236" y="70" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#fff">5"–7"</text>
<text x="313" y="70" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#fff">7"–8"</text>
<text x="386" y="70" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#fff">9"–10"</text>
<text x="464" y="70" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#fff">11"–12"</text>
<text x="541" y="70" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#fff">13" / 16"–17"</text>
<text x="618" y="70" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#fff">20"+</text>
<!-- Sub labels -->
<text x="77" y="102" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#8b1e1e">Stay off</text>
<text x="162" y="102" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">On foot</text>
<text x="236" y="102" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">Snowmobile</text>
<text x="236" y="116" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">/ small ATV</text>
<text x="313" y="102" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">Side-by-side</text>
<text x="313" y="116" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">ATV</text>
<text x="386" y="102" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">Small car</text>
<text x="386" y="116" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">/ SUV</text>
<text x="464" y="102" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">Med. SUV</text>
<text x="464" y="116" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">/ sm. truck</text>
<text x="541" y="102" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">Med. / HD</text>
<text x="541" y="116" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">truck</text>
<text x="618" y="102" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">HD truck +</text>
<text x="618" y="116" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">wheelhouse</text>
<!-- White ice comparison box -->
<rect x="24" y="142" width="632" height="94" rx="8" fill="#eef4ee" stroke="#c3d1be"/>
<text x="40" y="166" font-family="system-ui,sans-serif" font-size="13" font-weight="700" fill="#1b2a1f">Why white (snow) ice requires double thickness</text>
<text x="40" y="186" font-family="system-ui,sans-serif" font-size="12" fill="#2c3e30">• Clear blue ice: densest, strongest lake ice — baseline for all Minnesota DNR inches above.</text>
<text x="40" y="205" font-family="system-ui,sans-serif" font-size="12" fill="#2c3e30">• White / milky snow ice: formed when snow melts and refreezes — only about half as strong (need 8"+ on foot).</text>
<text x="40" y="224" font-family="system-ui,sans-serif" font-size="12" fill="#8b1e1e">• Slush on top or moving water (rivers, inlets, springs): stay off — indicates ice is not freezing from below.</text>
</svg></div>'''


def install(pages, root, add):
    faq = [
        ('How thick does ice need to be to walk on for ice fishing?', 'Minnesota DNR sets 4 inches of new, clear ice as the minimum guideline for ice fishing or other activities on foot, and advises staying off anything under 4 inches. If the ice is white (snow) ice, double the guideline to at least 8 inches.'),
        ('How thick does ice need to be for a snowmobile or ATV?', 'Minnesota DNR guidelines list 5 to 7 inches of new, clear ice for a snowmobile or small ATV, and 7 to 8 inches of new, clear ice for a side-by-side ATV. Double those numbers for white or milky refrozen snow ice.'),
        ('How thick does ice need to be for a car, pickup truck, or wheelhouse?', 'For new, clear ice, Minnesota DNR lists 9 to 10 inches for a small car or SUV, 11 to 12 inches for a medium SUV or small truck, 13 inches for a medium truck, 16 to 17 inches for a heavy-duty truck, and 20 inches or more for a heavy-duty truck towing a wheelhouse shelter.'),
        ('Why is white ice or slush ice more dangerous than clear blue ice?', 'Minnesota DNR says white ice forms when a layer of snow melts and refreezes on top of lake ice and is only about half as strong as new, clear ice. Michigan DNR calls milky ice from melted and refrozen snow weak ice, says slush ice is only half as strong as clear ice, and advises staying off ice with slush on top because it indicates the ice is not freezing from the bottom.'),
        ('Does snow on top of lake ice make it thicker or weaker?', 'Michigan DNR explains that snow acts like an insulating blanket that slows the freezing process, so ice under snow is often thin and weak, and a recent snowfall can melt existing ice.'),
        ('What safety gear should every ice angler carry?', 'Michigan DNR and Wisconsin DNR list ice picks/claws worn within reach, a lifejacket or float coat, a spud bar or auger to test ice thickness, a length of rope, and a cell phone or two-way communication device in a waterproof bag.'),
    ]

    steps = [
        ('Check clear-ice thickness with a spud bar or auger', 'Drill or chisel test holes starting near shore and repeat every 150 feet—thickness can change drastically over just a few yards.'),
        ('Inspect ice colour and double the threshold for white ice', 'Verify whether the ice is solid clear blue ice or milky white refrozen snow ice; double all Minnesota DNR thickness guidelines on white ice and stay off slush.'),
        ('Stay clear of moving water, inlets, outlets, and snowdrifts', 'Wisconsin DNR says to avoid inlets, outlets and narrows, where current can thin the ice.'),
        ('Wear ice picks and a lifejacket, and tell someone your return time', 'Keep ice claws around your neck, carry rope and a waterproof phone, and check the ice before every trip—no ice is ever 100% safe.'),
    ]

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Safe ice thickness chart &amp; ice fishing safety checker</h1>
<p class="tide-lead">Check whether lake ice meets the <a href="''' + MN_URL + '''">Minnesota DNR</a> thickness guidelines, with ice-quality and safety-gear advice from <a href="''' + MI_URL + '''">Michigan DNR</a> and <a href="''' + WI_URL + '''">Wisconsin DNR</a>, before stepping or driving onto frozen water. All base numbers below apply to <strong>new, clear ice only</strong>; double every threshold for white (snow) ice, and remember that no ice is ever 100% safe.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Ice safety sections"><a href="#checker">Checker</a> · <a href="#chart">Thickness chart</a> · <a href="#safety-kit">Safety kit</a> · <a href="#how-to-check">How to test ice</a> · <a href="#ice-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> <a href="''' + MN_URL + '''">Minnesota DNR</a> new, clear-ice guidelines call for at least 4 inches to walk, 5–7 inches for a snowmobile or small ATV, 9–10 inches for a small car, and 13–17 inches for pickup trucks. Double every threshold on white snow ice, avoid slush and moving water, and wear ice picks.</p></aside>

<section id="checker" class="fw-box" data-ice-tool>
<h2>Interactive ice thickness &amp; white-ice checker</h2>
<p class="small">Enter the thickness you measured with a spud bar or auger and select the ice quality. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="ice-thick">Measured ice thickness (<span data-ice-unit-label>in</span>)</label><input id="ice-thick" data-ice-thick type="number" min="0" max="60" step="0.5" value="6"></div>
<div class="fw-field"><label for="ice-unit">Units</label><select id="ice-unit" data-ice-unit><option value="in">Inches (in)</option><option value="cm">Centimeters (cm)</option></select></div>
<div class="fw-field"><label for="ice-quality">Ice quality / conditions</label><select id="ice-quality" data-ice-quality>
<option value="clear">New, clear blue ice (full guideline strength)</option>
<option value="white">White / milky snow ice (half strength — double required)</option>
<option value="slush">Slush on top or moving water / river / inlet</option>
</select></div>
</div>
<div class="fw-out" data-ice-output aria-live="polite"><p class="small">Example loaded: 6 in of new, clear ice reaches the Minnesota DNR snowmobile / small ATV guideline (5"–7").</p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-ice-print>Print pocket ice safety chart</button></div>
<noscript><p class="small">Enable JavaScript for instant calculation, or read the complete Minnesota DNR table below.</p></noscript>
</section>
''' + tool_hero_figure('ice-thickness-safety-chart') + '''

<section id="chart"><h2>Official Minnesota DNR ice thickness guidelines</h2>
<p>Minnesota DNR states that ice is never 100% safe and thickness can vary widely a few yards apart. White ice (formed when snow melts and refreezes on top) is only about half as strong as new, clear ice, so double every figure in the right-hand column when traveling on white ice.</p>
''' + ICE_SVG + '''
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Load / activity</th><th>New, clear ice (in)</th><th>New, clear ice (cm)</th><th>White snow-ice min (2×)</th><th>Source</th></tr></thead><tbody>
<tr><th scope="row">Stay off</th><td>Under 4"</td><td>Under 10 cm</td><td>Under 8"</td><td><a href="''' + MN_URL + '''">Minnesota DNR</a></td></tr>
<tr><th scope="row">Ice fishing or other activities on foot</th><td>4"</td><td>10 cm</td><td>8"</td><td><a href="''' + MN_URL + '''">Minnesota DNR</a></td></tr>
<tr><th scope="row">Snowmobile or small ATV</th><td>5" – 7"</td><td>13 – 18 cm</td><td>10" – 14"</td><td><a href="''' + MN_URL + '''">Minnesota DNR</a></td></tr>
<tr><th scope="row">Side-by-side ATV</th><td>7" – 8"</td><td>18 – 20 cm</td><td>14" – 16"</td><td><a href="''' + MN_URL + '''">Minnesota DNR</a></td></tr>
<tr><th scope="row">Small car or SUV</th><td>9" – 10"</td><td>23 – 25 cm</td><td>18" – 20"</td><td><a href="''' + MN_URL + '''">Minnesota DNR</a></td></tr>
<tr><th scope="row">Medium SUV or small truck</th><td>11" – 12"</td><td>28 – 30 cm</td><td>22" – 24"</td><td><a href="''' + MN_URL + '''">Minnesota DNR</a></td></tr>
<tr><th scope="row">Medium truck</th><td>13"</td><td>33 cm</td><td>26"</td><td><a href="''' + MN_URL + '''">Minnesota DNR</a></td></tr>
<tr><th scope="row">Heavy-duty truck</th><td>16" – 17"</td><td>41 – 43 cm</td><td>32" – 34"</td><td><a href="''' + MN_URL + '''">Minnesota DNR</a></td></tr>
<tr><th scope="row">Heavy-duty truck with wheelhouse shelter</th><td>20"+</td><td>51+ cm</td><td>40"+</td><td><a href="''' + MN_URL + '''">Minnesota DNR</a></td></tr>
</tbody></table></div></section>

<section id="safety-kit"><h2>Recommended ice safety gear (Michigan &amp; Wisconsin DNR)</h2>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Item</th><th>Why agencies recommend it</th><th>Source</th></tr></thead><tbody>
<tr><th scope="row">Spud bar, needle bar, or ice auger</th><td>Test thickness and ice quality as you walk; never guess thickness from shore.</td><td><a href="''' + MI_URL + '''">Michigan DNR</a></td></tr>
<tr><th scope="row">Ice picks / claws</th><td>Wear around your neck outside your coat so you can grip slick ice for self-rescue if you break through.</td><td><a href="''' + MI_URL + '''">Michigan DNR</a> · <a href="''' + WI_URL + '''">Wisconsin DNR</a></td></tr>
<tr><th scope="row">Lifejacket (PFD) or float suit</th><td>Keeps your head above cold water and conserves energy during cold-water shock.</td><td><a href="''' + MI_URL + '''">Michigan DNR</a> · <a href="''' + WI_URL + '''">Wisconsin DNR</a></td></tr>
<tr><th scope="row">Length of rescue rope</th><td>Lets partners assist from solid ice without walking to the broken edge.</td><td><a href="''' + WI_URL + '''">Wisconsin DNR</a></td></tr>
<tr><th scope="row">Cell phone in waterproof bag / two-way comm</th><td>Call for help immediately if submerged or stranded in sudden winter weather.</td><td><a href="''' + MI_URL + '''">Michigan DNR</a> · <a href="''' + WI_URL + '''">Wisconsin DNR</a></td></tr>
</tbody></table></div></section>

<section id="how-to-check"><h2>How to check ice thickness safely before ice fishing</h2>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Build your full winter trip kit with our <a href="/guides/minnesota-ice-fishing-packing-list/">Minnesota ice fishing packing list</a>, compare sleeper shelters in the <a href="/guides/minnesota-fish-house-rental-checklist/">Minnesota fish house rental checklist</a>, check 7-day wind and temperatures on the <a href="/tools/weather/">fishing weather forecast</a>, or explore top ice waters including <a href="/north-america/united-states/south-dakota/waubay-lake-ice-fishing/">Waubay Lake, South Dakota</a>, <a href="/north-america/united-states/north-dakota/devils-lake-walleye-and-reservoir-fishing/">Devils Lake, North Dakota</a>, <a href="/north-america/united-states/minnesota/mille-lacs-lake-lake-and-reservoir-bass/">Mille Lacs Lake</a>, and our <a href="/trip-types/ice-fishing/">ice fishing trip guide</a>.</p></section>

<section id="ice-faq"><h2>Ice thickness &amp; safety questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (3)</summary><ul class="field-sources">
<li><a href="''' + MN_URL + '''">Minnesota Department of Natural Resources: General ice thickness guidelines</a></li>
<li><a href="''' + MI_URL + '''">Michigan Department of Natural Resources: Ice safety</a></li>
<li><a href="''' + WI_URL + '''">Wisconsin Department of Natural Resources: Ice safety</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. No ice is ever 100% safe; always check local thickness before going out.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Safe Ice Thickness Checker',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive ice thickness safety checker and printable Minnesota DNR ice thickness guidelines with Michigan and Wisconsin DNR safety advice.'
            },
            {
                '@type': 'Article',
                'headline': 'Safe ice thickness chart & ice fishing safety checker',
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'citation': [MN_URL, MI_URL, WI_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'Safe ice thickness chart: DNR ice fishing safety guide',
                'url': 'https://castward.app' + PATH,
                'speakable': {
                    '@type': 'SpeakableSpecification',
                    'cssSelector': ['h1', '.geo-answer-box', '.tide-lead', '.cal-steps', 'details summary'],
                },
            },
            {
                '@type': 'FAQPage',
                'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]
            }
        ]
    }).replace('</', '<\\/') + '''</script>
</section></div>'''

    add(
        PATH,
        'Safe Ice Thickness Chart: DNR Ice Fishing Safety Guide',
        'Minnesota DNR ice thickness chart for walking, ATVs, cars and trucks, plus an interactive white-ice calculator and kit list.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'ice-thickness.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
