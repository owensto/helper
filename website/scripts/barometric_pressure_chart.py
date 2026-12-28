"""Barometric pressure converter (inHg, hPa, mb, mmHg) and NWS marine wind warning checker."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/barometric-pressure-fishing-chart/'
REVIEWED = '2026-12-16'

NOAA_PRESSURE_URL = 'https://www.noaa.gov/jetstream/atmosphere/air-pressure'
NOAA_AIRMASS_URL = 'https://www.noaa.gov/jetstream/synoptic/air-masses'
NWS_CWD_URL = 'https://www.weather.gov/marine/cwd'
NIST_URL = 'https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:.85rem;margin-bottom:1rem}
.fw-field label{display:block;font-weight:600;font-size:.92rem;margin-bottom:.3rem;color:#1b2a1f}
.fw-field select,.fw-field input{width:100%;padding:.6rem .7rem;border:1px solid #b8c2a8;border-radius:8px;font-size:1rem;background:#fff;color:#1b2a1f;box-sizing:border-box}
.fw-out{background:#fff;border:1px solid #cad3bc;border-radius:10px;padding:1rem;margin-top:.75rem}
.fw-res-main{font-size:1.08rem;color:#163020;margin-bottom:.4rem}
.fw-res-sub{font-size:.94rem;color:#3d5242;margin:.3rem 0 0}
.fw-actions{display:flex;flex-wrap:wrap;gap:.65rem;margin-top:.85rem}
.fw-svg-wrap{background:#fff;border:1px solid #d7dccb;border-radius:12px;padding:1rem;margin:1rem 0;overflow-x:auto}
.fw-svg-wrap svg{max-width:100%;height:auto;display:block;margin:0 auto}
.geo-answer-box{background:#eef3e7;border-left:4px solid #173a2f;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#1b2a1f;line-height:1.55}
@media print{.site-header,.site-footer,.field-local-nav,.fw-actions{display:none!important}}
''' + TOOL_HERO_CSS + '''
</style>'''


PRESSURE_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 218" role="img" aria-label="Scale comparing barometric pressure in inches of mercury and hectopascals around standard sea-level pressure 29.92 inHg / 1013.25 hPa, plus NWS marine wind advisory and warning thresholds">
<rect width="680" height="218" rx="10" fill="#fbfcf8"/>
<text x="20" y="25" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">NOAA Standard Sea-Level Pressure Scale &amp; NWS Marine Wind Warnings</text>
<!-- Pressure scale bar -->
<rect x="20" y="44" width="210" height="34" rx="6" fill="#fbe9e7" stroke="#8b1e1e"/>
<text x="125" y="60" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#8b1e1e">Low Pressure</text>
<text x="125" y="73" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.8" fill="#1b2a1f">Below standard · Approaching lows / fronts</text>
<rect x="236" y="44" width="208" height="34" rx="6" fill="#e6f2ec" stroke="#1b4d3e"/>
<text x="340" y="60" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#1b4d3e">Standard Sea Level: 29.92 inHg</text>
<text x="340" y="73" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.8" fill="#1b2a1f">1013.25 hPa / mb (NOAA JetStream)</text>
<rect x="450" y="44" width="210" height="34" rx="6" fill="#eef4f9" stroke="#26547c"/>
<text x="555" y="60" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#26547c">High Pressure</text>
<text x="555" y="73" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.8" fill="#1b2a1f">Above standard · Sinking, clearer air</text>
<!-- NWS Wind Warning Bands -->
<text x="20" y="106" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b2a1f">NWS Coastal Warning Display Program Sustained Wind / Frequent Gust Thresholds:</text>
<rect x="20" y="118" width="155" height="62" rx="7" fill="#fdf4e3" stroke="#b5651d"/>
<text x="97" y="137" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#8a5300">Small Craft Advisory</text>
<text x="97" y="153" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.2" fill="#1b2a1f">20–33 knots (by region)</text>
<text x="97" y="168" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.5" fill="#3d5242">Check local WFO wave rule</text>
<rect x="185" y="118" width="155" height="62" rx="7" fill="#fde7d9" stroke="#c04d00"/>
<text x="262" y="137" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#9c3c00">Gale Warning</text>
<text x="262" y="153" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.2" fill="#1b2a1f">34–47 knots</text>
<text x="262" y="168" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.5" fill="#3d5242">39–54 mph</text>
<rect x="350" y="118" width="150" height="62" rx="7" fill="#fbe9e7" stroke="#8b1e1e"/>
<text x="425" y="137" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#8b1e1e">Storm Warning</text>
<text x="425" y="153" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.2" fill="#1b2a1f">48–63 knots</text>
<text x="425" y="168" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.5" fill="#3d5242">55–73 mph</text>
<rect x="510" y="118" width="150" height="62" rx="7" fill="#f3d6d6" stroke="#680f0f"/>
<text x="585" y="137" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#680f0f">Hurricane Force</text>
<text x="585" y="153" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.2" fill="#1b2a1f">64+ knots</text>
<text x="585" y="168" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.5" fill="#3d5242">74+ mph</text>
<text x="20" y="204" font-family="system-ui,sans-serif" font-size="10" fill="#3d5242">Sources: NOAA JetStream Air Pressure, NWS Coastal Warning Display Program, and NIST SP 811 (1 inHg = 33.86389 hPa/mb).</text>
</svg></div>'''


def install(pages, root, add):
    faq = [
        ('What is standard sea-level barometric pressure in inHg and hPa?', 'NOAA JetStream defines standard sea-level atmospheric pressure as 29.92 inches of mercury (inHg), which equals 1013.25 hectopascals (hPa) or 1013.25 millibars (mb).'),
        ('Are hectopascals (hPa) and millibars (mb) the same number?', 'Yes. As NOAA JetStream notes, although the unit names differ, their numerical value is identical: 1 hPa = 1 mb, and standard sea-level pressure is 1013.25 in both units.'),
        ('How do you convert inches of mercury (inHg) to millibars or hPa?', 'Multiply inches of mercury (inHg) by 33.86389 (from NIST SP 811, conventional inch of mercury at 0°C = 3,386.389 Pa = 33.86389 hPa). For example, 29.92 inHg × 33.86389 = 1013.21 hPa; the small gap to 1013.25 hPa exists because 29.92 is a rounded figure (1013.25 hPa ÷ 33.86389 = 29.9213 inHg).'),
        ('Does barometric pressure alone decide whether fishing will be good or bad?', 'No. Weather agencies do not rate barometric numbers as guaranteed good or bad fishing days. Falling pressure signals approaching low-pressure systems, cloud cover, wind shifts, and fronts, while rising pressure accompanies clearing air masses—and safety thresholds like Small Craft Advisories matter far more for trip decisions.'),
        ('What wind speeds trigger an NWS Small Craft Advisory vs a Gale Warning?', 'Under the NWS Coastal Warning Display Program, Small Craft Advisory wind thresholds vary by region and start at 20 to 25 knots; most regions end the range at 33 knots (plus regional wave criteria, such as waves greater than 4 feet in the Central region, Minnesota to Ohio, or seas of 7 feet or greater in the Southern region). Gale Warnings apply nationwide to sustained winds or frequent gusts of 34 to 47 knots (39 to 54 mph).'),
        ('Why do boaters track rapid pressure drops before launching?', 'A steep barometric pressure fall indicates a strengthening pressure gradient and approaching front or low-pressure center, which drives stronger winds and steeper waves. Check the local NWS Coastal Waters or Nearshore Marine Forecast before leaving the dock.'),
    ]

    steps = [
        ('Enter the current barometer reading from a local NWS station or watch', 'Type the reading in inHg, hPa/mb, or mmHg to convert all three units and see how far above or below standard sea-level pressure (29.92 inHg / 1013.25 hPa) conditions sit.'),
        ('Note the 3-hour pressure trend rather than a single snapshot', 'Falling pressure points to an approaching front or low-pressure trough; rising pressure follows frontal passage as high pressure builds.'),
        ('Check NWS marine wind and wave advisories for your region', 'Enter forecast sustained winds or frequent gusts in knots to compare against NWS Small Craft Advisory, Gale, and Storm Warning thresholds.'),
        ('Log weather alongside water temperature and tides', 'Pair local barometric shifts with Castward’s weather tool, tide charts, and water-temperature guide instead of relying on simplified good/bad day scores.'),
    ]

    ref_rows = [
        ('29.20 inHg', '988.8 hPa / mb', '741.7 mmHg', '-0.72 inHg / -24.4 hPa', 'Well below standard — check NWS marine warnings'),
        ('29.50 inHg', '999.0 hPa / mb', '749.3 mmHg', '-0.42 inHg / -14.3 hPa', 'Well below standard sea-level pressure'),
        ('29.75 inHg', '1007.5 hPa / mb', '755.7 mmHg', '-0.17 inHg / -5.8 hPa', 'Below standard sea-level pressure'),
        ('29.92 inHg', '1013.25 hPa / mb', '760.0 mmHg', '0.00 (Standard)', 'NOAA standard sea-level atmospheric pressure'),
        ('30.10 inHg', '1019.3 hPa / mb', '764.5 mmHg', '+0.18 inHg / +6.1 hPa', 'Above standard sea-level pressure'),
        ('30.30 inHg', '1026.1 hPa / mb', '769.6 mmHg', '+0.38 inHg / +12.8 hPa', 'Well above standard sea-level pressure'),
        ('30.50 inHg', '1032.8 hPa / mb', '774.7 mmHg', '+0.58 inHg / +19.6 hPa', 'Well above standard sea-level pressure'),
    ]

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Barometric pressure fishing chart &amp; inHg / hPa converter</h1>
<p class="tide-lead">Convert barometric pressure between inches of mercury (inHg), hectopascals (hPa), millibars (mb), and mmHg using <a href="''' + NIST_URL + '''">NIST SP 811</a> and <a href="''' + NOAA_PRESSURE_URL + '''">NOAA JetStream</a>, and check forecast winds against official <a href="''' + NWS_CWD_URL + '''">NWS Small Craft Advisory and Gale Warning thresholds</a>.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Barometric pressure sections"><a href="#pressure-calc">Pressure &amp; wind converter</a> · <a href="#pressure-table">inHg to hPa reference chart</a> · <a href="#nws-warnings">NWS marine warning table</a> · <a href="#how-to-read">How to read pressure</a> · <a href="#pressure-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> <a href="''' + NOAA_PRESSURE_URL + '''">NOAA JetStream</a> defines standard sea-level barometric pressure as 29.92 inHg (1013.25 hPa / mb, or 760 mmHg). Convert exact readings using <a href="''' + NIST_URL + '''">NIST SP 811</a> factors (1 inHg = 33.8639 hPa) and check forecast winds against <a href="''' + NWS_CWD_URL + '''">NWS Small Craft Advisory</a> thresholds (20–33 kt by region) before launching.</p></aside>

<section id="pressure-calc" class="fw-box" data-pressure-tool>
<h2>Interactive barometric pressure converter &amp; NWS wind checker</h2>
<p class="small">Enter a barometric pressure reading and optional forecast wind speed to convert units instantly and check official NWS Coastal Warning Display thresholds. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="bp-val">Barometric reading</label><input id="bp-val" type="number" min="25" max="1100" step="0.01" value="29.92" data-bp-val></div>
<div class="fw-field"><label for="bp-unit">Pressure unit</label><select id="bp-unit" data-bp-unit>
<option value="inhg" selected>inHg (inches of mercury)</option>
<option value="hpa">hPa / mb (hectopascals / millibars)</option>
<option value="mmhg">mmHg (millimetres of mercury)</option>
</select></div>
<div class="fw-field"><label for="bp-trend">3-hour trend</label><select id="bp-trend" data-bp-trend>
<option value="steady" selected>Steady</option>
<option value="falling">Falling (approaching low / front)</option>
<option value="rising">Rising (building high / post-front)</option>
</select></div>
<div class="fw-field"><label for="bp-wind">Forecast wind (knots)</label><input id="bp-wind" type="number" min="0" max="150" step="1" value="15" data-bp-wind></div>
</div>
<div class="fw-out" data-bp-output aria-live="polite"><p class="fw-res-main"><strong>29.92 inHg = 1013.21 hPa (mb) = 760.0 mmHg</strong> (at NOAA standard sea-level pressure, 29.92 inHg / 1013.25 hPa).</p><p class="fw-res-sub"><strong>15 knots (17.3 mph):</strong> Below standard NWS Small Craft Advisory wind thresholds (20–33 kt depending on region), though local wave height, steepness, and vessel size still govern safe launching.</p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-bp-print>Print barometric pressure chart</button></div>
<noscript><p class="small">Enable JavaScript for instant conversion, or read the inHg-to-hPa and NWS marine warning tables below.</p></noscript>
</section>
''' + tool_hero_figure('barometric-pressure-fishing-chart') + '''

<section id="pressure-table"><h2>Barometric pressure conversion chart (inHg, hPa / mb &amp; mmHg)</h2>
<p>NOAA JetStream defines standard sea-level pressure as <strong>29.92 inHg</strong> or <strong>1013.25 hPa / mb</strong>. Castward does not assign unverified "good" or "bad" fishing day scores to pressure numbers; instead, track pressure trends alongside cloud cover, wind speed, water temperature, and official marine forecasts.</p>
''' + PRESSURE_SVG + '''
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>inHg</th><th>hPa / mb</th><th>mmHg</th><th>vs Standard Sea Level</th><th>Position on the scale</th></tr></thead><tbody>
''' + ''.join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td><td>{E(e)}</td></tr>' for a, b, c, d, e in ref_rows) + '''
</tbody></table></div></section>

<section id="nws-warnings"><h2>NWS Coastal Warning Display Program wind &amp; wave criteria</h2>
<p>Values below are taken from the <a href="''' + NWS_CWD_URL + '''">NOAA National Weather Service Coastal Warning Display Program</a>. NWS describes "frequent gusts" as typically long-duration conditions (greater than 2 hours).</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Advisory / warning level</th><th>Region</th><th>Sustained wind or frequent gusts</th><th>Wave / sea height note</th></tr></thead><tbody>
<tr><th scope="row">Small Craft Advisory</th><td>Eastern (ME–SC, Lake Erie)</td><td>25–33 knots (20–25 to 33 kt bays/harbors)</td><td>Seas or waves 5–7 ft and greater (area dependent)</td></tr>
<tr><th scope="row">Small Craft Advisory</th><td>Central (MN–OH Great Lakes)</td><td>22–33 knots inclusive</td><td>Waves greater than 4 feet</td></tr>
<tr><th scope="row">Small Craft Advisory</th><td>Southern (GA–TX &amp; Caribbean)</td><td>20–33 knots</td><td>Forecast seas 7 ft or greater for &gt; 2 hours</td></tr>
<tr><th scope="row">Small Craft Advisory</th><td>Western (WA–CA)</td><td>21–33 knots</td><td>Wave heights &gt; 10 ft or hazardous wave steepness</td></tr>
<tr><th scope="row">Small Craft Advisory</th><td>Alaska</td><td>23–33 knots</td><td>Rough seas locally significant (no lower than 8 ft)</td></tr>
<tr><th scope="row">Small Craft Advisory</th><td>Pacific (Hawaii, Guam, AS)</td><td>25+ knots (22–33 kt Guam/NMI)</td><td>Seas 10 ft or greater</td></tr>
<tr><th scope="row">Gale Warning</th><td>All NWS marine zones</td><td>34–47 knots (39–54 mph)</td><td>Non-tropical cyclone warning</td></tr>
<tr><th scope="row">Storm Warning</th><td>All NWS marine zones</td><td>48–63 knots (55–73 mph)</td><td>Non-tropical cyclone warning</td></tr>
<tr><th scope="row">Hurricane Force Wind Warning</th><td>All NWS marine zones</td><td>64 knots (74 mph) or greater</td><td>Extreme marine hazard</td></tr>
</tbody></table></div></section>

<section id="how-to-read"><h2>How to use barometric pressure and NWS forecasts in 4 steps</h2>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Check live local conditions on Castward’s <a href="/tools/weather/">marine &amp; fishing weather tool</a>, <a href="/tools/tides/">NOAA tide charts</a>, <a href="/tools/fishing-calendar/">lunar fishing calendar</a>, and <a href="/tools/fish-water-temperature-chart/">water temperature chart</a>.</p></section>

<section id="pressure-faq"><h2>Barometric pressure and marine weather questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (4)</summary><ul class="field-sources">
<li><a href="''' + NOAA_PRESSURE_URL + '''">NOAA JetStream: Air Pressure (29.92 inHg / 1013.25 hPa &amp; mb standard sea-level pressure)</a></li>
<li><a href="''' + NOAA_AIRMASS_URL + '''">NOAA JetStream: Air Masses</a></li>
<li><a href="''' + NWS_CWD_URL + '''">NOAA National Weather Service: Coastal Warning Display Program (Small Craft Advisory, Gale, Storm &amp; Hurricane Force criteria)</a></li>
<li><a href="''' + NIST_URL + '''">NIST SP 811, Appendix B.8: Pressure &amp; Speed Conversion Factors (1 inHg = 33.86389 hPa; 1 knot = 1.150779 mph)</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Always check the official local NWS Coastal Waters or Nearshore Marine Forecast before launching any vessel.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Barometric Pressure Fishing Converter & NWS Wind Checker',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Offline barometric pressure converter (inHg, hPa, mb, mmHg) using NIST SP 811 & NOAA JetStream standards plus NWS Coastal Warning Display wind thresholds.'
            },
            {
                '@type': 'Article',
                'headline': 'Barometric Pressure Fishing Chart & inHg / hPa Converter',
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'citation': [NOAA_PRESSURE_URL, NOAA_AIRMASS_URL, NWS_CWD_URL, NIST_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'Barometric pressure fishing chart & inHg / hPa converter',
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
        'Barometric Pressure Fishing Chart & inHg / hPa Converter',
        'Convert barometric pressure (inHg, hPa, mb, mmHg) with NOAA sea-level standards (29.92 inHg / 1013.25 hPa) and check NWS Small Craft Advisory & Gale limits.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'barometric-pressure.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
