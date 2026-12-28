"""Fishing line spool capacity & backing calculator using spool-volume geometry, IGFA line rules, and FWC MRRP."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/fishing-line-spool-calculator/'
REVIEWED = '2026-12-15'

IGFA_URL = 'https://igfa.org/international-angling-rules/'
MRRP_URL = 'https://mrrp.myfwc.com/'
NJ_URL = 'https://www.nj.gov/dep/fgw/pdf/basicfishingbook.pdf'
UT_URL = 'https://wildlife.utah.gov/blog/2025/02/21/learn-to-fish-by-tying-knots'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:.85rem;margin-bottom:1rem}
.fw-field label{display:block;font-weight:600;font-size:.92rem;margin-bottom:.3rem;color:#1b2a1f}
.fw-field select,.fw-field input{width:100%;padding:.6rem .7rem;border:1px solid #b8c2a8;border-radius:8px;font-size:1rem;background:#fff;color:#1b2a1f;box-sizing:border-box}
.fw-out{background:#fff;border:1px solid #cad3bc;border-radius:10px;padding:1rem;margin-top:.75rem}
.fw-res-main{font-size:1.12rem;color:#163020;margin-bottom:.35rem}
.fw-res-main span{font-size:.95rem;color:#3d5242;font-weight:500}
.fw-actions{display:flex;flex-wrap:wrap;gap:.65rem;margin-top:.85rem}
.fw-svg-wrap{background:#fff;border:1px solid #d7dccb;border-radius:12px;padding:1rem;margin:1rem 0;overflow-x:auto}
.fw-svg-wrap svg{max-width:100%;height:auto;display:block;margin:0 auto}
.geo-answer-box{background:#eef3e7;border-left:4px solid #173a2f;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#1b2a1f;line-height:1.55}
@media print{.site-header,.site-footer,.field-local-nav,.fw-actions{display:none!important}}
''' + TOOL_HERO_CSS + '''
</style>'''


SPOOL_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 225" role="img" aria-label="Cross-section diagram of a fishing reel spool showing proper fill level 1/8 inch below the spool rim and mono backing under braided mainline">
<rect width="680" height="225" rx="10" fill="#fbfcf8"/>
<text x="20" y="26" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">Spool cross-section: fill to 1/8 inch below the rim &amp; layer mono backing under braid</text>
<!-- Spool 1: Proper fill with backing + braid -->
<text x="165" y="54" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b4d3e">Proper fill (with mono backing)</text>
<rect x="65" y="68" width="200" height="12" rx="3" fill="#526056"/>
<rect x="65" y="176" width="200" height="12" rx="3" fill="#526056"/>
<rect x="135" y="80" width="60" height="96" fill="#7d8a80"/>
<!-- Mono backing layer -->
<rect x="108" y="80" width="27" height="96" fill="#d9e4cb" stroke="#6b8e3d" stroke-width="1"/>
<rect x="195" y="80" width="27" height="96" fill="#d9e4cb" stroke="#6b8e3d" stroke-width="1"/>
<!-- Braided mainline layer -->
<rect x="80" y="80" width="28" height="96" fill="#295a50" opacity="0.85"/>
<rect x="222" y="80" width="28" height="96" fill="#295a50" opacity="0.85"/>
<!-- 1/8 inch gap arrows -->
<line x1="65" y1="198" x2="80" y2="198" stroke="#b34700" stroke-width="2"/>
<text x="72" y="213" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" font-weight="700" fill="#b34700">1/8" rim gap</text>
<text x="165" y="132" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#fff">Arbor</text>
<text x="215" y="213" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#1b4d3e">Light green = mono backing · Dark = braid</text>
<!-- Spool 2: Underfilled vs Overfilled -->
<line x1="340" y1="44" x2="340" y2="215" stroke="#d7dccb" stroke-width="1.5"/>
<text x="510" y="54" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b2a1f">Why spool fill height matters</text>
<rect x="370" y="70" width="280" height="60" rx="8" fill="#fff3ee" stroke="#e4b8a8"/>
<text x="384" y="92" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#8b1e1e">Overfilled (flush or past lip)</text>
<text x="384" y="112" font-family="system-ui,sans-serif" font-size="11.5" fill="#3a2a26">Line spills off spinning spools in coils, causing wind knots and tangles.</text>
<rect x="370" y="142" width="280" height="60" rx="8" fill="#eef4ee" stroke="#c3d1be"/>
<text x="384" y="164" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b4d3e">Underfilled (&gt; 1/4" below lip)</text>
<text x="384" y="184" font-family="system-ui,sans-serif" font-size="11.5" fill="#2c3e30">Increases spool-lip friction, shortens casts, and slows line recovery per turn.</text>
</svg></div>'''


def install(pages, root, add):
    faq = [
        ('How do you calculate fishing reel line capacity for a different line diameter?', 'Because a reel spool holds a fixed cylindrical volume and line cross-sectional area scales with the square of diameter, estimated capacity follows L2 = L1 × (d1 ÷ d2)². For example, if a reel holds 180 yards of 0.34 mm (12 lb) mono, switching to 0.28 mm (30 lb) braid yields 180 × (0.34 ÷ 0.28)² ≈ 265 yards.'),
        ('Why should you put monofilament backing under braided fishing line?', 'Two reasons: first, slick braided line can spin as a single mass around a smooth metal reel arbor under heavy drag pressure unless anchored by mono backing (or a braid-ready rubberized spool); second, mono backing fills unused spool depth cheaply so a 150-yard spool of braid finishes cleanly 1/8 inch below the lip.'),
        ('How full should you spool a spinning or baitcasting reel?', 'Fill the spool to roughly 1/8 inch (about 3 mm) below the outer lip of the spool. Overfilling causes line to spring off in loops and create wind knots; underfilling drags line across the rim and cuts casting distance.'),
        ('What knot joins monofilament backing to braided mainline?', 'A Double Uni knot (5 to 6 turns per side) reliably joins monofilament backing to braided line and passes smoothly across the spool layers. Use a Uni knot (or arbor knot) to anchor the mono backing to the bare reel spool.'),
        ('What do IGFA International Angling Rules say about fishing line and backing?', 'IGFA rules permit monofilament, multifilament (braid), and lead core multifilament lines, permit backing, and prohibit wire lines for standard line-class records. The catch is classified by the breaking strength of the first 5 meters (16.5 feet) of line directly preceding the double line, leader, or hook, up to a 60 kg (130 lb) maximum line class.'),
        ('How should you dispose of old monofilament fishing line?', 'Never toss old fishing line in the water or leave it on shore, where discarded monofilament entangles birds, turtles, and fish. Cut it into short pieces or drop it in a dedicated line-recycling bin such as Florida FWC’s Monofilament Recovery and Recycling Program (MRRP) bins located across over 40 counties.'),
    ]

    steps = [
        ('Read the rated mono capacity printed on your reel spool', 'Note the printed length (yards) and line diameter (mm) — for example, 12 lb / 0.34 mm / 180 yd — and enter them in the calculator above.'),
        ('Tie monofilament backing to the bare spool arbor', 'Anchor mono backing with an arbor or Uni knot and wind the calculated backing yardage onto the spool under light, even tension.'),
        ('Join backing to braided mainline with a Double Uni knot', 'Tie a 5-to-6-turn Double Uni knot, moisten before cinching tight, and trim both tag ends close so coils lay flat.'),
        ('Spool your mainline to 1/8 inch below the outer rim', 'Keep steady tension on the line as you reel and stop roughly 1/8 inch inside the spool lip to maximize casting distance without wind knots.'),
    ]

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Fishing line spool capacity &amp; backing calculator</h1>
<p class="tide-lead">Convert any reel’s printed monofilament capacity into exact braided, fluorocarbon, or alternate mono yardage—and calculate how many yards of mono backing to wind first so your topshot finishes cleanly 1/8 inch below the spool rim. Uses pure spool-volume math alongside <a href="''' + IGFA_URL + '''">IGFA line rules</a> and <a href="''' + MRRP_URL + '''">Florida FWC line recycling guidance</a>.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Line calculator sections"><a href="#calculator">Calculator</a> · <a href="#comparison">Mono vs Braid vs Fluoro</a> · <a href="#igfa">IGFA rules</a> · <a href="#how-to-spool">How to spool</a> · <a href="#line-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Estimate reel line capacity for a new diameter using spool-volume math: L<sub>2</sub> = L<sub>1</sub> &times; (d<sub>1</sub> &divide; d<sub>2</sub>)&sup2;. Wind monofilament backing first so slick braid cannot slip on the arbor, join with a Double Uni knot, stop 1/8 inch below the rim, and check <a href="''' + IGFA_URL + '''">IGFA line rules</a> for records.</p></aside>

<section id="calculator" class="fw-box" data-line-tool>
<h2>Interactive reel line capacity &amp; braid backing calculator</h2>
<p class="small">Enter the mono rating printed on your reel spool, pick a target line (or type the exact millimeter diameter from your line box), and optionally enter your desired mainline topshot length to compute mono backing yardage. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="ls-rated-yd">Reel rated capacity (yards)</label><input id="ls-rated-yd" data-ls-rated-yd type="number" min="10" max="3000" step="5" value="180"></div>
<div class="fw-field"><label for="ls-rated-dia">Rated line diameter (mm)</label><input id="ls-rated-dia" data-ls-rated-dia type="number" min="0.08" max="1.50" step="0.01" value="0.34"></div>
<div class="fw-field"><label for="ls-preset">Quick target-line preset</label><select id="ls-preset" data-ls-target-preset>
<option value="">Custom diameter (enter below)</option>
<option value="braid-10">10 lb Braid (~0.15 mm)</option>
<option value="braid-15">15 lb Braid (~0.19 mm)</option>
<option value="braid-20">20 lb Braid (~0.23 mm)</option>
<option value="braid-30" selected>30 lb Braid (~0.28 mm)</option>
<option value="braid-40">40 lb Braid (~0.32 mm)</option>
<option value="braid-50">50 lb Braid (~0.36 mm)</option>
<option value="braid-65">65 lb Braid (~0.41 mm)</option>
<option value="mono-6">6 lb Mono (~0.23 mm)</option>
<option value="mono-8">8 lb Mono (~0.28 mm)</option>
<option value="mono-10">10 lb Mono (~0.31 mm)</option>
<option value="mono-12">12 lb Mono (~0.34 mm)</option>
<option value="mono-20">20 lb Mono (~0.46 mm)</option>
<option value="fluoro-10">10 lb Fluoro (~0.28 mm)</option>
<option value="fluoro-12">12 lb Fluoro (~0.31 mm)</option>
<option value="fluoro-15">15 lb Fluoro (~0.35 mm)</option>
</select></div>
<div class="fw-field"><label for="ls-target-dia">Target line diameter (mm)</label><input id="ls-target-dia" data-ls-target-dia type="number" min="0.08" max="1.50" step="0.01" value="0.28"></div>
<div class="fw-field"><label for="ls-desired">Desired mainline length (yd, optional)</label><input id="ls-desired" data-ls-desired-main type="number" min="0" max="3000" step="5" value="150"></div>
<div class="fw-field"><label for="ls-back-dia">Backing mono diameter (mm)</label><input id="ls-back-dia" data-ls-back-dia type="number" min="0.12" max="1.00" step="0.01" value="0.34"></div>
</div>
<div class="fw-out" data-ls-output aria-live="polite"><p class="small">Example loaded: 180 yd of 0.34 mm mono converts to ~265 yd of 0.28 mm (30 lb) braid; spool ~78 yd of 0.34 mm mono backing under a 150 yd braid topshot.</p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-ls-print>Print spool math reference</button></div>
<noscript><p class="small">Enable JavaScript for instant calculation, or use the spool formula L₂ = L₁ × (d₁ ÷ d₂)² below.</p></noscript>
</section>
''' + tool_hero_figure('fishing-line-spool-calculator') + '''

<section id="comparison"><h2>Monofilament vs fluorocarbon vs braided line</h2>
<p>Exact line diameters vary by brand, so always read the millimeter diameter printed on your line box before computing backing. The table below compares typical characteristics across the three core fishing line families.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Line type</th><th>Relative diameter for lb-test</th><th>Stretch &amp; buoyancy</th><th>Common use</th></tr></thead><tbody>
<tr><th scope="row">Monofilament (mono)</th><td>Baseline (e.g., 12 lb ≈ 0.34 mm)</td><td>Moderate stretch; floats or slow-sinks</td><td>All-around freshwater, topwater lures, shock leaders, and reel backing under braid</td></tr>
<tr><th scope="row">Fluorocarbon (fluoro)</th><td>Slightly thinner or similar to mono</td><td>Low stretch; sinks faster than mono</td><td>Low-visibility leaders in clear water, bottom jigs, rocky structure abrasion resistance</td></tr>
<tr><th scope="row">Braided (multifilament)</th><td>Much thinner (e.g., 30 lb braid ≈ 8 lb mono)</td><td>Near-zero stretch; floats</td><td>Longer casts, high spool capacity, deep-water sensitivity, heavy cover (usually paired with mono/fluoro leader)</td></tr>
</tbody></table></div></section>

<section id="igfa"><h2>IGFA line &amp; backing rules plus responsible line recycling</h2>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Rule / practice</th><th>Official standard</th><th>Primary source</th></tr></thead><tbody>
<tr><th scope="row">Permitted line materials</th><td>Monofilament, multifilament (braid), and lead core multifilament lines are permitted; wire lines are prohibited.</td><td><a href="''' + IGFA_URL + '''">IGFA International Angling Rules</a></td></tr>
<tr><th scope="row">Backing &amp; line-class measurement</th><td>Backing is permitted. World-record catches are classified under the breaking strength of the first 5 meters (16.5 feet) of line directly preceding the double line, leader, or hook (single homogenous piece, up to 60 kg / 130 lb line class).</td><td><a href="''' + IGFA_URL + '''">IGFA International Angling Rules</a></td></tr>
<tr><th scope="row">Old fishing line disposal</th><td>Improperly discarded monofilament harms marine life and wildlife. Recycle spent line at designated drop-off tubes such as Florida FWC’s Monofilament Recovery and Recycling Program (bins across over 40 Florida counties).</td><td><a href="''' + MRRP_URL + '''">Florida FWC MRRP</a></td></tr>
</tbody></table></div></section>

<section id="how-to-spool"><h2>How to spool braided line with monofilament backing</h2>
''' + SPOOL_SVG + '''
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Tie reliable backing and leader joins with our <a href="/tools/fishing-knots/">interactive fishing knots guide</a>, pair hooks to your rig with the <a href="/tools/fishing-hook-size-chart/">fishing hook size chart</a>, check catch-and-release weight with the <a href="/tools/fish-weight-calculator/">fish weight calculator</a>, or review tackle basics in <a href="/guides/fishing-gear-you-already-own/">beginner fishing gear</a>.</p></section>

<section id="line-faq"><h2>Fishing line spool &amp; backing questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (4)</summary><ul class="field-sources">
<li><a href="''' + IGFA_URL + '''">International Game Fish Association (IGFA): International Angling Rules</a></li>
<li><a href="''' + MRRP_URL + '''">Florida Fish and Wildlife Conservation Commission: Monofilament Recovery and Recycling Program (MRRP)</a></li>
<li><a href="''' + NJ_URL + '''">New Jersey DEP Fish &amp; Wildlife: Basic Fishing Booklet (PDF)</a></li>
<li><a href="''' + UT_URL + '''">Utah Division of Wildlife Resources: Learn to fish — tying knots</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Spool calculations are geometric estimates; exact yardage depends on spooling tension and real line diameter.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Fishing Line Spool & Backing Calculator',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive fishing reel line capacity and monofilament backing calculator using spool-volume scaling, IGFA line rules, and FWC recycling guidance.'
            },
            {
                '@type': 'Article',
                'headline': 'Fishing line spool capacity & backing calculator',
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'citation': [IGFA_URL, MRRP_URL, NJ_URL, UT_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'Fishing line spool calculator: braid, mono & backing math',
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
        'Fishing Line Spool Calculator: Braid, Mono & Backing Math',
        'Calculate reel line capacity and braid backing yardage with pure spool-volume math, mono-to-braid diameter charts, IGFA line classes and recycling links.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fishing-line.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
