"""Fly line weight & tippet size chart using AFFTA/AFTMA 30-ft grain standards, X-scale diameter math, and .gov fly guides."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/fly-line-weight-chart/'
REVIEWED = '2026-12-16'

PA_FLY = 'https://www.pa.gov/agencies/fishandboat/fishing/basics/fly-fishing'
TPWD_BOOK = 'https://tpwd.texas.gov/publications/pwdpubs/media/pwd_bk_k0700_0639d.pdf'
NY_CATSKILLS = 'https://extapps.dec.ny.gov/docs/fish_marine_pdf/ffthecatskills.pdf'
FFI_URL = 'https://www.flyfishersinternational.org/Learn-About-Fly-Fishing/Overview/Fly-Fishing-Basics'
NIST_URL = 'https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:.85rem;margin-bottom:1rem}
.fw-field label{display:block;font-weight:600;font-size:.92rem;margin-bottom:.3rem;color:#1b2a1f}
.fw-field select{width:100%;padding:.6rem .7rem;border:1px solid #b8c2a8;border-radius:8px;font-size:1rem;background:#fff;color:#1b2a1f;box-sizing:border-box}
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


FLY_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 230" role="img" aria-label="Diagram comparing Weight-Forward and Double-Taper fly line profiles, the 30-foot AFFTA grain-weight measurement zone, and the backing to tippet rig sequence">
<rect width="680" height="230" rx="10" fill="#fbfcf8"/>
<text x="20" y="26" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">Weight-Forward (WF) vs Double-Taper (DT) fly line &amp; 30-foot grain-weight zone</text>
<!-- 30-foot bracket -->
<line x1="290" y1="46" x2="535" y2="46" stroke="#b34700" stroke-width="1.8"/>
<line x1="290" y1="41" x2="290" y2="51" stroke="#b34700" stroke-width="1.8"/>
<line x1="535" y1="41" x2="535" y2="51" stroke="#b34700" stroke-width="1.8"/>
<text x="412" y="42" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" font-weight="700" fill="#b34700">First 30 ft weighed for AFFTA line rating (grains)</text>
<!-- Weight-Forward profile -->
<text x="20" y="83" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b4d3e">Weight-Forward (WF)</text>
<path d="M 165 78 L 285 78 L 315 72 L 485 72 L 535 77 L 545 77 L 545 81 L 535 81 L 485 86 L 315 86 L 285 80 L 165 80 Z" fill="#295a50"/>
<text x="225" y="99" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" fill="#445448">Thin running line</text>
<text x="405" y="99" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" fill="#1b4d3e">Thick weight-forward belly</text>
<text x="540" y="99" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" fill="#445448">Front taper</text>
<!-- Double-Taper profile -->
<text x="20" y="139" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#2d5a7b">Double-Taper (DT)</text>
<path d="M 165 135 L 210 130 L 490 130 L 535 135 L 545 135 L 545 139 L 535 139 L 490 144 L 210 144 L 165 139 Z" fill="#3a6b8c"/>
<text x="355" y="157" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" fill="#2d5a7b">Symmetric level belly (reversible when front end wears)</text>
<!-- Complete Rig Chain -->
<line x1="20" y1="176" x2="660" y2="176" stroke="#d7dccb" stroke-width="1"/>
<text x="20" y="196" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#1b2a1f">Rig order (reel to fly):</text>
<rect x="155" y="183" width="90" height="22" rx="5" fill="#d9e4cb"/><text x="200" y="198" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" font-weight="600" fill="#1b2a1f">1. Backing</text>
<text x="255" y="198" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" fill="#445448">→</text>
<rect x="265" y="183" width="95" height="22" rx="5" fill="#295a50"/><text x="312" y="198" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" font-weight="600" fill="#fff">2. Fly Line</text>
<text x="370" y="198" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" fill="#445448">→</text>
<rect x="380" y="183" width="115" height="22" rx="5" fill="#e5ebd9"/><text x="437" y="198" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" font-weight="600" fill="#1b2a1f">3. Tapered Leader</text>
<text x="505" y="198" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" fill="#445448">→</text>
<rect x="515" y="183" width="80" height="22" rx="5" fill="#eef4ee" stroke="#9ab09e"/><text x="555" y="198" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" font-weight="600" fill="#1b2a1f">4. Tippet</text>
<text x="605" y="198" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" fill="#445448">→</text>
<rect x="615" y="183" width="46" height="22" rx="5" fill="#f7e3d4"/><text x="638" y="198" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" font-weight="600" fill="#8b3e18">5. Fly</text>
<text x="20" y="222" font-family="system-ui,sans-serif" font-size="10.5" fill="#3d5242">Exact NIST conversion: 1 grain = 0.06479891 grams (437.5 grains = 1 oz).</text>
</svg></div>'''


def install(pages, root, add):
    faq = [
        ('How are fly line weights measured in grains?', 'Under the AFFTA (formerly AFTMA) single-hand fly line standard, line weight is set by the mass in grains of the first 30 feet of the fly line (excluding any level front tip). For example, a standard 5-weight fly line weighs 140 grains (tolerance 134–146 grains, or 9.07 grams) across its first 30 feet.'),
        ('What fly line weight is best for beginners and trout fishing?', 'A 9-foot 5-weight rod matched with a WF5F (Weight-Forward, 5-weight, Floating) line is the most versatile freshwater setup. Pennsylvania Fish & Boat Commission notes that 7.5- to 9-foot fly rods paired with 4-, 5-, or 6-weight lines are reliable choices for trout-sized flies.'),
        ('What is the difference between a fly leader and tippet?', 'As explained by Pennsylvania Fish & Boat Commission, the leader is the tapered section of fishing line tied between the fly line and the tippet, while the tippet is the thin terminal section tied to the end of the leader where you tie on your fly. Replacing tippet extends the life of your tapered leader.'),
        ('How does the X-size tippet chart work?', 'On the standard X-scale, higher X numbers mean thinner line diameters following the formula diameter (inches) = 0.011 − (0.001 × X). For instance, 0X is 0.011 in (0.279 mm), 5X is 0.006 in (0.152 mm), and 7X is 0.004 in (0.102 mm). Breaking strength varies by nylon vs fluorocarbon brand, so check your tippet spool for exact pound-test.'),
        ('Should you buy a Weight-Forward (WF) or Double-Taper (DT) fly line?', 'Weight-Forward (WF) lines concentrate mass in the front head followed by a thin running line, making them easier to cast into wind, punch heavier flies, and shoot line farther. Double-Taper (DT) lines have symmetric tapers on both ends, letting you reverse the line on the reel when one end wears and offering delicate short-range presentations on quiet streams.'),
        ('What do fly line codes like WF5F or WF8S mean?', 'The first letters name the taper (WF = Weight-Forward, DT = Double-Taper), the number is the AFFTA line weight (1 through 12 matching your rod rating), and the final letter names buoyancy (F = Floating, I = Intermediate, S = Sinking, F/S = Sink-Tip).'),
    ]

    steps = [
        ('Match the fly line weight number to the number printed on your fly rod', 'Because fly fishing casts the weight of the line rather than the lure (TPWD), match a 5-weight rod with a 5-weight fly line unless your rod blank specifies otherwise.'),
        ('Pick a Weight-Forward Floating (WF-F) line first', 'A floating Weight-Forward line handles dry flies, nymphs under indicators, and light streamers on rivers and lakes before you ever need specialty sink-tip lines.'),
        ('Attach a 7.5- to 9-foot tapered leader to the fly line', 'Connect the thick butt end of a tapered leader to the welded loop at the front of your fly line with a loop-to-loop handshake connection.'),
        ('Add tippet sized to your fly hook (divide hook size by 3 or 4)', 'Tie 18 to 24 inches of tippet onto the leader with a Double Surgeon’s or Blood knot—for example, 5X tippet for #16–#20 trout flies. NYSDEC’s Catskills guide pairs a size #22 midge or Griffith’s Gnat with 7X tippet.'),
    ]

    affta_rows = [
        ('1 wt', '60 gr', '54–66 gr', '3.89 g', '6X–7X', 'Tiny creeks, brook trout, panfish'),
        ('2 wt', '80 gr', '74–86 gr', '5.18 g', '5X–7X', 'Small brushy streams, delicate dry flies'),
        ('3 wt', '100 gr', '94–106 gr', '6.48 g', '5X–6X', 'Mountain streams, spring creeks, panfish'),
        ('4 wt', '120 gr', '114–126 gr', '7.78 g', '4X–6X', 'Small-to-medium trout streams & dry flies'),
        ('5 wt', '140 gr', '134–146 gr', '9.07 g', '4X–5X', 'All-around trout rivers, tailwaters & lakes'),
        ('6 wt', '160 gr', '152–168 gr', '10.37 g', '3X–5X', 'Large trout rivers, hoppers, smallmouth bass'),
        ('7 wt', '185 gr', '177–193 gr', '11.99 g', '1X–3X', 'Bass poppers, heavy streamers, lake steelhead'),
        ('8 wt', '210 gr', '202–218 gr', '13.61 g', '0X–2X', 'Bonefish, redfish, seatrout, coho salmon, steelhead'),
        ('9 wt', '240 gr', '230–250 gr', '15.55 g', '15–20 lb', 'Permit, striped bass, pike, windy saltwater flats'),
        ('10 wt', '280 gr', '270–290 gr', '18.14 g', '20–40 lb', 'Permit, baby tarpon, Chinook salmon, big stripers'),
        ('11 wt', '330 gr', '318–342 gr', '21.38 g', '40–60 lb', 'Adult tarpon, coastal jacks, heavy wind'),
        ('12 wt', '380 gr', '368–392 gr', '24.62 g', '60–80+ lb', 'Giant tarpon, giant trevally (GT), offshore billfish'),
    ]

    tippet_rows = [
        ('0X', '0.011 in', '0.279 mm', '#2 to #4', 'Bass bugs, heavy streamers, light saltwater'),
        ('1X', '0.010 in', '0.254 mm', '#4 to #6', 'Large streamers, steelhead, heavy river bass'),
        ('2X', '0.009 in', '0.229 mm', '#6 to #8', 'Woolly Buggers, stoneflies, windy banks'),
        ('3X', '0.008 in', '0.203 mm', '#8 to #12', 'Hoppers, big nymphs, heavy trout water'),
        ('4X', '0.007 in', '0.178 mm', '#12 to #16', 'General trout dry flies & nymphs'),
        ('5X', '0.006 in', '0.152 mm', '#14 to #20', 'All-around clear-water trout dry flies & nymphs'),
        ('6X', '0.005 in', '0.127 mm', '#18 to #22', 'Technical tailwaters, selective trout, small mayflies'),
        ('7X', '0.004 in', '0.102 mm', '#20 to #26', 'Tiny midges & Griffith’s Gnat on gin-clear creeks (NYSDEC)'),
        ('8X', '0.003 in', '0.076 mm', '#24 to #28', 'Ultra-selective spring-creek midges & tricos'),
    ]

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Fly line weight &amp; tippet size chart</h1>
<p class="tide-lead">Match 1-wt through 12-wt fly lines by standardized AFFTA 30-foot grain weight (converted to exact <a href="''' + NIST_URL + '''">NIST grams</a>) and size 0X–8X tippets by standard millimeter diameter. Grounded in fly-fishing basics from <a href="''' + PA_FLY + '''">Pennsylvania Fish &amp; Boat Commission</a>, <a href="''' + TPWD_BOOK + '''">TPWD</a>, <a href="''' + NY_CATSKILLS + '''">NYSDEC</a>, and <a href="''' + FFI_URL + '''">Fly Fishers International</a>.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Fly line chart sections"><a href="#matcher">Line &amp; tippet matcher</a> · <a href="#affta-chart">AFFTA grain chart</a> · <a href="#taper-diagram">WF vs DT diagram</a> · <a href="#tippet-chart">Tippet X-size chart</a> · <a href="#how-to-rig">How to rig</a> · <a href="#fly-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Standardized AFFTA fly line weights measure the first 30 feet of line in grains—from 1-weight (60 gr / 3.89 g) to 5-weight (140 gr / 9.07 g) for all-around trout and 8-weight (210 gr / 13.61 g) for salmon or flats—paired with 0X–8X tippets scaled to fly size per <a href="''' + NIST_URL + '''">NIST</a>, <a href="''' + NY_CATSKILLS + '''">NYSDEC</a>, and <a href="''' + TPWD_BOOK + '''">TPWD</a> guides.</p></aside>

<section id="matcher" class="fw-box" data-fly-tool>
<h2>Interactive fly line weight &amp; tippet X-size calculator</h2>
<p class="small">Select a fly line weight (1 wt to 12 wt) and tippet X-size (0X to 8X) to see exact AFFTA 30-foot grain and gram weights, standard tippet diameter, and fly-size range. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="fl-wt">Fly rod &amp; line weight</label><select id="fl-wt" data-fl-wt>
<option value="1">1-weight (60 gr · tiny creeks)</option>
<option value="2">2-weight (80 gr · small streams)</option>
<option value="3">3-weight (100 gr · mountain trout)</option>
<option value="4">4-weight (120 gr · spring creeks &amp; dry flies)</option>
<option value="5" selected>5-weight (140 gr · all-around trout)</option>
<option value="6">6-weight (160 gr · big trout rivers &amp; smallmouth)</option>
<option value="7">7-weight (185 gr · bass &amp; heavy streamers)</option>
<option value="8">8-weight (210 gr · bonefish, redfish, salmon)</option>
<option value="9">9-weight (240 gr · permit, stripers, pike)</option>
<option value="10">10-weight (280 gr · baby tarpon, Chinook)</option>
<option value="11">11-weight (330 gr · adult tarpon)</option>
<option value="12">12-weight (380 gr · giant tarpon, GT, billfish)</option>
</select></div>
<div class="fw-field"><label for="fl-x">Tippet X-size</label><select id="fl-x" data-fl-x>
<option value="0">0X (0.011 in / 0.279 mm)</option>
<option value="1">1X (0.010 in / 0.254 mm)</option>
<option value="2">2X (0.009 in / 0.229 mm)</option>
<option value="3">3X (0.008 in / 0.203 mm)</option>
<option value="4">4X (0.007 in / 0.178 mm)</option>
<option value="5" selected>5X (0.006 in / 0.152 mm)</option>
<option value="6">6X (0.005 in / 0.127 mm)</option>
<option value="7">7X (0.004 in / 0.102 mm)</option>
<option value="8">8X (0.003 in / 0.076 mm)</option>
</select></div>
</div>
<div class="fw-out" data-fl-output aria-live="polite"><p class="small">Default selection: 5-wt Fly Line — 140 grains (9.07 g, tolerance 134–146 gr) paired with 5X tippet (0.006 in / 0.152 mm).</p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-fl-print>Print fly line &amp; tippet chart</button></div>
<noscript><p class="small">Enable JavaScript to use the interactive matcher, or read the complete AFFTA grain weight and tippet X-size tables below.</p></noscript>
</section>
''' + tool_hero_figure('fly-line-weight-chart') + '''

<section id="affta-chart"><h2>AFFTA / AFTMA fly line weight chart (first 30 feet)</h2>
<p>Every standard single-hand fly line is weighed across its first 30 feet (excluding any short level front tip). Grams are calculated with the exact NIST factor <code>1 grain = 0.06479891 g</code>.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Line weight</th><th>Target (grains)</th><th>Tolerance range</th><th>Target (grams)</th><th>Typical tippet</th><th>Common fisheries</th></tr></thead><tbody>''' + ''.join(
        f'<tr><th scope="row">{E(wt)}</th><td>{E(tg)}</td><td>{E(rg)}</td><td>{E(gm)}</td><td>{E(tp)}</td><td>{E(us)}</td></tr>'
        for wt, tg, rg, gm, tp, us in affta_rows
    ) + '''</tbody></table></div></section>

<section id="taper-diagram"><h2>Fly line taper profiles &amp; complete rig order</h2>
''' + FLY_SVG + '''
<p>Unlike spinning or baitcasting gear, fly fishing casts the weighted fly line itself (<a href="''' + TPWD_BOOK + '''">TPWD Basic Fishing Booklet</a>). <a href="''' + PA_FLY + '''">Pennsylvania Fish &amp; Boat Commission</a> describes the fly reel, the numbered fly line, the tapered leader, and the tippet that the fly is tied to.</p></section>

<section id="tippet-chart"><h2>Fly fishing tippet size chart (0X to 8X)</h2>
<p>Standard X-scale tippet diameters follow <code>diameter (in) = 0.011 − (0.001 × X)</code>. Breaking strength varies across nylon and fluorocarbon brands at the same diameter, so verify the exact pound-test printed on your tippet spool.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>X-Size</th><th>Diameter (in)</th><th>Diameter (mm)</th><th>Typical fly sizes</th><th>Common use</th></tr></thead><tbody>''' + ''.join(
        f'<tr><th scope="row">{E(xs)}</th><td>{E(di)}</td><td>{E(dm)}</td><td>{E(fs)}</td><td>{E(us)}</td></tr>'
        for xs, di, dm, fs, us in tippet_rows
    ) + '''</tbody></table></div></section>

<section id="how-to-rig"><h2>How to match a fly rod, line, leader &amp; tippet in 4 steps</h2>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Tie stronger fly-to-tippet and leader knots with our <a href="/tools/fishing-knots/">interactive fishing knots guide</a>, compare spinning and casting setups on the <a href="/tools/fishing-rod-power-action-chart/">rod power &amp; action chart</a>, tie starter patterns like the <a href="/guides/how-to-tie-a-woolly-bugger/">Woolly Bugger</a> or <a href="/guides/how-to-tie-an-elk-hair-caddis/">Elk Hair Caddis</a>, or browse <a href="/trip-types/fly-fishing/">fly fishing trips</a>.</p></section>

<section id="fly-faq"><h2>Fly line weight &amp; tippet questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (5)</summary><ul class="field-sources">
<li><a href="''' + PA_FLY + '''">Pennsylvania Fish &amp; Boat Commission: Fly Fishing Basics (rods, line weight, leader &amp; tippet)</a></li>
<li><a href="''' + TPWD_BOOK + '''">Texas Parks and Wildlife Department: Basic Fishing Booklet — Fly Rods (PDF)</a></li>
<li><a href="''' + NY_CATSKILLS + '''">NYSDEC: Fly Fishing the Catskills (PDF)</a></li>
<li><a href="''' + FFI_URL + '''">Fly Fishers International: Learn About Fly Fishing</a></li>
<li><a href="''' + NIST_URL + '''">NIST SP 811 Appendix B.9: Conversion Factors (1 grain = 64.79891 mg)</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Some specialty saltwater and streamer fly lines are intentionally weighted half a size heavy; check the grain weight printed on the box.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Fly Line Weight & Tippet Size Chart',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive 1-wt to 12-wt AFFTA fly line grain weight chart and 0X to 8X tippet diameter calculator with WF vs DT taper diagram.'
            },
            {
                '@type': 'Article',
                'headline': 'Fly Line Weight & Tippet Size Chart: AFFTA Grains & X-Sizes',
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'citation': [PA_FLY, TPWD_BOOK, NY_CATSKILLS, FFI_URL, NIST_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'Fly line weight & tippet size chart: AFFTA grain guide',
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
        'Fly Line Weight & Tippet Size Chart: AFFTA Grain Guide',
        'Interactive 1-wt to 12-wt AFFTA fly line grain weight chart and 0X–8X tippet diameter calculator with WF vs DT diagram and state agency trout setups.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fly-line.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
