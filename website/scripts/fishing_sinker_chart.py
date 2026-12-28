"""Fishing sinker & split-shot weight chart, NIST oz-to-gram converter, and statutory lead-free tackle rules."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/fishing-sinker-weight-chart/'
REVIEWED = '2026-12-16'

NIST_URL = 'https://www.nist.gov/document/2027-hb-44-appendix-c'
NH_URL = 'https://gc.nh.gov/rsa/html/XVIII/211/211-13-b.htm'
ME_URL = 'https://legislature.maine.gov/statutes/12/title12sec12664.html'
VT_URL = 'https://legislature.vermont.gov/statutes/section/10/111/04606'
NY_URL = 'https://extapps.dec.ny.gov/docs/fish_marine_pdf/gsfishing2.pdf'
NPS_URL = 'https://www.nps.gov/yell/planyourvisit/fishing.htm'
TPWD_URL = 'https://tpwd.texas.gov/publications/pwdpubs/media/pwd_bk_k0700_0639d.pdf'
NJ_URL = 'https://www.nj.gov/dep/fgw/pdf/basicfishingbook.pdf'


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


SINKER_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 210" role="img" aria-label="Diagram comparing five common fishing sinker shapes: split shot, bullet weight, egg sinker, pyramid sinker, and bank sinker">
<rect width="680" height="210" rx="10" fill="#fbfcf8"/>
<text x="20" y="26" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">Five core fishing sinker shapes &amp; where each works best</text>
<!-- 1 Split shot -->
<g transform="translate(72,95)">
  <circle cx="0" cy="0" r="18" fill="#46584c"/>
  <line x1="-18" y1="0" x2="0" y2="0" stroke="#fbfcf8" stroke-width="3"/>
  <polygon points="15,-7 24,-10 24,10 15,7" fill="#46584c"/>
  <text x="0" y="42" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b2a1f">Split Shot</text>
  <text x="0" y="58" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#445448">Light bait &amp; trout</text>
  <text x="0" y="72" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#445448">Crimp with pliers</text>
</g>
<!-- 2 Bullet -->
<g transform="translate(204,95)">
  <path d="M 0,-26 C 14,-10 16,6 16,22 L -16,22 C -16,6 -14,-10 0,-26 Z" fill="#2b5a4e"/>
  <line x1="0" y1="-34" x2="0" y2="30" stroke="#9db5a4" stroke-width="1.5" stroke-dasharray="3 2"/>
  <text x="0" y="42" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b2a1f">Bullet Weight</text>
  <text x="0" y="58" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#445448">Weedless Texas &amp;</text>
  <text x="0" y="72" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#445448">Carolina bass rigs</text>
</g>
<!-- 3 Egg -->
<g transform="translate(340,95)">
  <ellipse cx="0" cy="0" rx="22" ry="15" fill="#5b6f52"/>
  <line x1="-30" y1="0" x2="30" y2="0" stroke="#d9e4cb" stroke-width="1.5" stroke-dasharray="3 2"/>
  <text x="0" y="42" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b2a1f">Egg Sinker</text>
  <text x="0" y="58" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#445448">Free-sliding slip</text>
  <text x="0" y="72" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#445448">bottom &amp; catfish rigs</text>
</g>
<!-- 4 Pyramid -->
<g transform="translate(476,95)">
  <circle cx="0" cy="-26" r="4" fill="none" stroke="#3a4a3f" stroke-width="2"/>
  <polygon points="0,-22 22,20 -22,20" fill="#7c5636"/>
  <line x1="0" y1="-22" x2="0" y2="20" stroke="#9e7450" stroke-width="1.5"/>
  <text x="0" y="42" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b2a1f">Pyramid Sinker</text>
  <text x="0" y="58" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#445448">Digs into sand in</text>
  <text x="0" y="72" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#445448">surf &amp; tidal current</text>
</g>
<!-- 5 Bank -->
<g transform="translate(608,95)">
  <path d="M -5,-24 C -5,-28 5,-28 5,-24 L 16,14 C 16,22 -16,22 -16,14 Z" fill="#3a4d5c"/>
  <circle cx="0" cy="-19" r="3" fill="#fbfcf8"/>
  <text x="0" y="42" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b2a1f">Bank Sinker</text>
  <text x="0" y="58" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#445448">Rocks, piers &amp;</text>
  <text x="0" y="72" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#445448">deep vertical drops</text>
</g>
</svg></div>'''


def install(pages, root, add):
    faq = [
        ('How many grams are in 1 ounce of fishing weight?', 'By the exact NIST avoirdupois conversion, 1 ounce equals 28.349523125 grams (commonly rounded to 28.35 g) and 437.5 grains. So a 1/4 oz sinker weighs 7.09 grams, a 1/2 oz sinker weighs 14.17 grams, and a 1/8 oz jighead weighs 3.54 grams.'),
        ('Which US states and parks ban small lead fishing sinkers?', 'New Hampshire (RSA 211:13-b) bans using lead sinkers and lead jigs weighing 1 oz or less in all fresh waters. Maine (12 M.R.S. § 12664, effective September 1, 2026) bans using bare or painted lead sinkers and lead jigs weighing 1 oz or less or measuring 2.5 inches or less on inland waters. Vermont (10 V.S.A. § 4606(g)) bans using lead sinkers weighing 1/2 oz or less in State waters. New York restricts retail sale of lead sinkers under 1/2 oz. Yellowstone National Park (NPS) prohibits leaded split shot, lead-molded jigs, and soft lead nymph ribbon regardless of weight.'),
        ('How much sinker weight should you put on your fishing line?', 'Use the smallest weight that lets you cast and hold your bait at the target depth. NYSDEC notes that the larger the weight, the more resistance the fish feels. New Jersey DEP Fish & Wildlife notes that windy weather or swift water needs more weight.'),
        ('How far above the hook should you place a split-shot sinker?', 'Texas Parks and Wildlife’s basic fishing booklet recommends placing a sinker roughly 4 inches above the hook on a standard live-bait rig so the bait looks natural. Always crimp split shot gently with pliers—never bite sinkers closed with your teeth.'),
        ('Why do split-shot size numbers differ between tackle brands?', 'Unlike ounce and gram weights, split-shot size labels (such as BB, #7, #5, or 3/0) are not governed by a single global standard and shift slightly across tin, tungsten, bismuth, and lead alloys. Always match your rig by actual ounce or gram mass rather than relying on a split-shot number alone.'),
        ('What are the best non-lead alternatives to lead fishing sinkers?', 'Tungsten is denser than lead, giving a smaller profile and sharper bottom feel for jigs and bullet weights. Bismuth-tin, tin, steel, and molybdenum split shot and bank sinkers are widely accepted in non-lead waters including Yellowstone National Park, New Hampshire, Maine, and Vermont.'),
    ]

    steps = [
        ('Start with the lightest weight that reaches your depth', 'Cast with the smallest sinker that gets your bait into the strike zone; NYSDEC and NJDEP both say to use only the weight you need, and NYSDEC notes that a larger weight makes more resistance for the fish to feel.'),
        ('Pick a sinker profile matched to the bottom and current', 'Use split shot for light bobber and trout rigs, bullet weights for weeds, sliding egg sinkers for bottom bait, pyramid sinkers for sandy surf, and bank sinkers around rock or vertical drops.'),
        ('Check state and park non-lead tackle laws before rigging', 'Switch to tungsten, tin, steel, or bismuth-tin weights whenever fishing New Hampshire, Maine, Vermont, New York, Yellowstone National Park, or loon-habitat lakes.'),
        ('Attach sinkers carefully without nicking the line', 'Crimp split shot softly with pliers (never teeth) roughly 4 inches above the hook on basic bait rigs, or slide an egg/bullet weight above a bead and swivel so line slides freely.'),
    ]

    weight_rows = [
        ('1/32 oz', '0.0313', '0.89 g', '13.7 gr', 'Micro panfish & trout jigs, light split-shot drift'),
        ('1/16 oz', '0.0625', '1.77 g', '27.3 gr', 'Crappie jigs, small-stream trout bait, shallow bobber rigs'),
        ('1/8 oz', '0.125', '3.54 g', '54.7 gr', 'Finesse bass jigs, shallow walleye jigs, Ned rigs'),
        ('3/16 oz', '0.1875', '5.32 g', '82.0 gr', 'Light Texas-rig soft plastics, creek smallmouth jigs'),
        ('1/4 oz', '0.25', '7.09 g', '109.4 gr', 'All-around bass, walleye jigs, inshore redfish & seatrout'),
        ('3/8 oz', '0.375', '10.63 g', '164.1 gr', 'Windy-day walleye jigs, Texas rigs, light bottom rigs'),
        ('1/2 oz', '0.50', '14.17 g', '218.8 gr', 'VT & NY 1/2 oz lead threshold; Carolina rigs, river current'),
        ('3/4 oz', '0.75', '21.26 g', '328.1 gr', 'Heavy cover punching, deeper river catfish & striped bass'),
        ('1 oz', '1.00', '28.35 g', '437.5 gr', 'NH & ME 1 oz lead threshold; heavy river current, jetties'),
        ('2 oz', '2.00', '56.70 g', '875.0 gr', 'Inlet piers, strong river channel catfish, moderate surf'),
        ('3 oz', '3.00', '85.05 g', '1,312.5 gr', 'Surf pyramid rigs in steady tide, deep bridge pilings'),
        ('4 oz', '4.00', '113.40 g', '1,750.0 gr', 'Heavy surf current, deep offshore bottom droppers'),
        ('6 oz', '6.00', '170.10 g', '2,625.0 gr', 'Strong coastal inlets, deep reef bottom fishing'),
        ('8 oz', '8.00', '226.80 g', '3,500.0 gr', 'Deep offshore bottom rigs & heavy tidal rips'),
    ]

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Fishing sinker &amp; split-shot weight chart</h1>
<p class="tide-lead">Convert fishing sinker and jig weights instantly between fractional ounces, grams, and grains using exact <a href="''' + NIST_URL + '''">NIST mass conversions</a>, match sinker shapes to current and bottom type, and check verified state and National Park non-lead sinker laws.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Sinker chart sections"><a href="#converter">Weight converter</a> · <a href="#weight-table">Oz to grams chart</a> · <a href="#shapes">Sinker shapes</a> · <a href="#lead-rules">Lead-free laws</a> · <a href="#how-to-rig">How to rig</a> · <a href="#sinker-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Convert fractional fishing sinker ounces to grams using exact <a href="''' + NIST_URL + '''">NIST mass factors</a> (1 oz = 28.35 g; 1/4 oz = 7.09 g; 1/2 oz = 14.17 g; 1 oz = 437.5 grains). Before rigging split shot or jigs, verify non-lead laws in <a href="''' + NH_URL + '''">New Hampshire</a>, <a href="''' + ME_URL + '''">Maine</a>, <a href="''' + VT_URL + '''">Vermont</a>, <a href="''' + NY_URL + '''">New York</a>, and <a href="''' + NPS_URL + '''">Yellowstone National Park</a>.</p></aside>

<section id="converter" class="fw-box" data-sinker-tool>
<h2>Interactive fishing weight converter &amp; lead-law checker</h2>
<p class="small">Pick a standard fractional ounce weight or enter any ounce or gram value to convert immediately and check statutory lead thresholds. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="sk-preset">Quick fractional ounce weight</label><select id="sk-preset" data-sk-preset>
<option value="">Custom weight (enter below)</option>
<option value="0.03125">1/32 oz (0.89 g)</option>
<option value="0.0625">1/16 oz (1.77 g)</option>
<option value="0.125">1/8 oz (3.54 g)</option>
<option value="0.1875">3/16 oz (5.32 g)</option>
<option value="0.25" selected>1/4 oz (7.09 g)</option>
<option value="0.375">3/8 oz (10.63 g)</option>
<option value="0.5">1/2 oz (14.17 g)</option>
<option value="0.75">3/4 oz (21.26 g)</option>
<option value="1">1 oz (28.35 g)</option>
<option value="2">2 oz (56.70 g)</option>
<option value="3">3 oz (85.05 g)</option>
<option value="4">4 oz (113.40 g)</option>
<option value="6">6 oz (170.10 g)</option>
<option value="8">8 oz (226.80 g)</option>
</select></div>
<div class="fw-field"><label for="sk-oz">Weight in ounces (oz)</label><input id="sk-oz" data-sk-oz type="number" min="0.005" max="64" step="0.01" value="0.25"></div>
<div class="fw-field"><label for="sk-g">Weight in grams (g)</label><input id="sk-g" data-sk-g type="number" min="0.1" max="1800" step="0.1" value="7.09"></div>
<div class="fw-field"><label for="sk-state">Check lead-sinker law</label><select id="sk-state" data-sk-state>
<option value="nh" selected>New Hampshire (≤ 1 oz banned)</option>
<option value="me">Maine (≤ 1 oz or ≤ 2.5 in banned)</option>
<option value="vt">Vermont (≤ 1/2 oz sinkers banned)</option>
<option value="ny">New York (&lt; 1/2 oz sale banned)</option>
<option value="yell">Yellowstone National Park (lead-free)</option>
<option value="other">Other state / general water</option>
</select></div>
</div>
<div class="fw-out" data-sk-output aria-live="polite"><p class="small">Example loaded: 1/4 oz (0.25 oz) = 7.09 g (109.4 grains).</p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-sk-print>Print sinker weight chart</button></div>
<noscript><p class="small">Enable JavaScript to use the live converter, or use the exact NIST conversion table below (1 oz = 28.3495 g = 437.5 grains).</p></noscript>
</section>
''' + tool_hero_figure('fishing-sinker-weight-chart') + '''

<section id="weight-table"><h2>Fishing sinker &amp; jig weight chart (ounces, grams &amp; grains)</h2>
<p>Exact NIST conversion: <code>1 oz = 28.349523125 g = 437.5 grains</code>. Note that numbered split-shot sizes (such as BB, #7, or #4) vary slightly by manufacturer and non-lead alloy, so match rigs by actual ounce or gram mass.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Fraction (oz)</th><th>Decimal (oz)</th><th>Grams (g)</th><th>Grains (gr)</th><th>Common angling use</th></tr></thead><tbody>''' + ''.join(
        f'<tr><th scope="row">{E(f)}</th><td>{E(d)}</td><td>{E(g)}</td><td>{E(gr)}</td><td>{E(u)}</td></tr>'
        for f, d, g, gr, u in weight_rows
    ) + '''</tbody></table></div></section>

<section id="shapes"><h2>Common fishing sinker shapes</h2>
''' + SINKER_SVG + '''
<p>Both <a href="''' + NY_URL + '''">NYSDEC</a> and <a href="''' + NJ_URL + '''">New Jersey DEP Fish &amp; Wildlife</a> advise choosing the smallest weight that keeps bait at your desired depth—only stepping up when wind or strong current moves your rig.</p></section>

<section id="lead-rules"><h2>Verified US lead-sinker &amp; lead-jig restrictions</h2>
<p>Swallowed lead sinkers and jigs poison common loons, swans, and other waterbirds. Always confirm current rules for your state or national park before packing tackle.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Jurisdiction</th><th>Statutory / park rule</th><th>Primary source</th></tr></thead><tbody>
<tr><th scope="row">New Hampshire</th><td>Prohibits using any lead sinker or lead jig weighing 1 oz or less (bare, painted, coated, or skirted) in all fresh waters, including interstate waters; fine up to $250. Excludes lead-core line, spinnerbaits, buzzbaits, spoons, poppers, plugs, and flies.</td><td><a href="''' + NH_URL + '''">NH RSA 211:13-b</a></td></tr>
<tr><th scope="row">Maine</th><td>Beginning September 1, 2026 (PL 2025, c. 563), prohibits using any lead sinker or lead jig (bare, painted, coated, or skirted) weighing 1 oz or less OR measuring 2-1/2 inches or less on inland waters; civil fine $100–$500.</td><td><a href="''' + ME_URL + '''">Maine 12 M.R.S. § 12664</a></td></tr>
<tr><th scope="row">Vermont</th><td>Prohibits using any lead sinker weighing 1/2 oz or less in any State waters. Excludes weighted fly line, lead-core line, downrigger cannonballs, weighted flies, lures, spoons, and jig heads.</td><td><a href="''' + VT_URL + '''">Vermont 10 V.S.A. § 4606(g)</a></td></tr>
<tr><th scope="row">New York</th><td>Small lead sinkers under 1/2 oz cannot be sold at retail statewide; NYSDEC notes that many sinkers not made of lead are now available.</td><td><a href="''' + NY_URL + '''">NYSDEC Beginners’ Guide (PDF)</a></td></tr>
<tr><th scope="row">Yellowstone National Park</th><td>Prohibits leaded split-shot sinkers, weighted jigs (lead molded to a hook), and soft lead-weighted nymph ribbon. Permits bismuth-tin, molybdenum, or tungsten non-toxic weights, plus lead-core line and heavy (&gt; 4 lb) downrigger weights.</td><td><a href="''' + NPS_URL + '''">NPS Yellowstone Fishing Rules</a></td></tr>
</tbody></table></div></section>

<section id="how-to-rig"><h2>How to choose and rig fishing sinkers in 4 steps</h2>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Match your sinker weight to your rod’s printed lure rating with our <a href="/tools/fishing-rod-power-action-chart/">fishing rod power &amp; action chart</a>, pick hooks with the <a href="/tools/fishing-hook-size-chart/">fishing hook size chart</a>, tie strong terminal connections with our <a href="/tools/fishing-knots/">fishing knots guide</a>, or check state rules on our <a href="/fishing-licenses/">50-state fishing licence hub</a>.</p></section>

<section id="sinker-faq"><h2>Fishing sinker &amp; weight questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (8)</summary><ul class="field-sources">
<li><a href="''' + NIST_URL + '''">NIST Handbook 44, Appendix C: General Tables of Units of Measurement</a></li>
<li><a href="''' + NH_URL + '''">New Hampshire Revised Statutes Annotated (RSA) 211:13-b: Lead Fishing Sinkers and Jigs</a></li>
<li><a href="''' + ME_URL + '''">Maine Revised Statutes Title 12, § 12664: Unlawful Use of Lead Sinkers and Lead Jigs</a></li>
<li><a href="''' + VT_URL + '''">Vermont Statutes Annotated Title 10, § 4606(g): Lead Sinkers Prohibited</a></li>
<li><a href="''' + NY_URL + '''">NYSDEC: Beginners’ Guide to Freshwater Fishing — Equipment &amp; Sinkers (PDF)</a></li>
<li><a href="''' + NPS_URL + '''">National Park Service: Yellowstone National Park Fishing Regulations</a></li>
<li><a href="''' + TPWD_URL + '''">Texas Parks and Wildlife Department: Basic Fishing Booklet (PDF)</a></li>
<li><a href="''' + NJ_URL + '''">New Jersey DEP Fish &amp; Wildlife: Basic Fishing Booklet (PDF)</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Check local regulations and national wildlife refuge rules before fishing.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Fishing Sinker & Split-Shot Weight Chart',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive fishing sinker and jig weight converter (ounces, grams, grains) using exact NIST math plus verified state and National Park lead-sinker laws.'
            },
            {
                '@type': 'Article',
                'headline': 'Fishing Sinker & Split-Shot Weight Chart: Oz to Grams & Lead Rules',
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'citation': [NIST_URL, NH_URL, ME_URL, VT_URL, NY_URL, NPS_URL, TPWD_URL, NJ_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'Fishing sinker weight chart: oz to grams & lead-free laws',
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
        'Fishing Sinker Weight Chart: Oz to Grams & Lead-Free Laws',
        'Convert fishing sinker and jig weights across ounces, grams, and grains with exact NIST math, compare 5 sinker shapes, and check US lead-sinker laws.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fishing-sinker.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
