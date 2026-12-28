"""Interactive fishing rigs chart, selector, and terminal-tackle diagram guide."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/fishing-rigs-chart/'
REVIEWED = '2026-12-15'

TPWD_GUIDE_PDF = 'https://tpwd.texas.gov/publications/pwdpubs/media/pwd_bk_k0700_0639d.pdf'
TPWD_LEARN_URL = 'https://tpwd.texas.gov/education/angler-education/learn-to-fish'
NYSDEC_LEARN_URL = 'https://dec.ny.gov/things-to-do/freshwater-fishing/learn-to-fish'
MNDNR_LEARN_URL = 'https://www.dnr.state.mn.us/gofishing/index.html'
FWC_TIPS_URL = 'https://myfwc.com/fishing/freshwater/fishing-tips/'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:.85rem;margin-bottom:1rem}
.fw-field label{display:block;font-weight:600;font-size:.92rem;margin-bottom:.3rem;color:#1b2a1f}
.fw-field select{width:100%;padding:.6rem .7rem;border:1px solid #b8c2a8;border-radius:8px;font-size:1rem;background:#fff;color:#1b2a1f;box-sizing:border-box}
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


RIGS_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 250" role="img" aria-label="Diagram comparing four essential fishing rig layouts: Texas rig, Carolina rig, Drop shot rig, and Slip bobber rig">
<rect width="680" height="250" rx="10" fill="#fbfcf8"/>
<text x="20" y="25" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">4 Core Fishing Rig Layouts (Line, Weight &amp; Hook Order)</text>
<!-- Panel 1: Texas Rig -->
<rect x="16" y="40" width="154" height="194" rx="8" fill="#f2f6ee" stroke="#cad3bc"/>
<text x="93" y="60" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b4d3e">1. Texas Rig</text>
<line x1="93" y1="70" x2="93" y2="152" stroke="#1b2a1f" stroke-width="2"/>
<polygon points="93,95 85,113 101,113" fill="#4f6454"/>
<circle cx="93" cy="118" r="3.5" fill="#b5651d"/>
<path d="M93 132 L93 166 C93 176 107 176 107 166 L107 156" fill="none" stroke="#1b2a1f" stroke-width="2.2"/>
<text x="93" y="196" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" fill="#3d5242">Bullet weight + bead</text>
<text x="93" y="211" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" fill="#3d5242">+ weedless EWG hook</text>
<text x="93" y="226" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.5" fill="#1b4d3e">Heavy cover &amp; weeds</text>
<!-- Panel 2: Carolina Rig -->
<rect x="180" y="40" width="154" height="194" rx="8" fill="#f2f6ee" stroke="#cad3bc"/>
<text x="257" y="60" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b4d3e">2. Carolina Rig</text>
<line x1="257" y1="70" x2="257" y2="162" stroke="#1b2a1f" stroke-width="2"/>
<ellipse cx="257" cy="96" rx="8" ry="11" fill="#4f6454"/>
<circle cx="257" cy="112" r="3.5" fill="#b5651d"/>
<rect x="253" y="121" width="8" height="12" rx="3" fill="#1b4d3e"/>
<line x1="257" y1="133" x2="257" y2="162" stroke="#2e6f5b" stroke-width="1.8" stroke-dasharray="3,2"/>
<path d="M257 162 L257 174 C257 182 269 182 269 174 L269 167" fill="none" stroke="#1b2a1f" stroke-width="2.2"/>
<text x="257" y="196" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" fill="#3d5242">Egg sinker + swivel</text>
<text x="257" y="211" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" fill="#3d5242">+ 18–36 in leader</text>
<text x="257" y="226" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.5" fill="#1b4d3e">Deep flats &amp; points</text>
<!-- Panel 3: Drop Shot Rig -->
<rect x="344" y="40" width="154" height="194" rx="8" fill="#f2f6ee" stroke="#cad3bc"/>
<text x="421" y="60" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b4d3e">3. Drop Shot Rig</text>
<line x1="421" y1="70" x2="421" y2="165" stroke="#1b2a1f" stroke-width="2"/>
<path d="M421 114 L437 114 C444 114 444 103 436 103" fill="none" stroke="#1b2a1f" stroke-width="2.2"/>
<circle cx="421" cy="114" r="2.8" fill="#b5651d"/>
<rect x="415" y="160" width="12" height="18" rx="4" fill="#4f6454"/>
<text x="421" y="196" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" fill="#3d5242">Hook tied ABOVE</text>
<text x="421" y="211" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" fill="#3d5242">bottom drop weight</text>
<text x="421" y="226" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.5" fill="#1b4d3e">Clear-water finesse</text>
<!-- Panel 4: Slip Bobber Rig -->
<rect x="508" y="40" width="156" height="194" rx="8" fill="#f2f6ee" stroke="#cad3bc"/>
<text x="586" y="60" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b4d3e">4. Slip Bobber Rig</text>
<line x1="586" y1="70" x2="586" y2="168" stroke="#1b2a1f" stroke-width="2"/>
<rect x="580" y="79" width="12" height="4" rx="2" fill="#8b1e1e"/>
<circle cx="586" cy="88" r="3" fill="#b5651d"/>
<ellipse cx="586" cy="108" rx="8" ry="15" fill="#d96b27" stroke="#1b2a1f" stroke-width="1.3"/>
<circle cx="586" cy="144" r="4.5" fill="#4f6454"/>
<path d="M586 158 L586 170 C586 178 598 178 598 170 L598 164" fill="none" stroke="#1b2a1f" stroke-width="2.2"/>
<text x="586" y="196" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" fill="#3d5242">Stop + bead + float</text>
<text x="586" y="211" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" fill="#3d5242">+ split shot + hook</text>
<text x="586" y="226" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.5" fill="#1b4d3e">Deep exact-depth bait</text>
</svg></div>'''


RIGS = [
    {
        'id': 'bobber-split-shot',
        'name': 'Basic Bobber & Split-Shot Rig',
        'water': 'Freshwater',
        'situation': 'beginner',
        'depth': 'Shallow (1–6 ft)',
        'components': 'Clip-on float, removable split shot placed ~4 inches above the hook (TPWD Basic Fishing Guide), size 6–8 bait hook.',
        'knots': 'Improved Clinch or Palomar knot at the hook eye.',
        'species': [('Bluegill', '/species/bluegill/'), ('Yellow perch', '/species/yellow-perch/'), ('Rainbow trout', '/species/rainbow-trout/')],
        'why': 'Simple, low-tangle presentation for bank and dock anglers using worms, crickets, or small minnows.'
    },
    {
        'id': 'slip-bobber',
        'name': 'Slip Bobber Rig',
        'water': 'Freshwater',
        'situation': 'suspended',
        'depth': 'Mid to Deep (6–25+ ft)',
        'components': 'Bobber stop knot on main line, small bead, sliding slip float, split shot or small egg sinker, single hook or 1/16–1/8 oz jig.',
        'knots': 'Palomar or Improved Clinch knot at the hook or jig.',
        'species': [('Walleye', '/species/walleye/'), ('Black crappie', '/species/black-crappie/'), ('White crappie', '/species/white-crappie/')],
        'why': 'Line slides freely through the float so you can cast smoothly and suspend bait deeper than your rod length.'
    },
    {
        'id': 'texas-rig',
        'name': 'Texas Rig (Weedless Soft Plastic)',
        'water': 'Freshwater',
        'situation': 'cover',
        'depth': 'Shallow to Mid (1–18 ft)',
        'components': 'Sliding bullet sinker (pointed nose toward rod), optional glass bead, offset or EWG worm hook (2/0–4/0) rigged weedless in a soft plastic.',
        'knots': 'Palomar or Uni knot directly to the EWG hook.',
        'species': [('Largemouth bass', '/species/largemouth-bass/'), ('Spotted bass', '/species/spotted-bass/'), ('Smallmouth bass', '/species/smallmouth-bass/')],
        'why': 'Burying or skin-hooking the point inside the plastic lets the bait glide cleanly through grass, lily pads, and timber.'
    },
    {
        'id': 'carolina-rig',
        'name': 'Carolina Rig',
        'water': 'Freshwater & Inshore',
        'situation': 'bottom',
        'depth': 'Mid to Deep (8–30 ft)',
        'components': 'Sliding egg or barrel sinker (1/2–1 oz), bead, barrel swivel, 18–36 inch fluorocarbon or mono leader, offset worm hook or live-bait hook.',
        'knots': 'Palomar or Uni knot on both swivel eyes and hook.',
        'species': [('Largemouth bass', '/species/largemouth-bass/'), ('Red drum', '/species/red-drum/'), ('Southern flounder', '/species/southern-flounder/')],
        'why': 'Heavy sliding weight keeps bottom contact across broad flats and points while the unweighted leader lets the bait drift naturally.'
    },
    {
        'id': 'drop-shot',
        'name': 'Drop Shot Rig',
        'water': 'Freshwater',
        'situation': 'finesse',
        'depth': 'Mid to Deep (8–45 ft)',
        'components': 'Drop-shot or nose hook tied above the sinker using a Palomar knot with a long tag end passed back down through the hook eye, drop-shot sinker clipped to the bottom tag.',
        'knots': 'Palomar knot (pass tag back through top of eye so hook stands horizontal).',
        'species': [('Smallmouth bass', '/species/smallmouth-bass/'), ('Largemouth bass', '/species/largemouth-bass/'), ('Walleye', '/species/walleye/')],
        'why': 'Suspends a small soft plastic cleanly above rock or silt in clear, pressured water while the weight stays planted on bottom.'
    },
    {
        'id': 'fish-finder',
        'name': 'Fish Finder (Sliding Sinker) Rig',
        'water': 'Saltwater & Big Rivers',
        'situation': 'current',
        'depth': 'Surf, Inlet & River Bottom',
        'components': 'Plastic or wire sinker slide with pyramid or bank sinker on main line, bead, barrel swivel, 18–36 inch leader, inline non-offset circle hook.',
        'knots': 'Uni or Palomar knot at swivel; Snell or Uni knot at circle hook.',
        'species': [('Striped bass', '/species/striped-bass/'), ('Blue catfish', '/species/blue-catfish/'), ('Channel catfish', '/species/channel-catfish/')],
        'why': 'Lets fish pick up cut or live bait and swim off with minimal resistance while holding a heavy sinker in surf or tailwater current.'
    },
    {
        'id': 'hi-lo-rig',
        'name': 'Hi-Lo (Double-Dropper) Bottom Rig',
        'water': 'Saltwater & Great Lakes',
        'situation': 'bottom',
        'depth': 'Pier, Wreck & Deep Basin',
        'components': 'Heavy mono/fluorocarbon leader with two dropper loops spaced apart, inline circle or baitholder hooks, bank or pyramid sinker looped at the bottom.',
        'knots': 'Dropper Loop for hook arms; Surgeon’s Loop at the bottom sinker.',
        'species': [('Black sea bass', '/species/black-seabass/'), ('Yellow perch', '/species/yellow-perch/'), ('Tautog', '/species/tautog/')],
        'why': 'Presents two baits cleanly off bottom structure without twisting in current (verify local hook-count and barbless rules first).'
    },
    {
        'id': 'popping-cork',
        'name': 'Popping Cork Inshore Rig',
        'water': 'Saltwater Inshore',
        'situation': 'suspended',
        'depth': 'Shallow Flats (2–6 ft)',
        'components': 'Weighted cupped popping cork with wire stem and brass beads, 18–30 inch fluorocarbon leader (15–20 lb), 1/8–1/4 oz jig head or live-bait circle hook.',
        'knots': 'Uni or Loop knot at jig head; Improved Clinch or Uni at cork swivels.',
        'species': [('Spotted seatrout', '/species/spotted-seatrout/'), ('Red drum', '/species/red-drum/'), ('Common snook', '/species/common-snook/')],
        'why': 'Short rod pops create surface sound and splash over grass flats while keeping shrimp or soft plastics suspended above snags.'
    },
]


def install(pages, root, add):
    faq = [
        ('What is the main difference between a Texas rig and a Carolina rig?', 'On a Texas rig, the bullet weight sits directly above the hook with no leader, making it compact and weedless for thick cover. On a Carolina rig, an egg sinker slides above a barrel swivel followed by an 18-to-36-inch leader so the bait trails freely behind the weight across open bottom.'),
        ('How far above the hook should a split shot sit on a basic bobber rig?', 'The Texas Parks and Wildlife Department Basic Fishing Guide recommends placing your split-shot sinker approximately 4 inches above the hook on a basic live-bait rig so the bait looks natural to fish.'),
        ('When should I use a slip bobber instead of a clip-on bobber?', 'Use a slip bobber whenever you want to fish deeper than your rod length or cast cleanly in wind. Because the line slides through the float until it hits the bobber stop, you can cast with the bait close to the rod tip and still suspend bait 10 to 25 feet down.'),
        ('Why does a drop shot rig tie the hook above the weight?', 'Tying the hook above the bottom sinker lets the weight rest on rock, sand, or silt while your soft plastic hovers cleanly in the strike zone and moves with subtle rod-tip shakes.'),
        ('What hook style works best on a fish finder rig with live or cut bait?', 'Inline non-offset circle hooks work cleanly with sliding fish finder rigs because steady rod pressure slides the hook into the corner of the jaw, reducing deep gut-hooking. Some fisheries require circle hooks with natural bait, so check the local rules.'),
        ('Are lead sinkers legal on every lake and river?', 'No. Some states restrict small lead sinkers and jigs to protect loons and waterfowl. TPWD recommends using lead-free sinkers when possible; check local rules on Castward’s sinker weight and lead-law guide.'),
    ]

    steps = [
        ('Match the rig to bottom cover and water depth', 'Choose weedless Texas rigs for brush and grass, Carolina or fish finder rigs for open bottom and current, drop shots for clear deep finesse, and bobber or popping-cork rigs to suspend bait at a fixed depth.'),
        ('Check state tackle rules before tying on', 'Confirm single-hook, barbless, circle-hook, multi-hook dropper, and lead-free sinker rules for your target water before rigging.'),
        ('Select weight size for current and depth', 'Use just enough sinker weight to hold bottom or keep your float upright without dragging unnaturally; check exact weights on Castward’s sinker chart.'),
        ('Tie clean, lubricated knots and test every connection', 'Wet monofilament or fluorocarbon before cinching Palomar, Uni, or Dropper Loop knots, then tug firmly before your first cast.'),
    ]

    table_rows = []
    select_opts = []
    for r in RIGS:
        sp_html = ', '.join(f'<a href="{u}">{E(n)}</a>' for n, u in r['species'])
        table_rows.append(
            f'<tr><th scope="row">{E(r["name"])}</th><td>{E(r["water"])}</td><td>{E(r["depth"])}</td>'
            f'<td>{E(r["components"])}</td><td>{sp_html}</td></tr>'
        )
        select_opts.append(f'<option value="{E(r["id"])}">{E(r["name"])} ({E(r["water"])})</option>')

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Fishing rigs chart &amp; interactive rig selector</h1>
<p class="tide-lead">Compare 8 essential freshwater and saltwater fishing rigs—Texas, Carolina, Drop Shot, Slip Bobber, Basic Bobber, Fish Finder, Hi-Lo, and Popping Cork—with line-order diagrams, knot pairings, and tackle basics from <a href="''' + TPWD_LEARN_URL + '''">TPWD</a>, plus learn-to-fish pages from <a href="''' + NYSDEC_LEARN_URL + '''">NYSDEC</a> and <a href="''' + MNDNR_LEARN_URL + '''">Minnesota DNR</a>.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Fishing rigs sections"><a href="#rig-selector">Rig selector</a> · <a href="#rig-diagrams">4-rig diagram</a> · <a href="#rig-table">Complete 8-rig chart</a> · <a href="#how-to-rig">How to pick a rig</a> · <a href="#rig-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Match your fishing rig to cover and depth: Texas rigs slide weedlessly through brush, Carolina and Fish Finder rigs hold open bottom or current, Drop Shots suspend finesse plastics off rock, and <a href="''' + TPWD_GUIDE_PDF + '''">TPWD</a> places split shot roughly 4 inches above bobber-rig hooks.</p></aside>

<section id="rig-selector" class="fw-box" data-rigs-tool>
<h2>Interactive fishing rig selector</h2>
<p class="small">Filter by water situation or pick a rig directly to see exact terminal-tackle order, recommended knots, and matching target species. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="rig-sit">Fishing situation</label><select id="rig-sit" data-rig-sit>
<option value="all" selected>Show all 8 essential rigs</option>
<option value="beginner">Beginner bank / dock / panfish</option>
<option value="cover">Heavy weeds, brush &amp; timber (weedless)</option>
<option value="bottom">Open bottom, points &amp; reefs</option>
<option value="suspended">Suspended bait at fixed depth</option>
<option value="finesse">Clear water &amp; pressured fish (finesse)</option>
<option value="current">Surf, inlets &amp; strong river current</option>
</select></div>
<div class="fw-field"><label for="rig-pick">Choose a rig</label><select id="rig-pick" data-rig-pick>
''' + '\n'.join(select_opts) + '''
</select></div>
</div>
<div class="fw-out" data-rig-output aria-live="polite"><p class="fw-res-main"><strong>Basic Bobber &amp; Split-Shot Rig (Freshwater — Shallow 1–6 ft):</strong> Clip-on float, removable split shot placed ~4 inches above the hook (TPWD Basic Fishing Guide), size 6–8 bait hook.</p><p class="fw-res-sub"><strong>Knots:</strong> Improved Clinch or Palomar knot at the hook eye. Simple, low-tangle presentation for bank and dock anglers using worms, crickets, or small minnows.</p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-rig-print>Print fishing rigs chart</button></div>
<noscript><p class="small">Enable JavaScript for instant filtering, or read the full 8-rig comparison table below.</p></noscript>
</section>
''' + tool_hero_figure('fishing-rigs-chart') + '''

<section id="rig-diagrams"><h2>How the 4 core fishing rigs are ordered on your line</h2>
<p>Every rig changes where the weight sits relative to the hook—directly above (Texas), separated by a swivel and leader (Carolina / Fish Finder), below the hook (Drop Shot / Hi-Lo), or suspended under a float (Slip Bobber / Popping Cork). Use lead-free sinkers where possible, as advised by the <a href="''' + TPWD_GUIDE_PDF + '''">TPWD Basic Fishing Guide</a>.</p>
''' + RIGS_SVG + '''</section>

<section id="rig-table"><h2>Complete 8-rig fishing comparison chart</h2>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Rig name</th><th>Water</th><th>Depth zone</th><th>Terminal tackle order</th><th>Common target species</th></tr></thead><tbody>
''' + ''.join(table_rows) + '''
</tbody></table></div></section>

<section id="how-to-rig"><h2>How to choose and rig your setup in 4 steps</h2>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Pair these rigs with Castward’s <a href="/tools/fishing-knots/">essential fishing knots guide</a>, <a href="/tools/fishing-hook-size-chart/">hook size chart</a>, <a href="/tools/fishing-sinker-weight-chart/">sinker weight &amp; lead-law converter</a>, and <a href="/tools/fishing-line-diameter-chart/">line diameter chart</a>.</p></section>

<section id="rig-faq"><h2>Fishing rig questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (5)</summary><ul class="field-sources">
<li><a href="''' + TPWD_GUIDE_PDF + '''">Texas Parks and Wildlife Department (TPWD): Basic Fishing Guide (PDF — split-shot spacing, bobbers, sinkers, and lead-free sinker guidance)</a></li>
<li><a href="''' + TPWD_LEARN_URL + '''">Texas Parks and Wildlife Department (TPWD): Learn to Fish Angler Education</a></li>
<li><a href="''' + NYSDEC_LEARN_URL + '''">New York State Department of Environmental Conservation (NYSDEC): Learn to Fish</a></li>
<li><a href="''' + MNDNR_LEARN_URL + '''">Minnesota Department of Natural Resources (MN DNR): Learn to Fish</a></li>
<li><a href="''' + FWC_TIPS_URL + '''">Florida Fish and Wildlife Conservation Commission (FWC): Freshwater Fishing Tips</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Always confirm local hook-count, barbless, circle-hook, and lead-free tackle laws before fishing.</p></details>

<script type="application/json" data-rigs-data>''' + json.dumps(RIGS).replace('</', '<\\/') + '''</script>
<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Interactive Fishing Rigs Chart & Selector',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive selector and printable chart comparing 8 essential freshwater and saltwater fishing rigs with component order, knots, and target species.'
            },
            {
                '@type': 'Article',
                'headline': 'Fishing Rigs Chart & Selector: 8 Essential Rig Diagrams',
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'citation': [TPWD_GUIDE_PDF, TPWD_LEARN_URL, NYSDEC_LEARN_URL, MNDNR_LEARN_URL, FWC_TIPS_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'Fishing rigs chart & selector: 8 essential rig diagrams',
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
        'Fishing Rigs Chart & Selector: 8 Essential Rig Diagrams',
        'Interactive fishing rigs chart comparing Texas, Carolina, Drop Shot, Slip Bobber, Fish Finder, Hi-Lo, and Popping Cork setups with diagrams and knots.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fishing-rigs.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
