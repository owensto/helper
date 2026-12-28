"""Official fish measurement guide (Total Length, Fork Length, LJFL, CFL) & legal slot converter."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/how-to-measure-a-fish/'
REVIEWED = '2026-12-16'

FWC_URL = 'https://myfwc.com/fishing/saltwater/recreational/measurement/'
TPWD_URL = 'https://tpwd.texas.gov/regulations/outdoor-annual/fishing/measurement-tips'
ECFR_URL = 'https://www.ecfr.gov/current/title-50/chapter-VI/part-635/subpart-A/section-635.2'
NIST_URL = 'https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:.85rem;margin-bottom:1rem}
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


MEASURE_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 264" role="img" aria-label="Anatomical diagram showing Total Length with pinched tail, Fork Length, Lower Jaw Fork Length, and Curved Fork Length measurement points">
<rect width="680" height="264" rx="10" fill="#fbfcf8"/>
<text x="20" y="26" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">Official Fish Length Standards: Total Length (TL) vs Fork Length (FL) vs LJFL vs CFL</text>
<!-- Fish silhouette -->
<path d="M96,126 C155,74 325,66 472,112 L572,72 L534,126 L572,180 L472,140 C325,186 155,178 96,126 Z" fill="#d7e4d5" stroke="#1b4d3e" stroke-width="2.5"/>
<circle cx="138" cy="114" r="6" fill="#1b2a1f"/>
<path d="M182,92 Q168,126 182,160" fill="none" stroke="#1b4d3e" stroke-width="2"/>
<path d="M96,126 L124,132" stroke="#1b4d3e" stroke-width="2"/>
<!-- Vertical guide ticks -->
<line x1="96" y1="48" x2="96" y2="236" stroke="#1b4d3e" stroke-width="1.5" stroke-dasharray="4 3"/>
<line x1="534" y1="48" x2="534" y2="210" stroke="#b5651d" stroke-width="1.5" stroke-dasharray="4 3"/>
<line x1="572" y1="48" x2="572" y2="236" stroke="#1b4d3e" stroke-width="1.5" stroke-dasharray="4 3"/>
<!-- CFL curved line over body -->
<path d="M96,112 C220,56 390,62 534,116" fill="none" stroke="#5b3e96" stroke-width="2.5" stroke-dasharray="6 4"/>
<text x="315" y="57" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#5b3e96">Curved Fork Length (CFL): flexible tape along body contour (tunas)</text>
<!-- FL line -->
<line x1="96" y1="198" x2="534" y2="198" stroke="#b5651d" stroke-width="2.5"/>
<text x="315" y="192" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#8a5300">Fork Length (FL) / Lower Jaw Fork Length (LJFL): straight line to tail fork</text>
<!-- TL line -->
<line x1="96" y1="226" x2="572" y2="226" stroke="#1b4d3e" stroke-width="3"/>
<text x="334" y="220" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#1b4d3e">Total Length (TL): closed mouth to farthest tip of pinched/squeezed tail</text>
<text x="20" y="252" font-family="system-ui,sans-serif" font-size="10.5" fill="#3d5242">Straight-line rules (TL, FL, LJFL) require a flat board or flat tape—never wrap a flexible tape over the curve of the fish unless CFL is specified.</text>
</svg></div>'''


INCH_STEPS = [10, 12, 14, 15, 16, 18, 20, 22, 24, 27, 28, 30, 36, 47, 54, 66, 72]


def install(pages, root, add):
    faq = [
        ('How do you legally measure Total Length (TL) on a fish?', 'Lay the fish flat on its side on a flat rigid measuring board with its mouth closed, compress or squeeze the tail lobes together to obtain maximum length, and measure in a straight line from the most forward point of the head to the farthest tip of the tail.'),
        ('What is the difference between Total Length and Fork Length?', 'Total Length measures in a straight line to the farthest tip of the squeezed tail lobes, whereas Fork Length measures in a straight line from the tip of the snout or closed jaw to the center (inside notch) of the tail fork. On deeply forked fish such as amberjack, cobia, or mahi-mahi, Total Length is several inches longer than Fork Length.'),
        ('What is Lower Jaw Fork Length (LJFL) in NOAA federal regulations?', 'Under 50 CFR § 635.2, Lower Jaw Fork Length (LJFL) is the straight-line measurement from the anterior tip of the lower jaw to the fork of the caudal fin—not along the curve of the body. Federal HMS regulations use LJFL for billfish and swordfish.'),
        ('When do you measure Curved Fork Length (CFL) along the curve of the body?', 'Under 50 CFR § 635.2, Curved Fork Length (CFL) is measured with a flexible tape from the tip of the upper jaw to the fork of the tail along the contour of the body, passing along the top of the pectoral fin and the top of the caudal keel. NOAA Fisheries uses CFL for Atlantic tunas.'),
        ('Should you drape a soft measuring tape over a fish for Total Length or Fork Length?', 'No. Florida FWC explicitly warns that draping a flexible tape over the body contour inflates the reading beyond the legal straight-line measurement. Place a soft tape flat on a hard deck or use a rigid bump board for TL, FL, and LJFL.'),
        ('How do you convert legal fish length between inches and centimeters?', 'Under NIST SP 811, 1 inch equals exactly 2.54 centimeters (25.4 millimeters). Multiply inches by 2.54 to get centimeters, or divide centimeters by 2.54 to get inches.'),
    ]

    steps = [
        ('Confirm which measurement method your regulation specifies', 'Check whether your state or federal rule lists Total Length (TL), Fork Length (FL), Lower Jaw Fork Length (LJFL), or Curved Fork Length (CFL) before landing the fish.'),
        ('Wet the measuring surface and close the fish’s mouth', 'Lay the fish flat on its side on a wet, rigid bump board (or flat deck tape) with the snout pressed against the zero stop and the jaw closed.'),
        ('Position the tail properly for the required rule', 'Squeeze or pinch the tail lobes together for Total Length (TL); read at the inside center of the tail fork for FL or LJFL; trace over the upper body contour only when CFL applies.'),
        ('Verify minimum size or protected slot limits immediately', 'Compare the reading against the waterbody minimum or slot limit (release fish inside a protected slot or below minimum length immediately).'),
    ]

    conv_rows = []
    for inch in INCH_STEPS:
        cm = inch * 2.54
        mm = inch * 25.4
        conv_rows.append(f'<tr><th scope="row">{inch} in</th><td>{cm:.2f} cm</td><td>{mm:.0f} mm</td></tr>')

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>How to measure a fish: Total Length vs Fork Length &amp; legal slot checker</h1>
<p class="tide-lead">Compare official <a href="''' + FWC_URL + '''">Florida FWC</a>, <a href="''' + TPWD_URL + '''">TPWD</a>, and federal <a href="''' + ECFR_URL + '''">50 CFR § 635.2</a> measurement rules (TL, FL, LJFL, CFL), convert inches to centimeters with exact <a href="''' + NIST_URL + '''">NIST</a> factors, and verify minimum or slot limits offline.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Fish measurement sections"><a href="#calculator">Length &amp; slot checker</a> · <a href="#methods-table">4 official methods</a> · <a href="#inch-cm">Inches to cm chart</a> · <a href="#how-to-measure">How to measure</a> · <a href="#measure-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> State and federal agencies enforce four fish measurement methods: Total Length (TL, closed mouth to pinched tail tip), Fork Length (FL, snout to tail fork center), Lower Jaw Fork Length (LJFL, billfish), and Curved Fork Length (CFL, Atlantic tunas) per <a href="''' + FWC_URL + '''">Florida FWC</a>, <a href="''' + TPWD_URL + '''">TPWD</a>, and <a href="''' + ECFR_URL + '''">50 CFR &sect; 635.2</a>; 1 inch equals 2.54 cm.</p></aside>

<section id="calculator" class="fw-box" data-measure-tool>
<h2>Interactive fish length converter &amp; legal slot checker</h2>
<p class="small">Select the required measurement standard, enter the fish’s length in inches or centimeters, and optionally test against a minimum size or harvest/protected slot limit. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="meas-method">Regulation measurement type</label><select id="meas-method" data-meas-method>
<option value="tl" selected>Total Length (TL — closed mouth, pinched tail)</option>
<option value="fl">Fork Length (FL — straight line to tail fork)</option>
<option value="ljfl">Lower Jaw Fork Length (LJFL — straight line, billfish/swordfish)</option>
<option value="cfl">Curved Fork Length (CFL — body contour, Atlantic tunas)</option>
</select></div>
<div class="fw-field"><label for="meas-val">Measured fish length</label><input id="meas-val" type="number" step="0.25" min="1" max="400" value="22" data-meas-val></div>
<div class="fw-field"><label for="meas-unit">Unit</label><select id="meas-unit" data-meas-unit>
<option value="in" selected>Inches (in)</option>
<option value="cm">Centimeters (cm)</option>
</select></div>
<div class="fw-field"><label for="meas-rule">Optional limit check (in same unit)</label><select id="meas-rule" data-meas-rule>
<option value="none" selected>Unit conversion &amp; method guide only</option>
<option value="min">Minimum length limit (must be &ge; A)</option>
<option value="harvest-slot">Harvest slot (keep only between A and B)</option>
<option value="protect-slot">Protected slot (must release between A and B)</option>
</select></div>
<div class="fw-field"><label for="meas-a">Limit A (min or lower bound)</label><input id="meas-a" type="number" step="0.5" min="0" max="400" value="18" data-meas-a></div>
<div class="fw-field"><label for="meas-b">Limit B (upper slot bound)</label><input id="meas-b" type="number" step="0.5" min="0" max="400" value="27" data-meas-b></div>
</div>
<div class="fw-out" data-meas-output aria-live="polite"><p class="fw-res-main"><strong>22.00 in = 55.88 cm (559 mm) — Total Length (TL)</strong></p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-meas-print>Print fish measurement guide</button></div>
<noscript><p class="small">Enable JavaScript for instant unit conversion and slot checks, or use the official rules and inch-to-centimeter tables below.</p></noscript>
</section>
''' + tool_hero_figure('how-to-measure-a-fish') + '''

<section id="methods-table"><h2>The 4 official fish length standards</h2>
''' + MEASURE_SVG + '''
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Standard</th><th>Start point</th><th>End point</th><th>Tool &amp; path</th><th>Common agency examples</th></tr></thead><tbody>
<tr><th scope="row">Total Length (TL)</th><td>Most forward point of head, mouth closed</td><td>Farthest tip of tail with lobes squeezed/pinched together</td><td>Straight line on flat rigid board (do not curve over body)</td><td><a href="/species/red-drum/">Red drum</a>, <a href="/species/spotted-seatrout/">spotted seatrout</a>, <a href="/species/walleye/">walleye</a>, <a href="/species/largemouth-bass/">bass</a>, snappers, groupers, flounder (FWC &amp; TPWD)</td></tr>
<tr><th scope="row">Fork Length (FL)</th><td>Tip of snout / closed jaw</td><td>Center (inner notch) of tail fork</td><td>Straight line on flat rigid board or flat tape</td><td><a href="/species/greater-amberjack/">Greater amberjack</a>, <a href="/species/mahi-mahi/">mahi-mahi</a>, <a href="/species/king-mackerel/">king mackerel</a>, <a href="/species/bluefish/">bluefish</a>, <a href="/species/bull-shark/">sharks</a> (FWC &amp; NOAA)</td></tr>
<tr><th scope="row">Lower Jaw Fork Length (LJFL)</th><td>Anterior tip of the lower jaw</td><td>Center fork of the caudal (tail) fin</td><td>Straight-line measurement only (not along body contour)</td><td><a href="/species/atlantic-white-marlin/">White marlin</a>, <a href="/species/swordfish/">swordfish</a>, blue marlin, sailfish (50 CFR &sect; 635.2)</td></tr>
<tr><th scope="row">Curved Fork Length (CFL)</th><td>Tip of the upper jaw</td><td>Fork of the tail</td><td>Flexible tape along body contour over pectoral fin &amp; caudal keel</td><td><a href="/species/bluefin-tuna/">Atlantic bluefin tuna</a>, <a href="/species/yellowfin-tuna/">yellowfin tuna</a>, bigeye tuna (50 CFR &sect; 635.2)</td></tr>
</tbody></table></div></section>

<section id="inch-cm"><h2>Exact inches to centimeters fish length table</h2>
<p>Exact <a href="''' + NIST_URL + '''">NIST SP 811</a> conversion: <strong>1 inch = 2.54 cm = 25.4 mm</strong> (exact). Useful for Canadian, Australian, and international fisheries using metric limits.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Inches (in)</th><th>Centimeters (cm)</th><th>Millimeters (mm)</th></tr></thead><tbody>
''' + ''.join(conv_rows) + '''
</tbody></table></div></section>

<section id="how-to-measure"><h2>How to measure a fish accurately in 4 steps</h2>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Once measured, estimate catch-and-release weight on the <a href="/tools/fish-weight-calculator/">fish weight calculator</a>, check safe consumption limits on the <a href="/tools/fish-mercury-safe-eating-chart/">FDA fish mercury chart</a>, or confirm state licences on the <a href="/fishing-licenses/">US fishing licence hub</a>.</p></section>

<section id="measure-faq"><h2>Fish measurement questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (4)</summary><ul class="field-sources">
<li><a href="''' + FWC_URL + '''">Florida Fish and Wildlife Conservation Commission (FWC): Saltwater Fish Measurement Rules (TL, FL, LJFL)</a></li>
<li><a href="''' + TPWD_URL + '''">Texas Parks and Wildlife Department (TPWD): Outdoor Annual Fish Measurement Tips</a></li>
<li><a href="''' + ECFR_URL + '''">Electronic Code of Federal Regulations: 50 CFR &sect; 635.2 Definitions (Curved Fork Length &amp; Lower Jaw Fork Length)</a></li>
<li><a href="''' + NIST_URL + '''">NIST SP 811, Appendix B.8: Exact Length Conversion Factor (1 inch = 25.4 mm)</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Always verify state-specific measurement exceptions (such as ragged-edge tail filaments or hard-tailed species) in your local rule book.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Fish Length Measurement & Legal Slot Checker',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive fish measurement converter (inches to cm/mm) and legal minimum/slot checker covering Total Length (TL), Fork Length (FL), LJFL, and CFL.'
            },
            {
                '@type': 'Article',
                'headline': 'How to Measure a Fish: Total Length vs Fork Length, LJFL & CFL Guide',
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'citation': [FWC_URL, TPWD_URL, ECFR_URL, NIST_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'How to measure a fish: total vs fork length & slot check',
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
        'How to Measure a Fish: Total vs Fork Length & Slot Check',
        'Official fish measurement guide (FWC, TPWD, 50 CFR 635.2): Total Length (pinched tail), Fork Length, LJFL, CFL, exact NIST inch-cm converter & slot checker.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fish-measure.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
