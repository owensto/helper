"""Fish weight calculator: length & girth weight estimator backed by WI DNR, SC DNR, and TPWD formulas."""
import hashlib
import json
from html import escape as E
from affiliate_expansion import _render_embed_box

PATH = '/tools/fish-weight-calculator/'
REVIEWED = '2026-12-15'

WI_URL = 'https://dnr.wisconsin.gov/topic/Fishing/questions/estfishweight'
SC_URL = 'https://www.dnr.sc.gov/marine/tagfish/weight.html'
TX_URL = 'https://tpwd.texas.gov/landwater/land/habitats/faq/fisheries/f4.phtml'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:.85rem;margin-bottom:1rem}
.fw-field label{display:block;font-weight:600;font-size:.92rem;margin-bottom:.3rem;color:#1b2a1f}
.fw-field select,.fw-field input{width:100%;padding:.6rem .7rem;border:1px solid #b8c2a8;border-radius:8px;font-size:1rem;background:#fff;color:#1b2a1f;box-sizing:border-box}
.fw-out{background:#fff;border:1px solid #cad3bc;border-radius:10px;padding:1rem;margin-top:.75rem}
.fw-res-main{font-size:1.15rem;color:#163020;margin-bottom:.35rem}
.fw-res-main span{font-size:.98rem;color:#3d5242;font-weight:500}
.fw-actions{display:flex;flex-wrap:wrap;gap:.65rem;margin-top:.85rem}
.fw-svg-wrap{background:#fff;border:1px solid #d7dccb;border-radius:12px;padding:1rem;margin:1rem 0;overflow-x:auto}
.fw-svg-wrap svg{max-width:100%;height:auto;display:block;margin:0 auto}
.fw-3d-card{margin:1.15rem 0;border-radius:16px;overflow:hidden;border:1px solid #26483b;background:#0d211b;color:#f4f2eb;box-shadow:0 12px 28px rgba(10,28,22,.16)}
.fw-3d-head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;padding:12px 16px;border-bottom:1px solid rgba(255,255,255,.1);font-size:12.5px}
.fw-3d-head b{color:#f0cf82;letter-spacing:.04em;text-transform:uppercase;font-size:11px}
.fw-3d-stage{position:relative;width:100%;height:260px;touch-action:none;cursor:grab}
.fw-3d-stage:active{cursor:grabbing}
.fw-3d-stage canvas{display:block;width:100%;height:100%}
.tool-hero-figure{margin:1.1rem 0 1.4rem;border-radius:14px;overflow:hidden;border:1px solid #d7dccb;background:#fff}
.tool-hero-figure img{display:block;width:100%;height:auto;max-height:320px;object-fit:cover}
.geo-answer-box{background:#eef3e7;border-left:4px solid #173a2f;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#1b2a1f;line-height:1.55}
@media print{.site-header,.site-footer,.field-local-nav,.fw-actions,.fw-3d-card,.tool-hero-figure{display:none!important}}
</style>'''


MEASURE_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 260" role="img" aria-label="Diagram showing total length, fork length, and maximum girth measurements on a fish">
<rect width="680" height="260" rx="10" fill="#fbfcf8"/>
<text x="20" y="26" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">How to measure length (L) and girth (G) before releasing your fish</text>
<!-- Fish silhouette -->
<path d="M90 135 C150 75, 290 70, 420 112 C465 126, 495 128, 535 90 L520 135 L535 180 C495 142, 465 144, 420 158 C290 200, 150 195, 90 135 Z" fill="#dbe6cf" stroke="#2d4c36" stroke-width="2.5"/>
<!-- Dorsal & pectoral fins -->
<path d="M235 83 Q290 54 355 94" fill="#c6d8b4" stroke="#2d4c36" stroke-width="2"/>
<path d="M185 152 Q215 176 245 162" fill="#c6d8b4" stroke="#2d4c36" stroke-width="2"/>
<!-- Eye & gill -->
<circle cx="132" cy="122" r="6" fill="#1b2a1f"/>
<circle cx="130" cy="120" r="2" fill="#fff"/>
<path d="M168 106 Q155 135 168 164" fill="none" stroke="#2d4c36" stroke-width="2"/>
<!-- Girth line -->
<ellipse cx="268" cy="135" rx="14" ry="52" fill="none" stroke="#b34700" stroke-width="2.5" stroke-dasharray="6 4"/>
<line x1="268" y1="83" x2="268" y2="56" stroke="#b34700" stroke-width="1.5"/>
<text x="276" y="62" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#b34700">Girth (G): wrap soft tape around widest body point</text>
<!-- Fork length -->
<line x1="90" y1="205" x2="520" y2="205" stroke="#1f5a7a" stroke-width="2"/>
<line x1="90" y1="135" x2="90" y2="238" stroke="#1f5a7a" stroke-width="1.2" stroke-dasharray="3 3"/>
<line x1="520" y1="135" x2="520" y2="212" stroke="#1f5a7a" stroke-width="1.2" stroke-dasharray="3 3"/>
<text x="195" y="200" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1f5a7a">Fork Length (SCDNR marine standard: jaw to tail fork)</text>
<!-- Total length -->
<line x1="90" y1="234" x2="535" y2="234" stroke="#1b2a1f" stroke-width="2"/>
<line x1="535" y1="180" x2="535" y2="240" stroke="#1b2a1f" stroke-width="1.2" stroke-dasharray="3 3"/>
<text x="180" y="250" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b2a1f">Total Length (freshwater standard: closed snout to tail tip)</text>
</svg></div>'''


def ref_rows():
    """Mathematically computed quick-reference table directly from WI DNR length-only formulas."""
    # Columns: Length (in), Walleye (L^3/2700), Northern Pike (L^3/3500), Sunfish (L^3/1200)
    lengths = [8, 10, 12, 16, 20, 24, 28, 32, 36, 40]
    out = []
    for l in lengths:
        wall = f'{(l ** 3) / 2700:.2f} lb' if l >= 12 else '—'
        pike = f'{(l ** 3) / 3500:.2f} lb' if l >= 20 else '—'
        sun = f'{(l ** 3) / 1200:.2f} lb' if l <= 12 else '—'
        cm = round(l * 2.54)
        out.append(f'<tr><th scope="row">{l} in ({cm} cm)</th><td>{wall}</td><td>{pike}</td><td>{sun}</td></tr>')
    return ''.join(out)


def install(pages, root, add):
    faq = [
        ('How do you calculate fish weight from length and girth?', 'For most freshwater and saltwater gamefish, South Carolina DNR and Texas Parks & Wildlife use (Girth × Girth × Length) ÷ 800, with both measurements in inches and the result in pounds. For example, a 36-inch red drum with a 19-inch girth estimates to (19 × 19 × 36) ÷ 800 = 16.25 pounds.'),
        ('How do you estimate fish weight with length only (no girth)?', 'Wisconsin DNR publishes three length-only formulas in inches: Walleye = (Length × Length × Length) ÷ 2,700; Northern Pike = (Length × Length × Length) ÷ 3,500; and Sunfish = (Length × Length × Length) ÷ 1,200. A 16-inch walleye estimates to 1.5 pounds.'),
        ('How does the Wisconsin DNR bass weight formula differ from Texas Parks & Wildlife?', 'Wisconsin DNR calculates bass weight as (Length × Length × Girth) ÷ 1,200, while Texas Parks & Wildlife uses the general (Girth × Girth × Length) ÷ 800 formula (citing a 26-inch, 20.25-inch girth ShareLunker bass at 13.33 pounds).'),
        ('Should I use fork length or total length in a fish weight calculator?', 'Match the agency standard for your water. South Carolina DNR specifies fork length (lower jaw to the fork of the tail) for marine species such as red drum, while freshwater guides typically measure total length from closed snout to the tip of the tail.'),
        ('How can I measure girth without taking a large fish out of the water?', 'South Carolina DNR notes that if you can only measure a fish from one side in the water, measure the full depth from top to bottom at the fattest point and double that measurement to estimate girth.'),
        ('Are length-and-girth fish weight formulas exact enough for state records?', 'No. Wisconsin DNR, South Carolina DNR and Texas Parks & Wildlife all describe the result as an estimate or approximate weight. Official state or IGFA records require weighing the fish on a certified scale.'),
    ]

    steps = [
        ('Wet your hands and tape before handling the fish', 'Keep the fish in the water or on a wet bump board so protective slime stays intact.'),
        ('Measure length in inches (or centimeters)', 'Measure from the tip of the lower jaw to the fork of the tail for marine fish (SCDNR) or closed mouth to tail tip for freshwater fish.'),
        ('Measure maximum girth around the widest point', 'Wrap a soft cloth tape around the thickest part of the body—or measure top-to-bottom on one side and double it if keeping the fish in the water.'),
        ('Select the matching agency formula and compute', 'Choose the Wisconsin DNR species formula or the general SCDNR/TPWD ÷ 800 formula to get estimated pounds and kilograms immediately.'),
    ]

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Fish weight calculator: length &amp; girth formulas</h1>
<p class="tide-lead">Estimate a fish’s weight in pounds and kilograms without hanging it on a scale. This calculator runs six official state fisheries agency formulas from the <a href="''' + WI_URL + '''">Wisconsin DNR</a>, <a href="''' + SC_URL + '''">South Carolina DNR</a>, and <a href="''' + TX_URL + '''">Texas Parks &amp; Wildlife Department</a>—covering general sportfish, trout, bass, walleye, northern pike, and sunfish.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Calculator sections"><a href="#calculator">Calculator</a> · <a href="#formulas">Agency formulas</a> · <a href="#reference-chart">Length-weight chart</a> · <a href="#how-to-measure">How to measure</a> · <a href="#weight-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> To estimate fish weight in pounds from inches without a scale, calculate (Girth &times; Girth &times; Length) &divide; 800 per <a href="''' + SC_URL + '''">South Carolina DNR</a> and <a href="''' + TX_URL + '''">TPWD</a>, or use <a href="''' + WI_URL + '''">Wisconsin DNR</a> length-only formulas for walleye (L&sup3; &divide; 2,700), pike (L&sup3; &divide; 3,500), and sunfish (L&sup3; &divide; 1,200).</p></aside>
<section id="calculator" class="fw-box" data-fw-calc>
<h2>Interactive fish weight calculator</h2>
<p class="small">Select your species formula, choose inches or centimeters, and enter your measurements. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="fw-species">Species &amp; agency formula</label><select id="fw-species" data-fw-species>
<option value="general">General sportfish / redfish / saltwater (SCDNR &amp; TPWD: L × G² ÷ 800)</option>
<option value="trout">Trout (WI DNR: L × G² ÷ 800)</option>
<option value="bass">Bass (WI DNR: L² × G ÷ 1,200)</option>
<option value="walleye">Walleye — length only (WI DNR: L³ ÷ 2,700)</option>
<option value="pike">Northern pike — length only (WI DNR: L³ ÷ 3,500)</option>
<option value="sunfish">Sunfish / bluegill — length only (WI DNR: L³ ÷ 1,200)</option>
</select></div>
<div class="fw-field"><label for="fw-unit">Units</label><select id="fw-unit" data-fw-unit><option value="in">Inches &amp; pounds (in / lb)</option><option value="cm">Centimeters &amp; kilograms (cm / kg)</option></select></div>
<div class="fw-field"><label for="fw-length">Length (<span data-fw-len-unit>in</span>)</label><input id="fw-length" data-fw-length type="number" min="1" max="200" step="0.25" value="26"></div>
<div class="fw-field" data-fw-girth-wrap><label for="fw-girth">Girth (<span data-fw-len-unit>in</span>)</label><input id="fw-girth" data-fw-girth type="number" min="1" max="150" step="0.25" value="20.25"></div>
</div>
<div class="fw-out" data-fw-output aria-live="polite"><p class="small">Example loaded: 26 in × 20.25 in girth = 13.33 lb (TPWD ShareLunker bass example).</p></div>
<div class="fw-3d-card" data-fish-3d>
<div class="fw-3d-head"><b>Interactive 3D Fish Model</b><span data-fish-3d-readout>Drag to rotate 360° · Morphs live with length &amp; girth</span></div>
<div class="fw-3d-stage"><canvas aria-label="Interactive 3D fish model showing length and girth proportions"></canvas></div>
</div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-fw-print>Print pocket weight chart</button><button type="button" class="btn btn-ghost" data-fw-copy disabled>Copy result action sheet</button><button type="button" class="btn btn-ghost" data-fw-download disabled>Download result JSON</button></div>
<p class="small" data-fw-status role="status"></p>
<textarea data-fw-sheet aria-label="Fish weight action sheet" rows="10" readonly hidden></textarea>
<noscript><p class="small">Enable JavaScript for instant calculation, or use the official agency formula table below.</p></noscript>
</section>
<figure class="tool-hero-figure"><img src="/media/tools/fish-weight-calculator-1200.webp" srcset="/media/tools/fish-weight-calculator-640.webp 640w, /media/tools/fish-weight-calculator-1200.webp 1200w" sizes="(max-width:760px) calc(100vw - 32px), 920px" width="1200" height="800" alt="Aluminum fish measuring bump board, soft cloth girth tape, and matte fishing pliers on wet boat decking beside clear water" loading="lazy" decoding="async"></figure>

<section id="formulas"><h2>Official state agency fish weight formulas</h2>
<p>Every formula below comes directly from a live state fisheries agency publication. Measurements are in inches and results are in pounds.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Species / group</th><th>Formula (inches → lbs)</th><th>Worked example</th><th>Source</th></tr></thead><tbody>
<tr><th scope="row">General sportfish &amp; marine (red drum, bass, saltwater)</th><td>(Girth × Girth × Length) ÷ 800</td><td>36 in fork length × 19 in girth = 16.25 lb (red drum)</td><td><a href="''' + SC_URL + '''">South Carolina DNR</a></td></tr>
<tr><th scope="row">Largemouth bass &amp; general freshwater</th><td>(Girth × Girth × Length) ÷ 800</td><td>26 in length × 20.25 in girth = 13.33 lb (ShareLunker bass)</td><td><a href="''' + TX_URL + '''">Texas Parks &amp; Wildlife</a></td></tr>
<tr><th scope="row">Trout</th><td>(Length × Girth × Girth) ÷ 800</td><td>20 in × 12 in girth = 3.60 lb</td><td><a href="''' + WI_URL + '''">Wisconsin DNR</a></td></tr>
<tr><th scope="row">Bass</th><td>(Length × Length × Girth) ÷ 1,200</td><td>20 in × 15 in girth = 5.00 lb</td><td><a href="''' + WI_URL + '''">Wisconsin DNR</a></td></tr>
<tr><th scope="row">Walleye (length only)</th><td>(Length × Length × Length) ÷ 2,700</td><td>16 in walleye = 1.5 lb</td><td><a href="''' + WI_URL + '''">Wisconsin DNR</a></td></tr>
<tr><th scope="row">Northern pike (length only)</th><td>(Length × Length × Length) ÷ 3,500</td><td>32 in pike = 9.36 lb</td><td><a href="''' + WI_URL + '''">Wisconsin DNR</a></td></tr>
<tr><th scope="row">Sunfish / bluegill (length only)</th><td>(Length × Length × Length) ÷ 1,200</td><td>10 in sunfish = 0.83 lb</td><td><a href="''' + WI_URL + '''">Wisconsin DNR</a></td></tr>
</tbody></table></div></section>

<section id="reference-chart"><h2>Quick length-to-weight reference chart (no girth needed)</h2>
<p>Values below are computed directly from the Wisconsin DNR length-only equations for <a href="/species/walleye/">walleye</a>, <a href="/species/northern-pike/">northern pike</a>, and <a href="/species/bluegill/">sunfish</a>. Use them on the boat or ice when you only have a bump board.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Fish length</th><th>Walleye (L³ ÷ 2,700)</th><th>Northern pike (L³ ÷ 3,500)</th><th>Sunfish / bluegill (L³ ÷ 1,200)</th></tr></thead><tbody>''' + ref_rows() + '''</tbody></table></div></section>

<section id="how-to-measure"><h2>How to measure a fish accurately for catch and release</h2>
''' + MEASURE_SVG + '''
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Before keeping any fish, check state size limits and possession rules in our <a href="/fishing-licenses/">50-state fishing licence and rules hub</a>, verify your species with our <a href="/species/">species ID guides</a> (including <a href="/species/shoal-bass/">shoal bass</a>, <a href="/species/red-drum/">red drum</a>, <a href="/species/rainbow-trout/">rainbow trout</a>, and <a href="/species/mahi-mahi/">mahi-mahi</a>), and tie dependable connections with our <a href="/tools/fishing-knots/">essential fishing knots selector</a>.</p></section>

<section id="weight-faq"><h2>Fish weight calculator questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (3)</summary><ul class="field-sources">
<li><a href="''' + WI_URL + '''">Wisconsin Department of Natural Resources: Estimating fish weight</a></li>
<li><a href="''' + SC_URL + '''">South Carolina Department of Natural Resources: Marine Game Fish Tagging Program — Estimating Fish Weight</a></li>
<li><a href="''' + TX_URL + '''">Texas Parks &amp; Wildlife Department: Private Fisheries FAQ — Estimating weight of a caught-and-released fish</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Estimates are approximate and do not replace a certified scale for record submissions.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Fish Weight Calculator',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Offline length-and-girth fish weight calculator using Wisconsin DNR, South Carolina DNR, and Texas Parks & Wildlife formulas.'
            },
            {
                '@type': 'Article',
                'headline': 'Fish weight calculator: length & girth formulas',
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'citation': [WI_URL, SC_URL, TX_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'Fish weight calculator from length and girth',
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

    body += '<div class="wrap">' + _render_embed_box(PATH, 'Fish weight calculator') + '</div>'
    add(
        PATH,
        'Fish Weight Calculator: Length & Girth Formula (DNR Charts)',
        'Estimate fish weight from length and girth using official Wisconsin DNR, South Carolina DNR and TPWD formulas for bass, walleye, pike, trout and redfish.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fish-weight.js') + '" defer></script>'
        '<script src="' + asset(root, 'fish-3d.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
