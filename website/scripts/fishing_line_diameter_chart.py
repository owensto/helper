"""Fishing line diameter & braid-to-mono equivalent chart plus IGFA line-class matcher."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/fishing-line-diameter-chart/'
REVIEWED = '2026-12-15'

IGFA_URL = 'https://igfa.org/international-angling-rules/'
NIST_URL = 'https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9'
MRRP_URL = 'https://mrrp.myfwc.com/'
NY_URL = 'https://extapps.dec.ny.gov/docs/fish_marine_pdf/gsfishing2.pdf'
NJ_URL = 'https://www.nj.gov/dep/fgw/pdf/basicfishingbook.pdf'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(195px,1fr));gap:.85rem;margin-bottom:1rem}
.fw-field label{display:block;font-weight:600;font-size:.92rem;margin-bottom:.3rem;color:#1b2a1f}
.fw-field select,.fw-field input{width:100%;padding:.6rem .7rem;border:1px solid #b8c2a8;border-radius:8px;font-size:1rem;background:#fff;color:#1b2a1f;box-sizing:border-box}
.fw-out{background:#fff;border:1px solid #cad3bc;border-radius:10px;padding:1rem;margin-top:.75rem}
.fw-res-main{font-size:1.1rem;color:#163020;margin-bottom:.35rem}
.fw-res-sub{font-size:.94rem;color:#3d5242;margin:.25rem 0 0}
.fw-actions{display:flex;flex-wrap:wrap;gap:.65rem;margin-top:.85rem}
.fw-svg-wrap{background:#fff;border:1px solid #d7dccb;border-radius:12px;padding:1rem;margin:1rem 0;overflow-x:auto}
.fw-svg-wrap svg{max-width:100%;height:auto;display:block;margin:0 auto}
.geo-answer-box{background:#eef3e7;border-left:4px solid #173a2f;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#1b2a1f;line-height:1.55}
@media print{.site-header,.site-footer,.field-local-nav,.fw-actions{display:none!important}}
''' + TOOL_HERO_CSS + '''
</style>'''


DIAM_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 225" role="img" aria-label="Scaled diameter comparison showing why 20 lb braided line packs like 6 lb monofilament on a fishing reel spool">
<rect width="680" height="225" rx="10" fill="#fbfcf8"/>
<text x="20" y="26" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">Why braid-to-mono equivalents matter (typical published line diameters)</text>
<!-- Row 1: 6 lb Mono ~0.23 mm -->
<text x="20" y="64" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b2a1f">6 lb Monofilament</text>
<rect x="205" y="51" width="165" height="18" rx="4" fill="#89a87a"/>
<text x="380" y="64" font-family="system-ui,sans-serif" font-size="11.5" fill="#2c3e30">~0.23 mm (0.009 in)</text>
<!-- Row 2: 20 lb Braid ~0.23 mm -->
<text x="20" y="102" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b4d3e">20 lb Braided Line</text>
<rect x="205" y="89" width="165" height="18" rx="4" fill="#1b4d3e"/>
<text x="380" y="102" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#1b4d3e">~0.23 mm (0.009 in) — matches 6 lb mono diameter</text>
<!-- Row 3: 20 lb Mono ~0.46 mm -->
<text x="20" y="140" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#7a3e00">20 lb Monofilament</text>
<rect x="205" y="127" width="330" height="18" rx="4" fill="#c98945"/>
<text x="545" y="140" font-family="system-ui,sans-serif" font-size="11.5" fill="#7a3e00">~0.46 mm (0.018 in)</text>
<!-- Row 4: 20 lb Fluoro ~0.41 mm -->
<text x="20" y="178" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#2c5e7a">20 lb Fluorocarbon</text>
<rect x="205" y="165" width="295" height="18" rx="4" fill="#3a7ca5"/>
<text x="510" y="178" font-family="system-ui,sans-serif" font-size="11.5" fill="#2c5e7a">~0.41 mm (0.016 in)</text>
<text x="20" y="212" font-family="system-ui,sans-serif" font-size="11" fill="#3d5242">Exact diameters vary by brand and strand count (1 in = 25.4 mm exact, NIST SP 811). Always verify the mm printed on your spool box.</text>
</svg></div>'''


IGFA_CLASSES = [
    ('1 kg', '2 lb', '2.20 lb', 'Ultralight panfish, trout, world-record light-tackle'),
    ('2 kg', '4 lb', '4.40 lb', 'Stream trout, crappie, bluegill, light spinning'),
    ('3 kg', '6 lb', '6.61 lb', 'Walleye jigs, finesse bass, river smallmouth'),
    ('4 kg', '8 lb', '8.81 lb', 'All-around freshwater bass, walleye, inshore trout'),
    ('6 kg', '12 lb', '13.22 lb', 'Heavier bass cover, redfish, snook, salmon drift'),
    ('8 kg', '16 lb', '17.63 lb', 'Coastal stripers, pike, medium inshore baitcasting'),
    ('10 kg', '20 lb', '22.04 lb', 'Heavy freshwater catfish, king mackerel, coastal trolling'),
    ('15 kg', '30 lb', '33.06 lb', 'Offshore mahi, sailfish, big striped bass, surf casting'),
    ('24 kg', '50 lb', '52.91 lb', 'Stand-up offshore tuna, wahoo, white marlin, heavy reef'),
    ('37 kg', '80 lb', '81.57 lb', 'Heavy offshore trolling, blue marlin, large sharks'),
    ('60 kg', '130 lb', '132.27 lb', 'Maximum IGFA line class: giant bluefin tuna & grander marlin'),
]

REF_ROWS = [
    (4, 0.20, 0.18, None, '—'),
    (6, 0.23, 0.21, 0.12, '1–2 lb mono'),
    (8, 0.28, 0.25, 0.13, '2 lb mono'),
    (10, 0.30, 0.28, 0.15, '2–4 lb mono'),
    (12, 0.33, 0.31, 0.17, '4 lb mono'),
    (15, 0.38, 0.35, 0.19, '4 lb mono'),
    (20, 0.46, 0.41, 0.23, '6 lb mono'),
    (30, 0.56, 0.50, 0.28, '8 lb mono'),
    (40, 0.61, 0.56, 0.32, '10–12 lb mono'),
    (50, 0.70, 0.65, 0.36, '12 lb mono'),
    (65, 0.78, 0.74, 0.41, '15–17 lb mono'),
    (80, 0.90, 0.85, 0.43, '18–20 lb mono'),
]


def _in(mm):
    return f'{mm / 25.4:.4f} in'


def install(pages, root, add):
    faq = [
        ('What is the monofilament diameter equivalent of 20 lb braided fishing line?', 'Typical 20 lb braided line measures roughly 0.23 mm (0.009 in) across—nearly the same diameter as typical 6 lb monofilament. That is why a spinning reel rated for 6 lb mono holds roughly the same yardage of 20 lb braid.'),
        ('How do you convert fishing line diameter from millimeters to inches?', 'Divide millimeters by 25.4 to get inches, or multiply inches by 25.4 to get millimeters (exact NIST SP 811 definition: 1 inch = 25.4 mm). For example, 0.30 mm equals 0.0118 inches.'),
        ('Why does IGFA list 20 lb line as 10 kg (22.04 lb) and 50 lb line as 24 kg (52.91 lb)?', 'Under IGFA International Angling Rules, world-record line classes are officially tested in metric kilograms (1 kg through 60 kg), and the traditional US pound label is the customary class name. A 10 kg class line must break at or below 10 kg (22.04 lb in the IGFA table) in laboratory testing.'),
        ('Are monofilament and fluorocarbon the exact same diameter at the same pound-test?', 'Not always. Many 100% fluorocarbon lines run slightly thinner or denser than standard nylon monofilament of the same stated pound-test, and every brand varies. Always check the exact millimeter diameter printed on your line spool before calculating reel capacity.'),
        ('When should you pair braided mainline with a fluorocarbon or monofilament leader?', 'Anglers commonly tie a 2- to 6-foot fluorocarbon or monofilament leader onto braided mainline in clear water or around rocks, oyster bars, and docks. Use our fishing knots guide to tie a Double Uni or FG knot cleanly between braid and leader.'),
        ('How should you recycle or dispose of old fishing line?', 'Never discard monofilament or braid on shore or in the water, where loose line entangles wildlife. Put used monofilament and fluorocarbon in dedicated recycling bins such as Florida FWC’s Monofilament Recovery and Recycling Program (MRRP) stations. Braided line cannot be recycled: cut it into pieces shorter than 12 inches and put it in a covered trash bin.'),
    ]

    steps = [
        ('Read the millimeter (mm) or inch diameter on your line box', 'Because two brands of 15 lb line can differ in thickness by 15% or more, always start with the exact printed diameter rather than pound-test alone.'),
        ('Convert between mm and inches with exact 25.4 mm/in math', 'Use the interactive converter above to translate metric spool ratings (e.g., 0.28 mm) into US inch specs (0.0110 in) or vice versa.'),
        ('Match braided mainline diameter to your reel’s printed mono rating', 'Compare your braid’s diameter to the monofilament equivalent column, then enter exact numbers in the Castward line spool calculator to figure exact backing and topshot yards.'),
        ('Verify IGFA class ceilings if fishing for records or tournaments', 'Remember that IGFA tests the first 5 meters (16.5 feet) ahead of the leader against the metric kilogram limit (1 kg to 60 kg), not the retail label on the spool.'),
    ]

    igfa_rows = ''.join(
        f'<tr><th scope="row">{E(kg)}</th><td>{E(lb)}</td><td>{E(mx)}</td><td>{E(use)}</td></tr>'
        for kg, lb, mx, use in IGFA_CLASSES
    )
    ref_table_rows = []
    for lb, mono, fluoro, braid, eq in REF_ROWS:
        b_cell = f'{braid:.2f} mm ({_in(braid)})' if braid is not None else 'Not standard'
        ref_table_rows.append(
            f'<tr><th scope="row">{lb} lb</th>'
            f'<td>{mono:.2f} mm ({_in(mono)})</td>'
            f'<td>{fluoro:.2f} mm ({_in(fluoro)})</td>'
            f'<td>{b_cell}</td>'
            f'<td>{E(eq)}</td></tr>'
        )

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Fishing line diameter &amp; braid-to-mono chart</h1>
<p class="tide-lead">Compare typical monofilament, fluorocarbon, and braided fishing line diameters, convert millimeters to inches using exact <a href="''' + NIST_URL + '''">NIST SP 811</a> math (1 in = 25.4 mm), and check official <a href="''' + IGFA_URL + '''">IGFA metric line classes</a> (1 kg / 2 lb through 60 kg / 130 lb).</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Line diameter sections"><a href="#converter">Diameter converter</a> · <a href="#diameter-chart">Braid-to-mono chart</a> · <a href="#igfa-classes">IGFA classes</a> · <a href="#materials">Line comparison</a> · <a href="#how-to-match">How to match</a> · <a href="#diam-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Typical 20 lb braided line measures about 0.23 mm (0.0091 in)—matching 6 lb monofilament diameter—while 30 lb braid (~0.28 mm) matches 8 lb mono. Convert exact spool millimeters to inches by dividing by 25.4 per <a href="''' + NIST_URL + '''">NIST SP 811</a>, and verify metric <a href="''' + IGFA_URL + '''">IGFA line classes</a> (1–60 kg).</p></aside>

<section id="converter" class="fw-box" data-diam-tool>
<h2>Interactive fishing line diameter &amp; braid-to-mono converter</h2>
<p class="small">Pick a line type and pound-test to see typical diameter ranges, matching IGFA line class, and braid-to-mono equivalent—or type any printed spool diameter (mm or inches) for an instant exact conversion. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="diam-type">Line material</label><select id="diam-type" data-diam-type>
<option value="braid" selected>Braided line (PE / spectra)</option>
<option value="mono">Monofilament (nylon)</option>
<option value="fluoro">Fluorocarbon (100%)</option>
</select></div>
<div class="fw-field"><label for="diam-lb">Stated pound-test</label><select id="diam-lb" data-diam-lb>
<option value="4">4 lb</option><option value="6">6 lb</option><option value="8">8 lb</option>
<option value="10">10 lb</option><option value="12">12 lb</option><option value="15">15 lb</option>
<option value="20" selected>20 lb</option><option value="30">30 lb</option><option value="40">40 lb</option>
<option value="50">50 lb</option><option value="65">65 lb</option><option value="80">80 lb</option>
</select></div>
<div class="fw-field"><label for="diam-custom">Or enter exact diameter (optional)</label><input id="diam-custom" type="number" step="0.001" min="0" placeholder="e.g. 0.23 or 0.009" data-diam-custom></div>
<div class="fw-field"><label for="diam-unit">Custom input unit</label><select id="diam-unit" data-diam-unit>
<option value="mm" selected>Millimeters (mm)</option>
<option value="in">Inches (in)</option>
</select></div>
</div>
<div class="fw-out" data-diam-output aria-live="polite"><p class="fw-res-main"><strong>20 lb Braided Line:</strong> typical diameter ~0.23 mm (0.0091 in) — packs like <strong>6 lb monofilament</strong> on a reel spool.</p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-diam-print>Print line diameter chart</button></div>
<noscript><p class="small">Enable JavaScript for instant mm-to-inch conversions, or read the complete reference charts below.</p></noscript>
</section>
''' + tool_hero_figure('fishing-line-diameter-chart') + '''

<section id="diameter-chart"><h2>Typical fishing line diameter &amp; braid-to-mono chart</h2>
<p>Exact line diameters vary by brand, copolymer blend, and 4-strand vs 8-strand braid weave. Use the reference chart below as a starting point, then verify the millimeter number printed on your spool box.</p>
''' + DIAM_SVG + '''
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Pound-test</th><th>Typical mono</th><th>Typical fluorocarbon</th><th>Typical braid</th><th>Braid = mono diam. equiv.</th></tr></thead><tbody>
''' + ''.join(ref_table_rows) + '''
</tbody></table></div>
<p class="small">Need exact reel yardage or mono backing length? Enter your spool’s printed mm directly in our <a href="/tools/fishing-line-spool-calculator/">fishing line spool capacity calculator</a>.</p></section>

<section id="igfa-classes"><h2>Official IGFA line &amp; tippet classes (metric &amp; customary)</h2>
<p>Under <a href="''' + IGFA_URL + '''">IGFA International Angling Rules</a>, world-record line classes are defined in metric kilograms (1 kg through 60 kg maximum). The table shows each official metric ceiling alongside its US customary pound-class label and the pound equivalent that IGFA publishes for that class.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>IGFA metric class</th><th>US customary label</th><th>IGFA pound equivalent</th><th>Typical fishing application</th></tr></thead><tbody>
''' + igfa_rows + '''
</tbody></table></div></section>

<section id="materials"><h2>Monofilament vs fluorocarbon vs braid at a glance</h2>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Property</th><th>Monofilament</th><th>Fluorocarbon</th><th>Braided line</th></tr></thead><tbody>
<tr><th scope="row">Diameter per lb-test</th><td>Widest (baseline)</td><td>Slightly thinner to similar vs mono</td><td>Thinnest (~1/3 to 1/2 mono diameter)</td></tr>
<tr><th scope="row">Stretch &amp; sensitivity</th><td>Noticeable stretch (absorbs shock on trebles)</td><td>Low stretch (higher sensitivity than mono)</td><td>Near-zero stretch (highest sensitivity)</td></tr>
<tr><th scope="row">Buoyancy</th><td>Nearly neutral / floats slowly</td><td>Sinks faster than mono</td><td>Floats / cuts water cleanly</td></tr>
<tr><th scope="row">Abrasion &amp; visibility</th><td>Moderate abrasion; visible in clear water</td><td>High abrasion resistance; low underwater visibility</td><td>High linear strength; visible—often paired with a leader</td></tr>
<tr><th scope="row">Recommended knots</th><td>Improved Clinch, Palomar, Uni</td><td>Palomar, Uni, San Diego Jam</td><td>Palomar, Double Uni or FG knot to leader</td></tr>
</tbody></table></div></section>

<section id="how-to-match"><h2>How to match fishing line diameter in 4 steps</h2>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Pair this chart with our <a href="/tools/fishing-line-spool-calculator/">reel spool capacity calculator</a>, tie clean braid-to-leader connections in the <a href="/tools/fishing-knots/">essential fishing knots guide</a>, match blank ratings in the <a href="/tools/fishing-rod-power-action-chart/">rod power &amp; action chart</a>, or check fly tippet diameters (0X–8X) in the <a href="/tools/fly-line-weight-chart/">fly line weight chart</a>.</p></section>

<section id="diam-faq"><h2>Fishing line diameter questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (5)</summary><ul class="field-sources">
<li><a href="''' + IGFA_URL + '''">International Game Fish Association (IGFA): International Angling Rules (metric line classes 1 kg–60 kg)</a></li>
<li><a href="''' + NIST_URL + '''">NIST SP 811: Metric / SI Unit Conversion Factors (1 in = 25.4 mm exact; 1 kg = 2.20462 lb)</a></li>
<li><a href="''' + MRRP_URL + '''">Florida FWC: Monofilament Recovery and Recycling Program (MRRP)</a></li>
<li><a href="https://mrrp.myfwc.com/faq/">Florida FWC: MRRP questions and answers (which line can be recycled)</a></li>
<li><a href="''' + NY_URL + '''">NYSDEC: Beginners’ Guide to Freshwater Fishing — Basic Tackle &amp; Line (PDF)</a></li>
<li><a href="''' + NJ_URL + '''">New Jersey DEP Fish &amp; Wildlife: Basic Fishing Booklet (PDF)</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Typical diameter ranges reflect standard published averages; always check your line manufacturer’s exact millimeter rating.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Fishing Line Diameter & Braid-to-Mono Converter',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive fishing line diameter converter (mm to inches), braid-to-mono diameter equivalent chart, and IGFA metric line class table.'
            },
            {
                '@type': 'Article',
                'headline': 'Fishing Line Diameter & Braid-to-Mono Chart: Mono, Fluoro, Braid & IGFA Classes',
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'citation': [IGFA_URL, NIST_URL, MRRP_URL, NY_URL, NJ_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'Fishing line diameter & braid-to-mono chart',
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
        'Fishing Line Diameter & Braid-to-Mono Chart | Castward',
        'Fishing line diameter chart and mm-to-inch converter: compare monofilament, fluorocarbon, and braid equivalents alongside official IGFA line classes.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fishing-line-diameter.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
