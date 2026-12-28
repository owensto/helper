"""Fishing rod power & action chart and interactive matcher backed by MN DNR, NYSDEC, VA DWR, and NJDEP."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/fishing-rod-power-action-chart/'
REVIEWED = '2026-12-15'

MN_TROUT = 'https://www.dnr.state.mn.us/gofishing/how-catch-trout.html'
MN_WALLEYE = 'https://www.dnr.state.mn.us/gofishing/how-catch-walleye.html'
MN_BASS = 'https://www.dnr.state.mn.us/gofishing/how-catch-largemouth-bass.html'
MN_PIKE = 'https://www.dnr.state.mn.us/gofishing/how-catch-northern-pike.html'
MN_MUSKIE = 'https://www.dnr.state.mn.us/gofishing/how-catch-muskellunge.html'
MN_CATFISH = 'https://www.dnr.state.mn.us/gofishing/how-catch-channel-catfish.html'
MN_SUNFISH = 'https://www.dnr.state.mn.us/gofishing/how-catch-sunfish.html'
NY_BASICS = 'https://extapps.dec.ny.gov/docs/fish_marine_pdf/gsfishing2.pdf'
VA_REGS = 'https://dwr.virginia.gov/wp-content/uploads/media/2026-Freshwater-Fishing-Regulations.pdf'
NJ_BOOK = 'https://www.nj.gov/dep/fgw/pdf/basicfishingbook.pdf'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:.85rem;margin-bottom:1rem}
.fw-field label{display:block;font-weight:600;font-size:.92rem;margin-bottom:.3rem;color:#1b2a1f}
.fw-field select{width:100%;padding:.6rem .7rem;border:1px solid #b8c2a8;border-radius:8px;font-size:1rem;background:#fff;color:#1b2a1f;box-sizing:border-box}
.fw-out{background:#fff;border:1px solid #cad3bc;border-radius:10px;padding:1rem;margin-top:.75rem}
.fw-res-main{font-size:1.12rem;color:#163020;margin-bottom:.35rem}
.fw-res-main span{font-size:.95rem;color:#3d5242;font-weight:500}
.fw-actions{display:flex;flex-wrap:wrap;gap:.65rem;margin-top:.85rem}
.fw-svg-wrap{background:#fff;border:1px solid #d7dccb;border-radius:12px;padding:1rem;margin:1rem 0;overflow-x:auto}
.fw-svg-wrap svg{max-width:100%;height:auto;display:block;margin:0 auto}
.rod-3d-card{margin:1.15rem 0;border-radius:16px;overflow:hidden;border:1px solid #26483b;background:#0c201a;color:#f4f2eb;box-shadow:0 12px 28px rgba(10,28,22,.16)}
.rod-3d-head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;padding:12px 16px;border-bottom:1px solid rgba(255,255,255,.1);font-size:12.5px}
.rod-3d-head b{color:#f0cf82;letter-spacing:.05em;text-transform:uppercase;font-size:11px}
.rod-3d-controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;padding:12px 16px;background:rgba(255,255,255,.04);border-bottom:1px solid rgba(255,255,255,.08)}
.rod-3d-controls label{display:flex;flex-direction:column;gap:4px;font-size:11.5px;font-weight:600;color:#d6e4dc}
.rod-3d-controls select,.rod-3d-controls input[type=range]{width:100%;font-size:13px;border-radius:8px}
.rod-3d-controls select{padding:7px 9px;background:#143027;color:#f4f2eb;border:1px solid rgba(255,255,255,.2)}
.rod-3d-stage{position:relative;width:100%;height:260px;touch-action:none;cursor:grab}
.rod-3d-stage:active{cursor:grabbing}
.rod-3d-stage canvas{display:block;width:100%;height:100%}
.geo-answer-box{background:#eef3e7;border-left:4px solid #173a2f;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#1b2a1f;line-height:1.55}
@media print{.site-header,.site-footer,.field-local-nav,.fw-actions,.rod-3d-card{display:none!important}}
''' + TOOL_HERO_CSS + '''
</style>'''


BEND_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 240" role="img" aria-label="Diagram comparing Extra-Fast, Fast, Moderate, and Slow fishing rod action bend curves along a rod blank">
<rect width="680" height="240" rx="10" fill="#fbfcf8"/>
<text x="20" y="26" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">Rod action = where the blank flexes under load (butt on left, tip on right)</text>
<!-- Reference unbent shaft -->
<line x1="65" y1="62" x2="610" y2="62" stroke="#d5dcc9" stroke-width="2" stroke-dasharray="6 5"/>
<text x="616" y="66" font-family="system-ui,sans-serif" font-size="10.5" fill="#6b7a6e">Unloaded</text>
<!-- Handle grip -->
<rect x="35" y="56" width="55" height="12" rx="4" fill="#3a4a3f"/>
<text x="62" y="84" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#3a4a3f">Handle</text>
<!-- Extra-Fast: bends top 20-25% -->
<path d="M 90 62 L 470 62 Q 555 64 596 112" fill="none" stroke="#1b4d3e" stroke-width="3.5" stroke-linecap="round"/>
<text x="602" y="116" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#1b4d3e">Extra-Fast</text>
<!-- Fast: bends top 25-33% -->
<path d="M 90 62 L 405 62 Q 520 66 572 146" fill="none" stroke="#2c7a5b" stroke-width="3.5" stroke-linecap="round"/>
<text x="578" y="150" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#2c7a5b">Fast (top 1/3)</text>
<!-- Moderate: bends top 50% -->
<path d="M 90 62 L 290 62 Q 455 72 522 184" fill="none" stroke="#b5651d" stroke-width="3.5" stroke-linecap="round"/>
<text x="528" y="188" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#b5651d">Moderate (top 1/2)</text>
<!-- Slow: bends deep toward butt -->
<path d="M 90 62 Q 335 76 445 212" fill="none" stroke="#8b2e2e" stroke-width="3.5" stroke-linecap="round"/>
<text x="451" y="216" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#8b2e2e">Slow (deep full bend)</text>
<!-- Footer summary -->
<text x="20" y="232" font-family="system-ui,sans-serif" font-size="11" fill="#3d5242">Power = lifting force needed to bend the rod (Ultralight to Extra-Heavy). Action = where that bend starts.</text>
</svg></div>'''


def install(pages, root, add):
    faq = [
        ('What is the difference between fishing rod power and rod action?', 'Rod power measures how much force or weight it takes to bend the blank—scaled from Ultralight and Light up to Medium, Heavy, and Extra-Heavy. Rod action describes where along the blank that bend happens under load, from Extra-Fast (tip only) to Fast (upper third), Moderate (upper half), and Slow (deep toward the handle).'),
        ('Where can you read a fishing rod’s power, action, line, and lure rating?', 'Manufacturers print the rod length, power, action, recommended line test (lb), and lure weight range (oz) directly on the blank just above the handle grip. Read these markings before you buy line and lures so that both match the blank.'),
        ('What is the best all-around fishing rod power and action for beginners?', 'A 6-foot-6 to 7-foot Medium power, Fast or Moderate-Fast action spinning rod paired with 6- to 10-pound monofilament covers bass, walleye, panfish, and stocked trout cleanly. For younger or brand-new anglers, NYSDEC recommends choosing a light- to medium-action rod roughly your own height or shorter for easier casting control.'),
        ('When should you pick Fast action instead of Moderate action?', 'Choose Fast or Extra-Fast action for single-hook techniques—jigs, Texas-rigged soft plastics, and bottom rigs—because the stiff lower two-thirds transfers hook-setting force quickly. Choose Moderate action for treble-hook crankbaits, jerkbaits, and topwaters so the deeper flex acts as a shock absorber and prevents hooks from tearing free.'),
        ('What fishing rod power and length do state agencies recommend for trout vs walleye vs pike?', 'Minnesota DNR’s species guides recommend a 4- to 5-foot ultra-light fast-action spinning rod with 4- to 6-pound line for stream trout, a medium-action spinning rod with 6- to 10-pound line for walleye, a 7- to 7.5-foot graphite rod for bass, a roughly 7-foot moderate or medium-heavy rod with 15+ lb braid for northern pike, and a stout 7- to 9-foot rod with 50+ lb braid for muskellunge.'),
        ('What happens if you cast a lure heavier or lighter than your rod’s printed rating?', 'Lures far lighter than the printed minimum will not flex (load) the blank enough to cast smoothly. Lures heavier than the printed maximum overload the tip, kill casting distance, and risk snapping the rod blank during a hard cast or hookset.'),
    ]

    steps = [
        ('Match rod power to your target fish and lure weight', 'Start with the weight of the jigs, rigs, or lures you throw most often—Ultralight/Light for 1/32–1/4 oz panfish and trout baits, Medium for 1/4–5/8 oz walleye and bass baits, and Medium-Heavy to Heavy for heavy cover, pike, catfish, or big swimbaits.'),
        ('Choose rod action based on hook style and cover', 'Pick Fast action for single hooks, bottom contact, and heavy cover; step down to Moderate or Moderate-Fast for treble-hook lures or light line that needs extra shock absorption.'),
        ('Check the blank markings above the handle before spooling line', 'Match your mainline pound-test and lure ounces to the exact specification printed above the reel seat, and verify reel yardage in the Castward line spool calculator.'),
        ('Pick a rod length that fits your casting space', 'Use shorter 5- to 6-foot rods for brushy creeks and kayaks, 6.5- to 7.5-foot rods for general shoreline and boat casting, and 7.5- to 9-foot rods for surf beaches, big catfish, or heavy muskie figure-eights.'),
    ]

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Fishing rod power &amp; action chart</h1>
<p class="tide-lead">Match rod power (Ultralight through Extra-Heavy) and rod action (Slow through Extra-Fast) to your target species, line weight, and lure size. Grounded in species tackle guides from <a href="''' + MN_WALLEYE + '''">Minnesota DNR</a>, <a href="''' + NY_BASICS + '''">NYSDEC</a>, and <a href="''' + VA_REGS + '''">Virginia DWR</a>.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Rod chart sections"><a href="#matcher">Rod matcher</a> · <a href="#power-chart">Power chart</a> · <a href="#action-chart">Action bend guide</a> · <a href="#agency-setups">Agency setups</a> · <a href="#how-to-pick">How to choose</a> · <a href="#rod-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Rod power (Ultralight to Extra-Heavy) measures how much force bends the blank; rod action (Slow to Extra-Fast) shows where it flexes. For all-around freshwater fishing, pair a 6 ft 6 in to 7 ft Medium-power, Fast-action spinning rod with 6–10 lb line per <a href="''' + MN_WALLEYE + '''">Minnesota DNR</a> and <a href="''' + NY_BASICS + '''">NYSDEC</a> guides.</p></aside>

<section id="matcher" class="fw-box" data-rod-tool>
<h2>Interactive fishing rod power &amp; action matcher</h2>
<p class="small">Select the species or technique you are rigging for to see recommended rod power, action, length, line test, and lure weight range. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="rod-target">Target fish or technique</label><select id="rod-target" data-rod-target>
<option value="trout-stream">Stream trout (rainbow, brook, brown)</option>
<option value="panfish">Sunfish, bluegill &amp; crappie</option>
<option value="walleye">Walleye &amp; sauger</option>
<option value="bass-allround" selected>Largemouth &amp; smallmouth bass (all-around)</option>
<option value="bass-crankbait">Crankbaits &amp; treble-hook moving lures</option>
<option value="pike">Northern pike</option>
<option value="catfish">Channel, blue &amp; flathead catfish</option>
<option value="muskie">Muskellunge (muskie)</option>
<option value="inshore">Inshore saltwater (redfish, seatrout, snook)</option>
</select></div>
</div>
<div class="fw-out" data-rod-output aria-live="polite"><p class="small">Default selection: Largemouth &amp; smallmouth bass (all-around) — Medium to Medium-Heavy power, Fast action, 6 ft 6 in to 7 ft 6 in.</p></div>
<div class="rod-3d-card" data-rod-3d>
<div class="rod-3d-head"><b>Interactive 3D Rod-Bend Physics Simulator</b><span data-rod-3d-readout>Med-Heavy · Fast · 8.0 lb pull · Drag to orbit 3D</span></div>
<div class="rod-3d-controls">
<label>Rod power<select data-rod-3d-power><option value="ul">Ultralight (UL)</option><option value="l">Light (L)</option><option value="ml">Medium-Light (ML)</option><option value="m">Medium (M)</option><option value="mh" selected>Medium-Heavy (MH)</option><option value="h">Heavy (H)</option><option value="xh">Extra-Heavy (XH)</option></select></label>
<label>Rod action<select data-rod-3d-action><option value="xf">Extra-Fast (tip 25%)</option><option value="f" selected>Fast (top 1/3)</option><option value="mf">Moderate-Fast</option><option value="m">Moderate (top 1/2)</option><option value="s">Slow (full parabolic)</option></select></label>
<label>Live fish pull (0–25 lb)<input type="range" min="0" max="25" step="0.5" value="8" data-rod-3d-load></label>
</div>
<div class="rod-3d-stage" data-rod-3d-stage aria-label="Interactive 3D fishing rod blank flexing under live load"></div>
</div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-rod-print>Print rod power &amp; action chart</button></div>
<noscript><p class="small">Enable JavaScript to use the interactive selector, or read the complete power and action tables below.</p></noscript>
</section>
''' + tool_hero_figure('fishing-rod-power-action-chart') + '''

<section id="power-chart"><h2>Fishing rod power chart (Ultralight to Extra-Heavy)</h2>
<p>Power is not standardized across every rod brand, so always confirm the exact line-test and lure-weight range printed above your rod’s handle. The chart below shows typical ranges used across freshwater and inshore rods.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Rod power</th><th>Typical line rating</th><th>Typical lure weight</th><th>Typical target species</th></tr></thead><tbody>
<tr><th scope="row">Ultralight (UL)</th><td>2 to 6 lb</td><td>1/64 to 1/8 oz</td><td>Stream trout, bluegill, crappie, creek chubs</td></tr>
<tr><th scope="row">Light (L)</th><td>4 to 8 lb</td><td>1/16 to 1/4 oz</td><td>Panfish, crappie, stocked trout, light river smallmouth</td></tr>
<tr><th scope="row">Medium-Light (ML)</th><td>6 to 10 lb</td><td>1/8 to 3/8 oz</td><td>Walleye jigs, finesse bass rigs, river smallmouth</td></tr>
<tr><th scope="row">Medium (M)</th><td>6 to 14 lb</td><td>1/4 to 5/8 oz</td><td>All-around bass, walleye, inshore seatrout, redfish</td></tr>
<tr><th scope="row">Medium-Heavy (MH)</th><td>10 to 20 lb (or 15–40 lb braid)</td><td>3/8 to 1 oz</td><td>Bass in cover, Texas rigs, northern pike, channel catfish, inshore redfish</td></tr>
<tr><th scope="row">Heavy (H)</th><td>15 to 30 lb (or 30–65 lb braid)</td><td>1/2 to 2+ oz</td><td>Heavy-cover bass, large catfish, salmon, striped bass, jetties</td></tr>
<tr><th scope="row">Extra-Heavy (XH)</th><td>25 to 80 lb braid</td><td>1-1/2 to 6+ oz</td><td>Muskellunge, big flathead/blue catfish, heavy surf &amp; offshore jigs</td></tr>
</tbody></table></div></section>

<section id="action-chart"><h2>Rod action guide: where the blank bends</h2>
''' + BEND_SVG + '''
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Rod action</th><th>Where it bends</th><th>Strengths</th><th>Best techniques</th></tr></thead><tbody>
<tr><th scope="row">Extra-Fast (XF)</th><td>Top 20%–25% near the tip</td><td>Highest bite sensitivity; fastest hookset transfer</td><td>Drop shots, light bottom jigs, deep-water vertical jigging</td></tr>
<tr><th scope="row">Fast (F)</th><td>Upper third of the blank</td><td>Crisp hooksets with balanced casting load</td><td>Soft plastics, Texas rigs, jigs, walleye rigs, single-hook inshore baits</td></tr>
<tr><th scope="row">Moderate-Fast (MF)</th><td>Upper 35%–45% of blank</td><td>Versatile blend of sensitivity and shock absorption</td><td>Spinnerbaits, swimbaits, topwaters, all-around casting</td></tr>
<tr><th scope="row">Moderate (M)</th><td>Upper half of the blank</td><td>Long smooth casts; keeps treble hooks pinned</td><td>Crankbaits, jerkbaits, trolling spoons, light-line live bait</td></tr>
<tr><th scope="row">Slow (S)</th><td>Full parabolic bend toward handle</td><td>Maximum shock cushion for thin lines and soft mouths</td><td>Ultralight trout streams, fiberglass cranking, trolling downriggers</td></tr>
</tbody></table></div></section>

<section id="agency-setups"><h2>State agency species rod &amp; line recommendations</h2>
<p>Published species-specific tackle guidance from state fisheries agencies provides a verified baseline before you buy specialized gear.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Species</th><th>Agency rod &amp; line guidance</th><th>Primary source</th></tr></thead><tbody>
<tr><th scope="row">Stream trout</th><td>Ultra-light, fast-action spinning rod 4 to 5 feet long; light-duty reel with 4- to 6-lb test line.</td><td><a href="''' + MN_TROUT + '''">Minnesota DNR: How to catch trout</a></td></tr>
<tr><th scope="row">Sunfish &amp; bluegill</th><td>Light spinning rod and reel with 4-lb monofilament (or telescopic cane pole) and No. 6 to No. 10 long-shank hooks.</td><td><a href="''' + MN_SUNFISH + '''">Minnesota DNR: How to catch sunfish</a></td></tr>
<tr><th scope="row">Walleye</th><td>Medium-action spinning rod and reel loaded with 6- to 10-lb line (mono, or braided mainline with mono leader).</td><td><a href="''' + MN_WALLEYE + '''">Minnesota DNR: How to catch walleye</a></td></tr>
<tr><th scope="row">Largemouth &amp; smallmouth bass</th><td>6- to 8-foot rod (7 to 7.5 ft sweet spot) in sensitive graphite for accuracy and solid hooksets; VA DWR notes 4–8 lb line for river smallmouth.</td><td><a href="''' + MN_BASS + '''">Minnesota DNR: Bass</a> · <a href="''' + VA_REGS + '''">Virginia DWR 2026 PDF</a></td></tr>
<tr><th scope="row">Northern pike</th><td>Roughly 7-foot moderate or medium-heavy rod, spin-casting or baitcasting reel, at least 15-lb braid, and a 12-inch steel or fluorocarbon bite leader.</td><td><a href="''' + MN_PIKE + '''">Minnesota DNR: Northern pike</a></td></tr>
<tr><th scope="row">Channel &amp; flathead catfish</th><td>7-foot or slightly longer rod (sensitive tip plus backbone); VA DWR says to use heavy tackle with cut bait or peeler crabs for blue catfish.</td><td><a href="''' + MN_CATFISH + '''">Minnesota DNR: Catfish</a> · <a href="''' + VA_REGS + '''">Virginia DWR 2026 PDF</a></td></tr>
<tr><th scope="row">Muskellunge</th><td>Stout 7- to 9-foot rod paired with a baitcasting reel and heavy braided line of 50-lb test or more.</td><td><a href="''' + MN_MUSKIE + '''">Minnesota DNR: Muskellunge</a></td></tr>
</tbody></table></div></section>

<section id="how-to-pick"><h2>How to pick the right fishing rod in 4 steps</h2>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Pair your rod with exact reel yardage in the <a href="/tools/fishing-line-spool-calculator/">fishing line spool calculator</a>, match weights in our <a href="/tools/fishing-sinker-weight-chart/">sinker weight chart</a>, select hooks on the <a href="/tools/fishing-hook-size-chart/">fishing hook size chart</a>, or compare fly tackle in the <a href="/tools/fly-line-weight-chart/">fly line weight chart</a>.</p></section>

<section id="rod-faq"><h2>Fishing rod power &amp; action questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (6)</summary><ul class="field-sources">
<li><a href="''' + MN_TROUT + '''">Minnesota DNR: How to catch trout, sunfish, walleye, bass, pike, catfish &amp; muskellunge</a></li>
<li><a href="''' + MN_WALLEYE + '''">Minnesota DNR: How to catch walleye (medium-action rod &amp; 6–10 lb line)</a></li>
<li><a href="''' + MN_PIKE + '''">Minnesota DNR: How to catch northern pike (7 ft moderate/medium-heavy rod &amp; 15+ lb braid)</a></li>
<li><a href="''' + NY_BASICS + '''">NYSDEC: Beginners’ Guide to Freshwater Fishing — Basic Tackle &amp; Equipment (PDF)</a></li>
<li><a href="''' + VA_REGS + '''">Virginia Department of Wildlife Resources: 2026 Freshwater Fishing Regulations (PDF)</a></li>
<li><a href="''' + NJ_BOOK + '''">New Jersey DEP Fish &amp; Wildlife: Basic Fishing Booklet (PDF)</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Rod power labels vary slightly by manufacturer; always follow the line and lure weights printed on your rod blank.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Fishing Rod Power & Action Chart',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive fishing rod power and action selector with bend-curve diagram, line and lure weight ranges, and state fisheries agency setups.'
            },
            {
                '@type': 'Article',
                'headline': 'Fishing Rod Power & Action Chart: Match Rod, Line & Lures',
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'citation': [MN_TROUT, MN_WALLEYE, MN_PIKE, NY_BASICS, VA_REGS, NJ_BOOK]
            },
            {
                '@type': 'WebPage',
                'name': 'Fishing rod power & action chart: rod & line matcher',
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
        'Fishing Rod Power & Action Chart: Rod & Line Matcher',
        'Interactive fishing rod power and action chart: compare Ultralight to Heavy power, Fast vs Moderate bend curves, lure weights, and state agency setups.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fishing-rod.js') + '" defer></script>'
        '<script src="' + asset(root, 'rod-bend-3d.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
