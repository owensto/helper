"""Fish water temperature chart (spawning, feeding & coldwater stress thresholds) backed by FWC, MN DNR, MDC, TPWD, and MT FWP."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/fish-water-temperature-chart/'
REVIEWED = '2026-12-15'

FWC_TEMP = 'https://myfwc.com/fishing/freshwater/fishing-tips/temperatures/'
MT_HOOT = 'https://fwp.mt.gov/news/current-closures-restrictions/waterbody-closures'
MN_PIKE = 'https://www.dnr.state.mn.us/minnaqua/speciesprofile/northern_pike.html'
MN_LMB = 'https://www.dnr.state.mn.us/minnaqua/speciesprofile/largemouthbass.html'
MN_PERCH = 'https://www.dnr.state.mn.us/minnaqua/speciesprofile/yellowperch.html'
MN_CAT = 'https://www.dnr.state.mn.us/minnaqua/speciesprofile/channelcatfish.html'
MN_BURBOT = 'https://www.dnr.state.mn.us/minnaqua/speciesprofile/burbot.html'
MN_WFISH = 'https://www.dnr.state.mn.us/minnaqua/speciesprofile/lake_whitefish.html'
MDC_WALLEYE = 'https://mdc.mo.gov/discover-nature/field-guide/walleye'
MDC_SMB = 'https://mdc.mo.gov/discover-nature/field-guide/smallmouth-bass'
MDC_CRAPPIE = 'https://mdc.mo.gov/discover-nature/field-guide/black-crappie'
MDC_RBT = 'https://mdc.mo.gov/discover-nature/field-guide/rainbow-trout'
MDC_BNT = 'https://mdc.mo.gov/discover-nature/field-guide/brown-trout'
MDC_MUSKIE = 'https://mdc.mo.gov/discover-nature/field-guide/muskellunge'
TPWD_WALLEYE = 'https://tpwd.texas.gov/huntwild/wild/species/walleye/'
TPWD_BGL = 'https://tpwd.texas.gov/huntwild/wild/species/bgl/'
TPWD_RBT = 'https://tpwd.texas.gov/huntwild/wild/species/rbt/'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(195px,1fr));gap:.85rem;margin-bottom:1rem}
.fw-field label{display:block;font-weight:600;font-size:.92rem;margin-bottom:.3rem;color:#1b2a1f}
.fw-field select,.fw-field input{width:100%;padding:.6rem .7rem;border:1px solid #b8c2a8;border-radius:8px;font-size:1rem;background:#fff;color:#1b2a1f;box-sizing:border-box}
.fw-out{background:#fff;border:1px solid #cad3bc;border-radius:10px;padding:1rem;margin-top:.75rem}
.fw-res-main{font-size:1.1rem;color:#163020;margin-bottom:.35rem}
.fw-res-sub{font-size:.94rem;color:#3d5242;margin:.3rem 0 0}
.fw-alert{background:#fff3ee;border:1px solid #e4b8a8;color:#7a1f1f;padding:.65rem .85rem;border-radius:8px;margin-top:.6rem;font-size:.92rem}
.fw-actions{display:flex;flex-wrap:wrap;gap:.65rem;margin-top:.85rem}
.fw-svg-wrap{background:#fff;border:1px solid #d7dccb;border-radius:12px;padding:1rem;margin:1rem 0;overflow-x:auto}
.fw-svg-wrap svg{max-width:100%;height:auto;display:block;margin:0 auto}
.geo-answer-box{background:#eef3e7;border-left:4px solid #173a2f;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#1b2a1f;line-height:1.55}
@media print{.site-header,.site-footer,.field-local-nav,.fw-actions{display:none!important}}
''' + TOOL_HERO_CSS + '''
</style>'''


TEMP_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 265" role="img" aria-label="Horizontal water temperature chart from 35 to 90 degrees Fahrenheit showing spawning triggers for walleye, crappie, bass, bluegill, catfish, and the 70 degree coldwater trout stress ceiling">
<rect width="680" height="265" rx="10" fill="#fbfcf8"/>
<text x="20" y="25" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">Freshwater fish spawning triggers &amp; coldwater ceiling (°F)</text>
<!-- Axis ticks: 35°F at x=160, 90°F at x=640 => 480px / 55°F = 8.727 px/deg -->
<line x1="160" y1="226" x2="640" y2="226" stroke="#b8c2a8" stroke-width="1.5"/>
<text x="160" y="242" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#3d5242">35°F</text>
<text x="247" y="242" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#3d5242">45°F</text>
<text x="335" y="242" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#3d5242">55°F</text>
<text x="422" y="242" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#3d5242">65°F</text>
<text x="465" y="242" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" font-weight="700" fill="#8b1e1e">70°F</text>
<text x="509" y="242" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#3d5242">75°F</text>
<text x="596" y="242" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#3d5242">85°F</text>
<!-- 70°F trout ceiling dashed vertical line -->
<line x1="465" y1="38" x2="465" y2="226" stroke="#c0392b" stroke-width="1.5" stroke-dasharray="5 4"/>
<!-- Row 1: Trout coldwater (<70°F) -->
<text x="20" y="58" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#1e5670">Rainbow / Brown Trout</text>
<rect x="178" y="45" width="287" height="16" rx="4" fill="#3a7ca5"/>
<text x="472" y="57" font-family="system-ui,sans-serif" font-size="10.5" font-weight="700" fill="#8b1e1e">&lt;70°F required (MDC/TPWD)</text>
<!-- Row 2: Walleye & Perch spawn 45-52°F -->
<text x="20" y="88" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#1b2a1f">Walleye &amp; Perch spawn</text>
<rect x="247" y="75" width="61" height="16" rx="4" fill="#4e7c64"/>
<text x="315" y="87" font-family="system-ui,sans-serif" font-size="10.5" fill="#2c3e30">45–52°F (TPWD/MDC/MN DNR)</text>
<!-- Row 3: Crappie spawn 56-65°F -->
<text x="20" y="118" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#1b2a1f">Crappie spawn</text>
<rect x="343" y="105" width="79" height="16" rx="4" fill="#2d6a4f"/>
<text x="429" y="117" font-family="system-ui,sans-serif" font-size="10.5" fill="#2c3e30">56–65°F (MDC/TPWD/FWC)</text>
<!-- Row 4: Largemouth & Smallmouth Bass spawn 60-75°F -->
<text x="20" y="148" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#1b2a1f">Bass spawn (LMB/SMB)</text>
<rect x="378" y="135" width="131" height="16" rx="4" fill="#1b4d3e"/>
<text x="516" y="147" font-family="system-ui,sans-serif" font-size="10.5" fill="#2c3e30">60–75°F (MN/MDC/FWC)</text>
<!-- Row 5: Bluegill spawn 70-85°F -->
<text x="20" y="178" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#1b2a1f">Bluegill spawn</text>
<rect x="465" y="165" width="131" height="16" rx="4" fill="#b5651d"/>
<text x="602" y="177" font-family="system-ui,sans-serif" font-size="10.5" fill="#7a3e00">70–85°F</text>
<!-- Row 6: Channel Catfish spawn 72-82°F -->
<text x="20" y="208" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#1b2a1f">Channel Catfish spawn</text>
<rect x="483" y="195" width="87" height="16" rx="4" fill="#8b4513"/>
<text x="577" y="207" font-family="system-ui,sans-serif" font-size="10.5" fill="#7a3e00">72–82°F</text>
<text x="20" y="258" font-family="system-ui,sans-serif" font-size="10.5" fill="#3d5242">Ranges span northern/midwest spring triggers (MN DNR, MDC, TPWD) and Florida FWC preferred temperature charts.</text>
</svg></div>'''


SPECIES_DATA = [
    # Warmwater & coolwater (Florida FWC feeding + spawning + northern/midwest triggers)
    {
        'name': 'Largemouth Bass', 'slug': '/species/largemouth-bass/', 'group': 'warmwater',
        'feedMin': 65, 'feedMax': 80, 'spawnMin': 60, 'spawnMax': 75,
        'feedText': '65–80°F (Florida FWC)', 'spawnText': '60°F start (MN DNR / TPWD); 62–75°F (FWC)',
        'srcLabel': 'FWC · MN DNR', 'srcUrl': FWC_TEMP
    },
    {
        'name': 'Smallmouth Bass', 'slug': '/species/smallmouth-bass/', 'group': 'coolwater',
        'feedMin': 60, 'feedMax': 75, 'spawnMin': 60, 'spawnMax': 70,
        'feedText': 'Cool to warm rivers & lakes', 'spawnText': 'Exceeds 60°F (MDC); approaches 60°F (TPWD)',
        'srcLabel': 'MDC Field Guide', 'srcUrl': MDC_SMB
    },
    {
        'name': 'Shoal Bass', 'slug': '/species/shoal-bass/', 'group': 'warmwater',
        'feedMin': 65, 'feedMax': 80, 'spawnMin': 64, 'spawnMax': 73,
        'feedText': '65–80°F (Florida FWC)', 'spawnText': '64–73°F (Florida FWC)',
        'srcLabel': 'Florida FWC', 'srcUrl': FWC_TEMP
    },
    {
        'name': 'Spotted Bass', 'slug': '/species/spotted-bass/', 'group': 'warmwater',
        'feedMin': 65, 'feedMax': 80, 'spawnMin': 60, 'spawnMax': 70,
        'feedText': '65–80°F (Florida FWC)', 'spawnText': '60–70°F (Florida FWC)',
        'srcLabel': 'Florida FWC', 'srcUrl': FWC_TEMP
    },
    {
        'name': 'Black Crappie', 'slug': '/species/black-crappie/', 'group': 'warmwater',
        'feedMin': 70, 'feedMax': 75, 'spawnMin': 56, 'spawnMax': 65,
        'feedText': '70–75°F (Florida FWC)', 'spawnText': '>56°F (MDC); 60°F (TPWD); 62–65°F (FWC)',
        'srcLabel': 'MDC · FWC', 'srcUrl': MDC_CRAPPIE
    },
    {
        'name': 'Bluegill', 'slug': '/species/bluegill/', 'group': 'warmwater',
        'feedMin': 70, 'feedMax': 85, 'spawnMin': 70, 'spawnMax': 85,
        'feedText': '70–85°F (Florida FWC)', 'spawnText': '~70°F start (TPWD); 75–85°F (FWC)',
        'srcLabel': 'TPWD · FWC', 'srcUrl': TPWD_BGL
    },
    {
        'name': 'Redear Sunfish', 'slug': '/species/redear-sunfish/', 'group': 'warmwater',
        'feedMin': 65, 'feedMax': 80, 'spawnMin': 70, 'spawnMax': 80,
        'feedText': '65–80°F (Florida FWC)', 'spawnText': '70–80°F (Florida FWC)',
        'srcLabel': 'Florida FWC', 'srcUrl': FWC_TEMP
    },
    {
        'name': 'Channel Catfish', 'slug': '/species/channel-catfish/', 'group': 'warmwater',
        'feedMin': 70, 'feedMax': 85, 'spawnMin': 72, 'spawnMax': 82,
        'feedText': '70–85°F (Florida FWC)', 'spawnText': '75°F (MN DNR / MDC / TPWD); 72–82°F (FWC)',
        'srcLabel': 'MN DNR · FWC', 'srcUrl': MN_CAT
    },
    {
        'name': 'Flathead Catfish', 'slug': '/species/flathead-catfish/', 'group': 'warmwater',
        'feedMin': 65, 'feedMax': 80, 'spawnMin': 70, 'spawnMax': 80,
        'feedText': '65–80°F (Florida FWC)', 'spawnText': '70–80°F (Florida FWC)',
        'srcLabel': 'Florida FWC', 'srcUrl': FWC_TEMP
    },
    {
        'name': 'Striped Bass', 'slug': '/species/striped-bass/', 'group': 'coolwater',
        'feedMin': 55, 'feedMax': 75, 'spawnMin': 55, 'spawnMax': 71,
        'feedText': '55–75°F (Florida FWC)', 'spawnText': '55–71°F (Florida FWC)',
        'srcLabel': 'Florida FWC', 'srcUrl': FWC_TEMP
    },
    {
        'name': 'American Shad', 'slug': '/species/american-shad/', 'group': 'coolwater',
        'feedMin': 45, 'feedMax': 70, 'spawnMin': 50, 'spawnMax': 65,
        'feedText': '45–70°F (Florida FWC)', 'spawnText': '50–65°F (Florida FWC)',
        'srcLabel': 'Florida FWC', 'srcUrl': FWC_TEMP
    },
    {
        'name': 'Walleye', 'slug': '/species/walleye/', 'group': 'coolwater',
        'feedMin': 50, 'feedMax': 70, 'spawnMin': 45, 'spawnMax': 50,
        'feedText': 'Coolwater predator', 'spawnText': '45–50°F (TPWD); >46°F (MDC)',
        'srcLabel': 'TPWD · MDC', 'srcUrl': TPWD_WALLEYE
    },
    {
        'name': 'Yellow Perch', 'slug': '/species/yellow-perch/', 'group': 'coolwater',
        'feedMin': 50, 'feedMax': 70, 'spawnMin': 45, 'spawnMax': 52,
        'feedText': 'Coolwater schooling panfish', 'spawnText': '45–52°F (MN DNR)',
        'srcLabel': 'Minnesota DNR', 'srcUrl': MN_PERCH
    },
    {
        'name': 'Northern Pike', 'slug': '/species/northern-pike/', 'group': 'coolwater',
        'feedMin': 60, 'feedMax': 65, 'spawnMin': 40, 'spawnMax': 50,
        'feedText': 'Prefers 60–65°F water (MN DNR)', 'spawnText': 'About 40–50°F in April and May (MN DNR); early spring in shallow marshes (MDC)',
        'srcLabel': 'Minnesota DNR', 'srcUrl': MN_PIKE
    },
    {
        'name': 'Muskellunge', 'slug': '/species/muskellunge/', 'group': 'coolwater',
        'feedMin': 55, 'feedMax': 70, 'spawnMin': 48, 'spawnMax': 55,
        'feedText': 'Coolwater predator', 'spawnText': 'About 50°F in early spring (MDC)',
        'srcLabel': 'MDC Field Guide', 'srcUrl': MDC_MUSKIE
    },
    {
        'name': 'Rainbow Trout', 'slug': '/species/rainbow-trout/', 'group': 'coldwater',
        'feedMin': 45, 'feedMax': 65, 'spawnMin': 42, 'spawnMax': 55,
        'feedText': 'Needs water constantly <70°F (MDC); does best below 70°F (TPWD)', 'spawnText': 'Eggs hatch ~21 days at 55°F (TPWD)',
        'srcLabel': 'MDC · TPWD', 'srcUrl': MDC_RBT
    },
    {
        'name': 'Lake Whitefish', 'slug': '/species/lake-whitefish/', 'group': 'coldwater',
        'feedMin': 38, 'feedMax': 55, 'spawnMin': 36, 'spawnMax': 45,
        'feedText': 'Cold deep lakes', 'spawnText': 'Fall when shallows drop <45°F (MN DNR)',
        'srcLabel': 'Minnesota DNR', 'srcUrl': MN_WFISH
    },
    {
        'name': 'Burbot', 'slug': '/species/burbot/', 'group': 'coldwater',
        'feedMin': 33, 'feedMax': 55, 'spawnMin': 32, 'spawnMax': 40,
        'feedText': 'Requires <70°F summer; most active in winter (MN DNR)', 'spawnText': 'Mid-winter under ice (MN DNR)',
        'srcLabel': 'Minnesota DNR', 'srcUrl': MN_BURBOT
    },
]


def install(pages, root, add):
    faq = [
        ('What water temperature do largemouth and smallmouth bass spawn at?', 'Minnesota DNR and Texas Parks & Wildlife document largemouth bass beginning to build nests when water temperatures reach about 60°F, while Florida FWC lists a 62–75°F spawning range (65–80°F preferred feeding). Missouri Department of Conservation lists smallmouth bass spawning once water exceeds 60°F, and TPWD says males move into spawning areas when water approaches 60°F.'),
        ('What water temperature triggers walleye and crappie spawning?', 'Texas Parks & Wildlife notes walleye begin spawning at 45–50°F and MDC cites temperatures exceeding 46°F. For crappie, MDC lists spawning once water exceeds 56°F, TPWD cites 60°F, and Florida FWC lists 62–65°F for black crappie.'),
        ('At what water temperature do trout become stressed?', 'Missouri Department of Conservation states that rainbow trout require waters that are constantly below 70°F and stocks brown trout in waters that generally remain less than 70°F. Texas Parks & Wildlife says rainbow trout do best where the water remains below 70°F. During warm summer flows, anglers should check water temperature with a stream thermometer and avoid playing coldwater trout to exhaustion when water approaches 70°F.'),
        ('What is a Montana FWP Hoot Owl fishing restriction?', 'Montana Fish, Wildlife & Parks issues Hoot Owl fishing restrictions on thermally stressed or low-flow rivers, prohibiting all fishing each day from 2:00 p.m. to midnight so fish are not handled during peak afternoon water temperatures.'),
        ('What water temperature do bluegill and channel catfish spawn at?', 'Bluegill begin spawning around 70°F according to TPWD (75–85°F on Florida FWC’s chart), while channel catfish wait for warm summer water—spawning at 75°F per Minnesota DNR, MDC, and TPWD (72–82°F per Florida FWC).'),
        ('How do you convert water temperature between Fahrenheit and Celsius?', 'Subtract 32 from the Fahrenheit reading and multiply by 5/9 to get Celsius (°C = (°F − 32) × 5/9). For example, 70°F equals 21.1°C, and 60°F equals 15.6°C.'),
    ]

    steps = [
        ('Measure water temperature where fish actually hold', 'Dip a stream or boat thermometer below the sun-warmed top inch—or check a USGS stream gauge—because shallow coves warm much faster than main-lake channels.'),
        ('Enter your temperature in the interactive finder above', 'Read which coldwater, coolwater, or warmwater species are in their spawning or preferred feeding window.'),
        ('Watch the 70°F coldwater threshold on trout rivers', 'If your stream thermometer approaches 70°F, switch to warmwater species like smallmouth bass or carp and check state agency closures such as Montana FWP Hoot Owl hours (2:00 p.m.–midnight).'),
        ('Pair water temperature with seasonal access and licence rules', 'Check our fishing calendar for sunrise/sunset and moon phases, and verify seasonal spawning closures in your state fishing regulations before heading out.'),
    ]

    rows_html = []
    for sp in SPECIES_DATA:
        rows_html.append(
            f'<tr data-wt-row data-group="{E(sp["group"], quote=True)}" '
            f'data-smin="{sp["spawnMin"]}" data-smax="{sp["spawnMax"]}" '
            f'data-fmin="{sp["feedMin"]}" data-fmax="{sp["feedMax"]}">'
            f'<th scope="row"><a href="{E(sp["slug"], quote=True)}">{E(sp["name"])}</a></th>'
            f'<td>{E(sp["group"].title())}</td>'
            f'<td>{E(sp["spawnText"])}</td>'
            f'<td>{E(sp["feedText"])}</td>'
            f'<td><a href="{E(sp["srcUrl"], quote=True)}">{E(sp["srcLabel"])}</a></td>'
            f'</tr>'
        )

    payload = json.dumps(SPECIES_DATA, ensure_ascii=False).replace('</', '<\\/')
    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Fish water temperature chart: spawning &amp; active temps</h1>
<p class="tide-lead">Check which freshwater game fish are spawning, actively feeding, or entering heat stress at your current water temperature. Each range marked with an agency name comes from <a href="''' + FWC_TEMP + '''">Florida FWC</a>, <a href="''' + MN_PIKE + '''">Minnesota DNR</a>, <a href="''' + MDC_WALLEYE + '''">Missouri Department of Conservation</a>, <a href="''' + TPWD_WALLEYE + '''">Texas Parks &amp; Wildlife</a>, and <a href="''' + MT_HOOT + '''">Montana FWP</a>.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Water temperature sections"><a href="#temp-finder">Temp finder</a> · <a href="#spectrum">Visual chart</a> · <a href="#species-table">Species table</a> · <a href="#coldwater-rules">Trout &amp; Hoot Owl</a> · <a href="#how-to-use">How to use</a> · <a href="#temp-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Freshwater spawning triggers climb with spring warming: walleye and perch at 45–52&deg;F, crappie at 56–65&deg;F, bass at 60–75&deg;F, and bluegill/channel catfish above 70&deg;F per <a href="''' + FWC_TEMP + '''">Florida FWC</a>, <a href="''' + MN_PIKE + '''">MN DNR</a>, <a href="''' + MDC_WALLEYE + '''">MDC</a>, and <a href="''' + TPWD_WALLEYE + '''">TPWD</a>. Coldwater trout face stress near 70&deg;F; check <a href="''' + MT_HOOT + '''">state Hoot Owl closures</a>.</p></aside>

<section id="temp-finder" class="fw-box" data-wt-tool>
<h2>Interactive water temperature &amp; species finder</h2>
<p class="small">Enter your measured water temperature (°F or °C) to see matching spawning triggers, Florida FWC preferred feeding ranges, and coldwater trout safety alerts. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="wt-temp">Measured water temperature</label><input id="wt-temp" type="number" step="1" min="32" max="95" value="62" data-wt-temp></div>
<div class="fw-field"><label for="wt-unit">Temperature unit</label><select id="wt-unit" data-wt-unit>
<option value="F" selected>Fahrenheit (°F)</option>
<option value="C">Celsius (°C)</option>
</select></div>
<div class="fw-field"><label for="wt-group">Waterbody / guild filter</label><select id="wt-group" data-wt-group>
<option value="all" selected>All species (18)</option>
<option value="warmwater">Warmwater (bass, crappie, bluegill, catfish)</option>
<option value="coolwater">Coolwater (walleye, pike, muskie, perch, striper)</option>
<option value="coldwater">Coldwater (trout, burbot, lake whitefish)</option>
</select></div>
</div>
<div class="fw-out" data-wt-output aria-live="polite"><p class="fw-res-main"><strong>62°F (16.7°C):</strong> Active spring spawning zone for largemouth bass, smallmouth bass, black crappie, spotted bass, and striped bass.</p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-wt-print>Print water temperature chart</button></div>
<script type="application/json" data-wt-data>''' + payload + '''</script>
<noscript><p class="small">Enable JavaScript to filter species by measured temperature, or read the complete agency chart below.</p></noscript>
</section>
''' + tool_hero_figure('fish-water-temperature-chart') + '''

<section id="spectrum"><h2>Freshwater fish spawning &amp; thermal spectrum</h2>
<p>As spring water warms from ice-out to mid-summer, species move shallow in a predictable thermal sequence—from walleye and yellow perch in the 40s°F through crappie and bass near 60°F to bluegill and channel catfish in the 70s°F.</p>
''' + TEMP_SVG + '''</section>

<section id="species-table"><h2>Agency-documented spawning &amp; preferred temperature table</h2>
<p>Note that Florida FWC’s chart reflects warm southern lakes and rivers, while Minnesota DNR, MDC, and TPWD figures document northern and mid-latitude spring triggers. Every row links to its species guide and primary agency source.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Species</th><th>Guild</th><th>Spawning temperature</th><th>Preferred / habitat notes</th><th>Primary source</th></tr></thead><tbody>
''' + ''.join(rows_html) + '''
</tbody></table></div></section>

<section id="coldwater-rules"><h2>Coldwater thermal limits &amp; Hoot Owl restrictions</h2>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Coldwater threshold / rule</th><th>Agency guidance</th><th>Primary source</th></tr></thead><tbody>
<tr><th scope="row">Rainbow &amp; brown trout (&lt;70°F)</th><td>MDC notes that rainbow trout require waters constantly below 70°F and stocks brown trout in waters that generally remain less than 70°F; TPWD says rainbow trout do best below 70°F and that at about 55°F rainbow trout eggs hatch in roughly 21 days.</td><td><a href="''' + MDC_RBT + '''">MDC Rainbow Trout</a> · <a href="''' + TPWD_RBT + '''">TPWD</a></td></tr>
<tr><th scope="row">Montana FWP Hoot Owl restriction</th><td>Prohibits fishing daily from 2:00 p.m. to midnight on affected drought-stressed trout rivers to protect fish during peak afternoon heat.</td><td><a href="''' + MT_HOOT + '''">Montana FWP Waterbody Restrictions</a></td></tr>
<tr><th scope="row">Burbot (&lt;70°F summer)</th><td>Typically requires water temperatures below 70°F during summer, becomes most active in winter, and spawns mid-winter under ice.</td><td><a href="''' + MN_BURBOT + '''">Minnesota DNR Burbot</a></td></tr>
<tr><th scope="row">Lake whitefish (&lt;45°F fall spawn)</th><td>Fall spawner (mid-October to early December) once shallow water drops below 45°F over gravel and rubble shoals.</td><td><a href="''' + MN_WFISH + '''">Minnesota DNR Lake Whitefish</a></td></tr>
</tbody></table></div></section>

<section id="how-to-use"><h2>How to use water temperature on your next fishing trip</h2>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Combine water temperature with 7-day wind and pressure in our <a href="/tools/weather/">fishing weather forecast</a>, check lunar cycles on the <a href="/tools/fishing-calendar/">fishing calendar</a>, check winter ice guidelines on the <a href="/tools/ice-thickness-safety-chart/">safe ice thickness chart</a>, or verify local regulations in our <a href="/fishing-licenses/">fishing licence directory</a>.</p></section>

<section id="temp-faq"><h2>Fish water temperature questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (9)</summary><ul class="field-sources">
<li><a href="''' + FWC_TEMP + '''">Florida FWC: Temperature and Fishing — Freshwater Fishes Preferred &amp; Spawning Temperatures</a></li>
<li><a href="''' + MT_HOOT + '''">Montana FWP: Current Waterbody Restrictions (Hoot Owl 2:00 p.m.–midnight rule)</a></li>
<li><a href="''' + MN_PIKE + '''">Minnesota DNR MinnAqua Species Profiles: Northern Pike, Largemouth Bass, Yellow Perch, Channel Catfish, Burbot &amp; Lake Whitefish</a></li>
<li><a href="''' + MDC_WALLEYE + '''">Missouri Department of Conservation Field Guides: Walleye, Smallmouth Bass, Black Crappie, Muskellunge, Rainbow &amp; Brown Trout</a></li>
<li><a href="''' + TPWD_WALLEYE + '''">Texas Parks &amp; Wildlife Species Profiles: Walleye, Largemouth Bass, Smallmouth Bass, Crappie, Bluegill, Channel Catfish &amp; Rainbow Trout</a></li>
<li><a href="''' + MDC_RBT + '''">Missouri Department of Conservation: Rainbow Trout (&lt;70°F requirement)</a></li>
<li><a href="''' + MDC_BNT + '''">Missouri Department of Conservation: Brown Trout (&lt;70°F coldwater habitat)</a></li>
<li><a href="''' + TPWD_BGL + '''">Texas Parks &amp; Wildlife: Bluegill (~70°F spawning trigger)</a></li>
<li><a href="''' + MN_CAT + '''">Minnesota DNR: Channel Catfish (75°F spawning trigger)</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Florida FWC notes that preferred feeding temperatures vary across latitudes, seasons, and individual waters.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Fish Water Temperature Chart & Finder',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive freshwater fish water temperature chart showing agency-documented spawning ranges, preferred feeding temperatures, and coldwater trout stress limits.'
            },
            {
                '@type': 'Article',
                'headline': 'Fish Water Temperature Chart: Spawning, Preferred Feeding & Trout Stress Limits',
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'citation': [FWC_TEMP, MT_HOOT, MN_PIKE, MN_LMB, MN_PERCH, MN_CAT, MDC_WALLEYE, MDC_RBT, TPWD_WALLEYE]
            },
            {
                '@type': 'WebPage',
                'name': 'Fish water temperature chart: spawning & active temps',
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
        'Fish Water Temperature Chart: Spawning & Active Temps',
        'Interactive fish water temperature chart: bass, walleye, crappie, bluegill, catfish, pike & trout spawning and active temps from FWC, MN DNR, MDC & TPWD.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fish-water-temp.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
