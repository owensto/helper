"""Essential fishing knots: interactive selector & step-by-step guide from Utah DWR, NJDEP, Iowa DNR, USFWS, and NYSDEC."""
import hashlib
import json
from html import escape as E

PATH = '/tools/fishing-knots/'
REVIEWED = '2026-12-15'

UT_URL = 'https://wildlife.utah.gov/blog/2025/02/21/learn-to-fish-by-tying-knots'
NJ_URL = 'https://www.nj.gov/dep/fgw/pdf/basicfishingbook.pdf'
IA_URL = 'https://www.iowadnr.gov/news-release/2015-02-25/knots-every-angler-should-know'
FWS_URL = 'https://www.fws.gov/media/improved-clinch-knot'
NY_URL = 'https://extapps.dec.ny.gov/docs/administration_pdf/ifnyknotlp.pdf'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fk-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fk-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:.85rem;margin-bottom:1rem}
.fk-field label{display:block;font-weight:600;font-size:.92rem;margin-bottom:.3rem;color:#1b2a1f}
.fk-field select{width:100%;padding:.6rem .7rem;border:1px solid #b8c2a8;border-radius:8px;font-size:1rem;background:#fff;color:#1b2a1f;box-sizing:border-box}
.fk-out{background:#fff;border:1px solid #cad3bc;border-radius:10px;padding:1rem;margin-top:.75rem}
.fk-res-main{font-size:1.1rem;color:#163020;margin-bottom:.35rem}
.fk-card{border:1px solid #d7dccb;border-radius:12px;padding:1.15rem;margin:1rem 0;background:#fff}
.fk-card h3{margin-top:0}
.fk-svg-wrap{background:#fbfcf8;border:1px solid #d7dccb;border-radius:12px;padding:1rem;margin:1rem 0;overflow-x:auto}
.fk-svg-wrap svg{max-width:100%;height:auto;display:block;margin:0 auto}
.knot-3d-card{margin:1.15rem 0;border-radius:16px;overflow:hidden;border:1px solid #26483b;background:#0d221c;color:#f4f2eb;box-shadow:0 12px 28px rgba(10,28,22,.16)}
.knot-3d-head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;padding:12px 16px;border-bottom:1px solid rgba(255,255,255,.1);font-size:12.5px}
.knot-3d-head b{color:#f0cf82;letter-spacing:.05em;text-transform:uppercase;font-size:11px}
.knot-3d-controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;align-items:end;padding:12px 16px;background:rgba(255,255,255,.04);border-bottom:1px solid rgba(255,255,255,.08)}
.knot-3d-controls label{display:flex;flex-direction:column;gap:4px;font-size:11.5px;font-weight:600;color:#d6e4dc}
.knot-3d-controls select{padding:7px 9px;background:#143027;color:#f4f2eb;border:1px solid rgba(255,255,255,.2);border-radius:8px;font-size:13px}
.knot-3d-controls button{padding:8px 12px;border-radius:8px;border:1px solid rgba(240,207,130,.45);background:rgba(240,207,130,.12);color:#f0cf82;font-weight:700;font-size:12px;cursor:pointer}
.knot-3d-stage{position:relative;width:100%;height:260px;touch-action:none;cursor:grab}
.knot-3d-stage:active{cursor:grabbing}
.knot-3d-stage canvas{display:block;width:100%;height:100%}
.knot-3d-cap{padding:11px 16px;background:rgba(255,255,255,.05);font-size:13px;line-height:1.45;color:#eef5f0;border-top:1px solid rgba(255,255,255,.08)}
.tool-hero-figure{margin:1.1rem 0 1.4rem;border-radius:14px;overflow:hidden;border:1px solid #d7dccb;background:#fff}
.tool-hero-figure img{display:block;width:100%;height:auto;max-height:320px;object-fit:cover}
.geo-answer-box{background:#eef3e7;border-left:4px solid #173a2f;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#1b2a1f;line-height:1.55}
</style>'''


KNOT_SVG = '''<div class="fk-svg-wrap"><svg viewBox="0 0 680 215" role="img" aria-label="Visual schematic of the three core terminal fishing knots: Palomar, Improved Clinch, and Uni knot">
<rect width="680" height="215" rx="10" fill="#fbfcf8"/>
<text x="18" y="24" font-family="system-ui,sans-serif" font-size="13.5" font-weight="700" fill="#1b2a1f">Three core hook-to-line knot structures (Standing line = solid dark, Tag end = rust)</text>
<!-- Panel 1: Palomar -->
<rect x="16" y="38" width="206" height="162" rx="8" fill="#fff" stroke="#d7dccb"/>
<text x="28" y="58" font-family="system-ui,sans-serif" font-size="12.5" font-weight="700" fill="#163020">1. Palomar Knot</text>
<circle cx="52" cy="112" r="10" fill="none" stroke="#47594c" stroke-width="3"/>
<path d="M52 122 L52 152 Q52 164 64 164 Q76 164 76 150" fill="none" stroke="#47594c" stroke-width="2.5"/>
<path d="M198 106 L62 106 Q44 106 44 112 Q44 118 62 118 L145 118 Q170 118 170 98 Q170 84 148 84 Q126 84 126 112" fill="none" stroke="#1b2a1f" stroke-width="2.6"/>
<path d="M198 112 L135 112" fill="none" stroke="#b34700" stroke-width="2" stroke-dasharray="4 3"/>
<text x="28" y="188" font-family="system-ui,sans-serif" font-size="11" fill="#3d5242">Double line → overhand → pass hook</text>
<!-- Panel 2: Improved Clinch -->
<rect x="237" y="38" width="206" height="162" rx="8" fill="#fff" stroke="#d7dccb"/>
<text x="249" y="58" font-family="system-ui,sans-serif" font-size="12.5" font-weight="700" fill="#163020">2. Improved Clinch</text>
<circle cx="272" cy="112" r="10" fill="none" stroke="#47594c" stroke-width="3"/>
<path d="M272 122 L272 152 Q272 164 284 164 Q296 164 296 150" fill="none" stroke="#47594c" stroke-width="2.5"/>
<line x1="282" y1="112" x2="424" y2="112" stroke="#1b2a1f" stroke-width="2.6"/>
<path d="M282 112 Q295 92 310 112 Q320 128 330 112 Q340 96 350 112 Q360 128 370 112 Q380 96 390 112 Q398 134 340 138 Q296 140 296 112 Q296 86 350 86 Q396 86 408 104" fill="none" stroke="#b34700" stroke-width="2.2"/>
<text x="249" y="188" font-family="system-ui,sans-serif" font-size="11" fill="#3d5242">5–6 turns → small loop → big loop</text>
<!-- Panel 3: Uni Knot -->
<rect x="458" y="38" width="206" height="162" rx="8" fill="#fff" stroke="#d7dccb"/>
<text x="470" y="58" font-family="system-ui,sans-serif" font-size="12.5" font-weight="700" fill="#163020">3. Uni Knot</text>
<circle cx="494" cy="112" r="10" fill="none" stroke="#47594c" stroke-width="3"/>
<path d="M494 122 L494 152 Q494 164 506 164 Q518 164 518 150" fill="none" stroke="#47594c" stroke-width="2.5"/>
<line x1="504" y1="110" x2="646" y2="110" stroke="#1b2a1f" stroke-width="2.6"/>
<path d="M504 116 L615 116 Q634 116 634 94 Q634 78 580 78 Q535 78 535 116" fill="none" stroke="#b34700" stroke-width="2.2"/>
<path d="M552 96 L552 126 M564 96 L564 126 M576 96 L576 126 M588 96 L588 126 M600 96 L600 126" stroke="#b34700" stroke-width="2.2"/>
<text x="470" y="188" font-family="system-ui,sans-serif" font-size="11" fill="#3d5242">Form loop → 5–6 wraps → slide snug</text>
</svg></div>'''


def install(pages, root, add):
    knots = [
        (
            'knot-palomar',
            'Palomar Knot',
            'Hooks, lures, swivels (excels with braided line and large hooks)',
            'Mono, fluorocarbon, braid',
            'Utah DWR, NJDEP, Iowa DNR',
            [
                'Double about 4 to 6 inches of fishing line and pass the loop through the eye of the hook, lure, or swivel (for tiny eyes, pass the single line through and back in the opposite direction).',
                'Tie a loose overhand knot with the doubled line, keeping the hook hanging beneath the knot.',
                'Pass the end loop completely down and over the entire hook, lure, or swivel.',
                'Moisten the line, pull the standing line and tag end tight against the eye, and trim the tag end about 1/4 inch from the knot.',
            ],
        ),
        (
            'knot-improved-clinch',
            'Improved Clinch Knot',
            'General hooks, lures, swivels, and flies',
            'Monofilament, fluorocarbon',
            'USFWS, Utah DWR, NJDEP, Iowa DNR',
            [
                'Pass the tag end through the hook, lure, or swivel eye and wrap the tag end 5 to 6 times around the standing line (use extra turns for lighter line).',
                'Insert the tag end through the small tear-drop loop directly above the eye.',
                'Bring the tag end back through the large second loop you just formed.',
                'Wet the line, hold the standing line and tag end, slide the coils tight against the eye slowly, and clip the tag end cleanly.',
            ],
        ),
        (
            'knot-uni',
            'Uni Knot',
            'Hooks, lures, flies, swivels, and reel spool arbors',
            'Monofilament, fluorocarbon, braid',
            'Utah DWR, Iowa DNR, NJDEP',
            [
                'Run the line through the hook eye, pull 5 to 6 inches back parallel to the standing line, and form a loop by laying the tag end back over the doubled line.',
                'Wrap the tag end around the doubled line and through the inside of the loop 5 to 6 times (NJDEP says 4 to 5 turns).',
                'Moisten the coils and pull the tag end gently so the turns snug neatly together without fully locking down.',
                'Pull the standing line firmly to slide the knot tight against the hook eye (or reel arbor) and trim the tag end.',
            ],
        ),
        (
            'knot-double-uni',
            'Double Uni Knot',
            'Joining main line to a leader (including braid to mono/fluoro)',
            'Braid to fluoro/mono, mono to mono',
            'Utah DWR (names the knot)',
            [
                'Overlap about 6 to 8 inches of the two lines side by side pointing in opposite directions.',
                'With the first tag end, form a loop and wrap 5 to 6 turns around both lines inside the loop, then pull that tag end to snug the first uni knot.',
                'Repeat on the opposite side with the second tag end, making 5 to 6 turns around both lines inside its loop and snugging it down.',
                'Moisten both knots thoroughly, pull both standing lines in opposite directions until the two knots slide together tightly, and trim both tag ends.',
            ],
        ),
        (
            'knot-blood',
            'Blood Knot',
            'Joining two lines of similar diameter (leaders and tippets)',
            'Monofilament, fluorocarbon',
            'Iowa DNR',
            [
                'Overlap the ends of the two lines to be joined by about 6 inches.',
                'Take the free end of the first line and make 5 to 6 turns around the second standing line, then tuck the end back between the two lines.',
                'Repeat in the opposite direction with the second free end: make 5 to 6 turns around the first line and pass the free end through the same center gap in the opposite direction.',
                'Moisten the knot, pull both standing lines steadily to draw the coils tight, and clip both tag ends close.',
            ],
        ),
        (
            'knot-surgeons-loop',
            "Surgeon's End Loop",
            'Creating a quick loop at the end of a line or leader',
            'Monofilament, fluorocarbon, braid',
            'NJDEP Fish & Wildlife',
            [
                'Double about 4 inches of line at the end to form a bight.',
                'Tie an overhand knot using the doubled line.',
                'Bring the doubled loop end through the overhand opening a second time.',
                'Moisten the line, hold both the standing line and tag end while pulling the loop tight, and trim the tag end cleanly about 1/4 inch from the knot.',
            ],
        ),
    ]

    faq = [
        ('What are the three most useful fishing knots to learn first?', 'Utah DWR, NJDEP Fish & Wildlife, and Iowa DNR all highlight the Palomar knot, Improved Clinch knot, and Uni knot. Mastering those three covers tying hooks, lures, swivels, reel arbors, and line-to-leader joins (with a Double Uni).'),
        ('Which fishing knot is best for braided line?', 'Utah DWR specifically recommends the Palomar knot for braided fishing line and large hooks. For joining braid to a fluorocarbon or monofilament leader, use a Double Uni knot.'),
        ('Why do fisheries agencies say to wet every fishing knot before tightening?', 'Moistening the line with water before cinching lubricates the coils, reduces friction heat that weakens monofilament and fluorocarbon, and helps the turns stack cleanly against the hook eye.'),
        ('How many wraps should an Improved Clinch knot have?', 'Utah DWR and Iowa DNR say five or six turns around the standing line. U.S. Fish & Wildlife Service and NJDEP say five, and NJDEP adds more turns for lighter line.'),
        ('How do you join two fishing lines together?', 'Iowa DNR teaches the Blood knot (5 to 6 turns each side) for joining two lines, and Utah DWR highlights the Double Uni knot for joining main line to a leader.'),
        ('How close should I trim the tag end on a fishing knot?', 'NJDEP Fish & Wildlife advises cutting the finished tag end cleanly about 1/4 inch from the knot and discarding it properly.'),
    ]

    howto_steps = [
        ('Pick the knot for your line and connection', 'Use the selector above: Palomar for braided line or heavy hooks, Improved Clinch or Uni for mono/fluoro lures, Double Uni or Blood knot for leaders, and Surgeon’s End Loop for end loops.'),
        ('Make the recommended number of clean turns', 'Follow the agency wrap count (typically 5 to 6 turns for Improved Clinch, Uni, and Blood knots) without letting coils cross unevenly.'),
        ('Moisten the line before cinching', 'Always wet the knot before pulling tight so friction heat does not burn or weaken the line.'),
        ('Seat firmly, test-pull, and trim cleanly', 'Pull the knot snugly against the hook eye, test it with a firm tug, trim the tag end about 1/4 inch from the knot, and pack out all cut line.'),
    ]

    cards = ''
    for anchor, title, best, lines, agency, steps in knots:
        cards += (
            f'<article class="fk-card" id="{anchor}"><h3>{E(title)}</h3>'
            f'<p class="small"><strong>Best for:</strong> {E(best)} · <strong>Lines:</strong> {E(lines)} · <strong>Agency guides:</strong> {E(agency)}</p>'
            '<ol>' + ''.join(f'<li>{E(s)}</li>' for s in steps) + '</ol></article>'
        )

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Essential fishing knots: selector &amp; step-by-step guide</h1>
<p class="tide-lead">Choose your line type and connection below to get the exact agency-recommended fishing knot, wrap count, and cinching rule. The knots on this page come from public angler guides published by the <a href="''' + UT_URL + '''">Utah DWR</a>, <a href="''' + NJ_URL + '''">NJDEP Fish &amp; Wildlife</a>, <a href="''' + IA_URL + '''">Iowa DNR</a>, <a href="''' + FWS_URL + '''">U.S. Fish &amp; Wildlife Service</a>, and <a href="''' + NY_URL + '''">NYSDEC</a>.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Knot guide sections"><a href="#selector">Knot selector</a> · <a href="#comparison">6-knot table</a> · <a href="#diagrams">Diagrams &amp; steps</a> · <a href="#vocabulary">Knot terms</a> · <a href="#knots-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Learn three core fishing knots first: Palomar for braided line and hooks, Improved Clinch (5–6 turns) for mono or fluorocarbon lures, and Uni or Double Uni for leaders—always moistening coils before cinching, per <a href="''' + UT_URL + '''">Utah DWR</a>, <a href="''' + FWS_URL + '''">USFWS</a>, and <a href="''' + IA_URL + '''">Iowa DNR</a>.</p></aside>

<section id="selector" class="fk-box" data-fk-selector>
<h2>Interactive fishing knot selector</h2>
<p class="small">Pick your line and what you are tying. Runs offline with zero trackers.</p>
<div class="fk-grid">
<div class="fk-field"><label for="fk-line">Fishing line type</label><select id="fk-line" data-fk-line>
<option value="mono">Monofilament</option>
<option value="fluoro">Fluorocarbon</option>
<option value="braid">Braided line</option>
</select></div>
<div class="fk-field"><label for="fk-job">What are you tying?</label><select id="fk-job" data-fk-job>
<option value="hook">Hook, lure, fly, or swivel (snug)</option>
<option value="join">Join two lines or tie on a leader</option>
<option value="loop">Tie a loop at the end of a line</option>
<option value="spool">Attach line to a reel spool arbor</option>
</select></div>
</div>
<div class="fk-out" data-fk-output aria-live="polite"><p class="small">Select your line and connection above to view the recommended knot.</p></div>
<div class="knot-3d-card" data-knot-3d>
<div class="knot-3d-head"><b>Interactive 3D Step-by-Step Knot Tier</b><span>Drag 360° · Scrub or play steps 1 → 4</span></div>
<div class="knot-3d-controls">
<label>Knot to visualize<select data-knot-3d-select><option value="palomar" selected>Palomar Knot (braid / mono / fluoro)</option><option value="clinch">Improved Clinch Knot (hooks &amp; lures)</option><option value="uni">Uni Knot (all-purpose hitch)</option><option value="doubleuni">Double Uni Knot (braid to leader)</option></select></label>
<label>Scrub tying progress<input type="range" min="0" max="100" value="0" data-knot-3d-step></label>
<button type="button" data-knot-3d-play>Pause animation</button>
</div>
<div class="knot-3d-stage" data-knot-3d-stage aria-label="Interactive 3D fishing knot tying visualization"></div>
<div class="knot-3d-cap" data-knot-3d-caption>Step 1: Double 5 inches of line and pass the loop cleanly through the hook eye.</div>
</div>
<noscript><p class="small">Enable JavaScript for the selector, or use the 6-knot comparison table below.</p></noscript>
</section>
<figure class="tool-hero-figure"><img src="/media/tools/fishing-knots-1200.webp" srcset="/media/tools/fishing-knots-640.webp 640w, /media/tools/fishing-knots-1200.webp 1200w" sizes="(max-width:760px) calc(100vw - 32px), 920px" width="1200" height="800" alt="Braided fishing line and clear fluorocarbon leader tied to a brass swivel and matte bronze fishing hook on cedar boat decking" loading="lazy" decoding="async"></figure>

<section id="comparison"><h2>Six essential fishing knots compared</h2>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Knot</th><th>Best use</th><th>Works well with</th><th>Turns / structure</th><th>Primary agency source</th></tr></thead><tbody>
<tr><th scope="row"><a href="#knot-palomar">Palomar Knot</a></th><td>Hooks, lures, swivels, large hooks</td><td>Braid, mono, fluoro</td><td>Doubled line + overhand + pass hook</td><td><a href="''' + UT_URL + '''">Utah DWR</a> · <a href="''' + NJ_URL + '''">NJDEP</a></td></tr>
<tr><th scope="row"><a href="#knot-improved-clinch">Improved Clinch Knot</a></th><td>General hooks, lures, swivels, flies</td><td>Mono, fluoro</td><td>5–6 turns + double-loop tuck</td><td><a href="''' + FWS_URL + '''">USFWS</a> · <a href="''' + IA_URL + '''">Iowa DNR</a></td></tr>
<tr><th scope="row"><a href="#knot-uni">Uni Knot</a></th><td>Hooks, lures, flies, reel spool arbor</td><td>Mono, fluoro, braid</td><td>5–6 turns inside sliding loop</td><td><a href="''' + IA_URL + '''">Iowa DNR</a> · <a href="''' + UT_URL + '''">Utah DWR</a></td></tr>
<tr><th scope="row"><a href="#knot-double-uni">Double Uni Knot</a></th><td>Braid-to-leader or line-to-line join</td><td>Braid, fluoro, mono</td><td>Two Uni knots tied back to back, slid together</td><td><a href="''' + UT_URL + '''">Utah DWR</a></td></tr>
<tr><th scope="row"><a href="#knot-blood">Blood Knot</a></th><td>Joining two lines of similar diameter</td><td>Mono, fluoro</td><td>5–6 turns each side through center</td><td><a href="''' + IA_URL + '''">Iowa DNR</a></td></tr>
<tr><th scope="row"><a href="#knot-surgeons-loop">Surgeon's End Loop</a></th><td>Loop at the end of line or rig</td><td>Mono, fluoro, braid</td><td>Doubled 4 in line passed through twice</td><td><a href="''' + NJ_URL + '''">NJDEP Fish &amp; Wildlife</a></td></tr>
</tbody></table></div></section>

<section id="diagrams"><h2>Step-by-step tying instructions</h2>
''' + KNOT_SVG + cards + '''
<h3>Four rules that prevent knot failure</h3>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in howto_steps) + '''</ol></section>

<section id="vocabulary"><h2>Basic fishing knot terms (NYSDEC I FISH NY)</h2>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Term</th><th>Plain-English meaning</th></tr></thead><tbody>
<tr><th scope="row">Standing line</th><td>The main section of line leading back to your rod and reel.</td></tr>
<tr><th scope="row">Tag end</th><td>The short loose working end of the fishing line you tie and trim.</td></tr>
<tr><th scope="row">Bight</th><td>A U-shaped bend formed by doubling the working end 180 degrees back toward the standing line.</td></tr>
<tr><th scope="row">Bend</th><td>A knot that joins two separate lines together (such as a Blood knot or Double Uni).</td></tr>
<tr><th scope="row">Hitch</th><td>A knot that secures a line directly to an object such as a hook, lure, or swivel.</td></tr>
<tr><th scope="row">Loop</th><td>A closed circle formed by tying the tag end back onto the standing line.</td></tr>
</tbody></table></div>
<p>Pair solid knots with the rest of your trip plan: estimate catch-and-release weight with the <a href="/tools/fish-weight-calculator/">fish weight calculator</a>, check moon phases and tides on the <a href="/tools/fishing-calendar/">2026–2027 fishing calendar</a>, or review basic gear in <a href="/guides/fishing-gear-you-already-own/">beginner fishing gear</a> and <a href="/fishing-licenses/">state fishing licences</a>.</p></section>

<section id="knots-faq"><h2>Fishing knot questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (5)</summary><ul class="field-sources">
<li><a href="''' + UT_URL + '''">Utah Division of Wildlife Resources: Learn to fish — tying the knot</a></li>
<li><a href="''' + NJ_URL + '''">New Jersey DEP Fish &amp; Wildlife: Basic Fishing Booklet (PDF)</a></li>
<li><a href="''' + IA_URL + '''">Iowa Department of Natural Resources: Knots Every Angler Should Know</a></li>
<li><a href="''' + FWS_URL + '''">U.S. Fish &amp; Wildlife Service: The Improved Clinch Knot</a></li>
<li><a href="''' + NY_URL + '''">NYSDEC I FISH NY: Knot Tying Lesson Plan &amp; Vocabulary (PDF)</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Always inspect knots for nicks and re-tie after landing a fish or snagging structure.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Fishing Knot Selector',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive fishing knot selector and step-by-step tying guide backed by Utah DWR, NJDEP, Iowa DNR, USFWS, and NYSDEC.'
            },
            {
                '@type': 'Article',
                'headline': 'Essential fishing knots: selector & step-by-step guide',
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'citation': [UT_URL, NJ_URL, IA_URL, FWS_URL, NY_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'Fishing knots guide: Palomar, Improved Clinch, Uni & Double Uni',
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
        'Fishing Knots Guide: Interactive Selector & Step-by-Step',
        'Pick the right fishing knot by line and connection, with step-by-step Utah DWR, NJDEP, Iowa DNR and USFWS guides for Palomar, Clinch, Uni and Blood knots.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fishing-knots.js') + '" defer></script>'
        '<script src="' + asset(root, 'knot-3d.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
