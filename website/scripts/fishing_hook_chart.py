"""Fishing hook size chart & circle hook selector backed by ASMFC, Florida FWC, Virginia VMRC, NOAA HMS, and NJDEP."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/fishing-hook-size-chart/'
REVIEWED = '2026-12-15'

ASMFC_URL = 'https://asmfc.org/species/atlantic-striped-bass/'
FWC_URL = 'https://myfwc.com/fishing/saltwater/recreational/gear-rules/'
VMRC_URL = 'https://webapps.mrc.virginia.gov/public/reports/swrecfishingrules.php'
NOAA_URL = 'https://www.fisheries.noaa.gov/atlantic-highly-migratory-species/atlantic-highly-migratory-species-tournaments'
NJ_URL = 'https://www.nj.gov/dep/fgw/pdf/basicfishingbook.pdf'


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
.geo-answer-box{background:#eef3e7;border-left:4px solid #173a2f;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#1b2a1f;line-height:1.55}
@media print{.site-header,.site-footer,.field-local-nav,.fw-actions{display:none!important}}
''' + TOOL_HERO_CSS + '''
</style>'''


HOOK_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 245" role="img" aria-label="Diagram comparing J-hook anatomy and non-offset inline circle hook point angle">
<rect width="680" height="245" rx="10" fill="#fbfcf8"/>
<text x="20" y="26" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">Hook anatomy &amp; why non-offset (inline) circle hooks catch the corner of the jaw</text>
<!-- Left: J-hook anatomy -->
<text x="150" y="52" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1f5a7a">Standard J-Hook Anatomy</text>
<circle cx="110" cy="72" r="7" fill="none" stroke="#1b2a1f" stroke-width="3.5"/>
<path d="M110 79 L110 175 C110 212, 185 212, 185 170 L185 130" fill="none" stroke="#1b2a1f" stroke-width="4" stroke-linecap="round"/>
<path d="M185 130 L175 144" fill="none" stroke="#1b2a1f" stroke-width="3" stroke-linecap="round"/>
<line x1="115" y1="168" x2="180" y2="168" stroke="#b34700" stroke-width="1.5" stroke-dasharray="4 3"/>
<text x="148" y="162" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#b34700">Gap</text>
<text x="95" y="76" text-anchor="end" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">Eye</text>
<text x="98" y="132" text-anchor="end" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">Shank</text>
<text x="196" y="133" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">Point &amp; barb</text>
<text x="196" y="150" font-family="system-ui,sans-serif" font-size="10.5" fill="#4d5d50">(parallel to shank)</text>
<text x="148" y="226" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">Bend</text>
<!-- Divider -->
<line x1="330" y1="45" x2="330" y2="230" stroke="#d7dccb" stroke-width="1.5"/>
<!-- Right: Inline Circle Hook -->
<text x="505" y="52" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b4d3e">Non-Offset (Inline) Circle Hook</text>
<circle cx="435" cy="72" r="7" fill="none" stroke="#1b4d3e" stroke-width="3.5"/>
<path d="M435 79 L435 162 C435 212, 520 212, 520 154 C520 124, 495 118, 474 128" fill="none" stroke="#1b4d3e" stroke-width="4" stroke-linecap="round"/>
<path d="M474 128 L488 135" fill="none" stroke="#1b4d3e" stroke-width="2.5" stroke-linecap="round"/>
<text x="530" y="128" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#1b4d3e">Point turned 90°</text>
<text x="530" y="143" font-family="system-ui,sans-serif" font-size="11" fill="#2c3e30">toward shank</text>
<text x="530" y="170" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#1b4d3e">Inline = 0° offset</text>
<text x="530" y="185" font-family="system-ui,sans-serif" font-size="10.5" fill="#2c3e30">Point &amp; shank lie flat</text>
<text x="530" y="199" font-family="system-ui,sans-serif" font-size="10.5" fill="#2c3e30">in one plane (mandatory</text>
<text x="530" y="213" font-family="system-ui,sans-serif" font-size="10.5" fill="#2c3e30">in ASMFC, FWC &amp; HMS)</text>
</svg></div>'''


def install(pages, root, add):
    faq = [
        ('How does the fishing hook size numbering system work?', 'Hook sizes run in two opposite directions around size #1. For plain numbers (#16 up to #1), larger numbers mean smaller hooks (#16 is tiny; #2 is much bigger than #12). Once you pass #1, sizes switch to aught notation (1/0 up to 10/0+), where larger numbers mean bigger hooks (5/0 is much bigger than 1/0).'),
        ('What is the difference between an inline (non-offset) circle hook and an offset circle hook?', 'On a non-offset (inline) circle hook, the point and the shank sit in the same flat plane when laid on a table, with the point turned inward at roughly 90 degrees toward the shank. An offset hook bends the point sideways out of that plane, which increases deep gut-hooking and fails legal circle-hook mandates in striped bass, reef fish, and Atlantic HMS fisheries.'),
        ('Where are non-offset circle hooks legally required in U.S. saltwater fishing?', 'ASMFC Addendum VI mandates circle hooks when fishing with bait for Atlantic striped bass (implemented by states such as Virginia under 4 VAC 20-252-50 requiring non-offset, corrodible, non-stainless circle hooks). Florida FWC requires non-stainless, non-offset circle hooks with natural bait for reef fish in Gulf state waters and Atlantic waters north of 28°N, and NOAA Fisheries mandates non-offset circle hooks for natural-bait HMS billfish tournaments and for recreational shark fishing under an HMS shark endorsement, except with flies or artificial lures.'),
        ('How do you set a circle hook without pulling it out of the fish’s mouth?', 'Do not jerk the rod hard like a J-hook. Simply point the rod toward the fish, reel steadily until the line comes tight, and lift smoothly—the inward-turned point slides out of the throat and rotates into the corner of the jaw.'),
        ('What hook size is best for largemouth bass, bluegill, and catfish?', 'As general angler reference ranges: use #10 to #6 light-wire hooks for bluegill and crappie, 1/0 to 3/0 inline circle hooks for live-bait bass (or 2/0 to 5/0 EWG for soft plastics), and 1/0–3/0 circle hooks for channel catfish stepping up to 5/0–8/0 for big blue or flathead catfish.'),
        ('Are hook sizes identical in millimeters across every hook manufacturer?', 'No. There is no single global millimeter standard across hook makers—wire gauge, shank length, and gap vary between brands and patterns (such as Aberdeen vs Octopus vs EWG). Always match the hook gap to your bait size so the hook point stays exposed.'),
    ]

    steps = [
        ('Check whether your water mandates non-offset circle or barbless hooks', 'Verify state and federal gear rules first—striped bass bait fishing, Florida reef fish, Atlantic HMS billfish/sharks, and many trout rivers enforce strict hook-type rules.'),
        ('Match the hook gap to your bait and the fish’s mouth', 'Leave enough open gap between the point and shank so the point stays completely clear of the bait chunk or plastic.'),
        ('Tie a knot that lets the hook align cleanly', 'Use a Palomar, Improved Clinch, or Uni knot for braided or mono leaders (or a snell knot on straight-eye circle hooks).'),
        ('Apply steady reeling pressure instead of a sharp jerk on circle hooks', 'Reel down until the rod loads steadily so the curved point slides to the corner of the jaw for higher catch-and-release survival.'),
    ]

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Fishing hook size chart &amp; circle hook selector</h1>
<p class="tide-lead">Match hook size (#16 through 10/0) and hook style to your target fish and bait, and check mandatory U.S. non-offset circle-hook regulations from <a href="''' + ASMFC_URL + '''">ASMFC</a>, <a href="''' + FWC_URL + '''">Florida FWC</a>, <a href="''' + VMRC_URL + '''">Virginia VMRC</a>, and <a href="''' + NOAA_URL + '''">NOAA Fisheries</a>.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Hook chart sections"><a href="#selector">Hook selector</a> · <a href="#size-chart">Size chart (#16–10/0)</a> · <a href="#circle-rules">Circle-hook laws</a> · <a href="#anatomy">Anatomy &amp; steps</a> · <a href="#hook-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Fishing hook sizes grow from #16 down to #1, then continue larger from 1/0 through 10/0+. Use #10–#6 for panfish, 1/0–4/0 for bass or inshore bait, and mandatory non-offset circle hooks where required by <a href="''' + ASMFC_URL + '''">ASMFC</a>, <a href="''' + FWC_URL + '''">Florida FWC</a>, and <a href="''' + NOAA_URL + '''">NOAA Fisheries</a>.</p></aside>

<section id="selector" class="fw-box" data-hook-tool>
<h2>Interactive fishing hook size selector</h2>
<p class="small">Choose your target fish and whether you are using natural bait or artificial lures. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="hk-fish">Target fish group</label><select id="hk-fish" data-hook-fish>
<option value="panfish">Panfish (bluegill, crappie, sunfish)</option>
<option value="trout">Trout (rainbow, brown, brook, cutthroat)</option>
<option value="walleye">Walleye &amp; yellow perch</option>
<option value="bass" selected>Largemouth &amp; smallmouth bass</option>
<option value="catfish">Catfish (channel, blue, flathead)</option>
<option value="inshore">Inshore saltwater (striped bass, red drum, snook)</option>
<option value="reef">Reef fish (snapper, grouper, triggerfish)</option>
<option value="offshore">Offshore pelagics (mahi, tuna, billfish, sharks)</option>
</select></div>
<div class="fw-field"><label for="hk-bait">Bait or lure type</label><select id="hk-bait" data-hook-bait>
<option value="natural">Live or cut natural bait</option>
<option value="lure">Artificial lures, soft plastics, or flies</option>
</select></div>
</div>
<div class="fw-out" data-hook-output aria-live="polite"><p class="small">Example loaded: Largemouth &amp; smallmouth bass with live bait — 1/0 to 3/0 inline circle hook.</p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-hook-print>Print pocket hook size chart</button></div>
<noscript><p class="small">Enable JavaScript for the interactive selector, or use the complete #16–10/0 chart below.</p></noscript>
</section>
''' + tool_hero_figure('fishing-hook-size-chart') + '''

<section id="size-chart"><h2>Fishing hook size chart (#16 to 10/0)</h2>
<p>Hook numbers get <strong>larger as the number drops from #16 down to #1</strong>, then continue getting <strong>larger as the aught number rises from 1/0 to 10/0</strong>. Exact millimeter dimensions vary slightly by manufacturer and pattern (Aberdeen, Octopus, Circle, or EWG), so use the gap ranges below as practical tackle-box references.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Hook size</th><th>Typical gap (approx.)</th><th>Common baits / presentations</th><th>Typical target fish</th></tr></thead><tbody>
<tr><th scope="row">#16 – #12</th><td>3 – 4.5 mm</td><td>Small dry flies, midges, nymphs, salmon eggs</td><td>Stream trout, small panfish</td></tr>
<tr><th scope="row">#10 – #8</th><td>4.5 – 6 mm</td><td>Waxworms, small redworms, crickets, micro jigs</td><td>Bluegill, sunfish, crappie, stocked trout</td></tr>
<tr><th scope="row">#6 – #4</th><td>6 – 8 mm</td><td>Nightcrawlers, leeches, small minnows, dough bait</td><td>Crappie, yellow perch, walleye, trout</td></tr>
<tr><th scope="row">#2 – #1</th><td>8.5 – 10 mm</td><td>Large minnows, crawlers, live shrimp, small rigs</td><td>Walleye, smallmouth bass, speckled trout</td></tr>
<tr><th scope="row">1/0 – 2/0</th><td>10 – 13 mm</td><td>Finesse plastics, live shiners, small shrimp, cut bait</td><td>Largemouth bass, channel catfish, inshore flounder</td></tr>
<tr><th scope="row">3/0 – 4/0</th><td>13 – 17 mm</td><td>Texas-rig worms, crabs, finger mullet, medium cut bait</td><td>Largemouth bass, red drum, snook, smaller snapper</td></tr>
<tr><th scope="row">5/0 – 6/0</th><td>18 – 22 mm</td><td>Large cut bunker, live pilchards, whole squid, swimbaits</td><td>Striped bass, blue catfish, red snapper, mahi-mahi</td></tr>
<tr><th scope="row">7/0 – 8/0</th><td>22 – 26 mm</td><td>Whole live baitfish, large cut bait, deep-drop rigs</td><td>Trophy striped bass, grouper, flathead catfish, tuna</td></tr>
<tr><th scope="row">9/0 – 10/0</th><td>27 – 32+ mm</td><td>Rigged ballyhoo, big live baits, heavy offshore baits</td><td>Billfish, large coastal sharks, giant tuna</td></tr>
</tbody></table></div></section>

<section id="circle-rules"><h2>Mandatory U.S. circle-hook regulations (primary agency rules)</h2>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Jurisdiction / fishery</th><th>Hook requirement</th><th>When it applies</th><th>Official source</th></tr></thead><tbody>
<tr><th scope="row">Atlantic Striped Bass (coastwide)</th><td>Inline (non-offset) circle hooks</td><td>Recreational anglers fishing with natural/organic bait (Addendum VI)</td><td><a href="''' + ASMFC_URL + '''">ASMFC</a></td></tr>
<tr><th scope="row">Virginia Marine Waters — Striped Bass</th><td>Non-offset, corrodible, non-stainless steel circle hooks</td><td>Recreational striped bass fishing with live or chunk bait (4 VAC 20-252-50 B)</td><td><a href="''' + VMRC_URL + '''">Virginia VMRC</a></td></tr>
<tr><th scope="row">Florida Gulf State Waters &amp; Atlantic North of 28°N — Reef Fish</th><td>Non-stainless, non-offset circle hooks + dehooking device + rigged descending device or venting tool</td><td>Fishing for reef fish (snappers, groupers, amberjacks, triggerfish, sea bass, hogfish) from a vessel with natural bait</td><td><a href="''' + FWC_URL + '''">Florida FWC</a></td></tr>
<tr><th scope="row">Florida Gulf Federal Waters &amp; Atlantic South of 28°N — Reef Fish</th><td>Gulf federal: non-stainless circle hooks; Atlantic south of 28°N: non-stainless hooks (plus dehooking &amp; venting/descending gear)</td><td>Vessel reef-fish harvest with natural bait</td><td><a href="''' + FWC_URL + '''">Florida FWC</a></td></tr>
<tr><th scope="row">NOAA Atlantic HMS — Billfish &amp; Sharks</th><td>Non-offset circle hooks (non-stainless required for recreational sharks)</td><td>Registered Atlantic HMS billfish tournaments with natural bait; recreational shark endorsement fishing, except with flies or artificial lures</td><td><a href="''' + NOAA_URL + '''">NOAA Fisheries HMS</a></td></tr>
</tbody></table></div></section>

<section id="anatomy"><h2>Hook anatomy &amp; how to fish a circle hook</h2>
''' + HOOK_SVG + '''
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Pair the right hook with a strong knot in our <a href="/tools/fishing-knots/">interactive fishing knots guide</a>, size your mainline with the <a href="/tools/fishing-line-spool-calculator/">fishing line spool calculator</a>, estimate catch-and-release weight with the <a href="/tools/fish-weight-calculator/">fish weight calculator</a>, or check state rules on our <a href="/fishing-licenses/">50-state fishing licence hub</a>.</p></section>

<section id="hook-faq"><h2>Fishing hook size &amp; circle-hook questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (5)</summary><ul class="field-sources">
<li><a href="''' + ASMFC_URL + '''">Atlantic States Marine Fisheries Commission (ASMFC): Atlantic Striped Bass</a></li>
<li><a href="''' + VMRC_URL + '''">Virginia Marine Resources Commission (VMRC): Recreational Fishing Regulations for Marine Waters</a></li>
<li><a href="''' + FWC_URL + '''">Florida Fish and Wildlife Conservation Commission (FWC): Reef Fish Gear Rules</a></li>
<li><a href="''' + NOAA_URL + '''">NOAA Fisheries: Atlantic Highly Migratory Species (HMS)</a></li>
<li><a href="''' + NJ_URL + '''">New Jersey DEP Fish &amp; Wildlife: Basic Fishing Booklet (PDF)</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Confirm current local gear restrictions before fishing.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Fishing Hook Size Chart & Selector',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive fishing hook size selector (#16 to 10/0), anatomy diagram, and mandatory ASMFC, FWC, VMRC, and NOAA circle-hook rules.'
            },
            {
                '@type': 'Article',
                'headline': 'Fishing hook size chart & circle hook selector',
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'citation': [ASMFC_URL, VMRC_URL, FWC_URL, NOAA_URL, NJ_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'Fishing hook size chart: species selector & circle hooks',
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
        'Fishing Hook Size Chart: Species Selector & Circle Hooks',
        'Interactive fishing hook size chart (#16 to 10/0) with species and bait selector, hook anatomy diagram, and NOAA, ASMFC, FWC and VMRC circle-hook rules.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fishing-hooks.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
