"""Fishing reel drag setting calculator (20-33% rule, spool-radius drag physics, IGFA line classes)."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/fishing-drag-calculator/'
REVIEWED = '2026-12-15'

IGFA_URL = 'https://igfa.org/international-angling-rules/'
NIST_URL = 'https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8'
NJ_URL = 'https://www.nj.gov/dep/fgw/pdf/basicfishingbook.pdf'
NY_URL = 'https://extapps.dec.ny.gov/docs/fish_marine_pdf/gsfishing2.pdf'
FWC_URL = 'https://myfwc.com/fishing/freshwater/fishing-tips/'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(195px,1fr));gap:.85rem;margin-bottom:1rem}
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


DRAG_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 228" role="img" aria-label="Diagram explaining why effective reel drag increases as line pays out and spool radius shrinks during a long fish run">
<rect width="680" height="228" rx="10" fill="#fbfcf8"/>
<text x="20" y="26" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">Why reel drag rises during a long run (torque = drag force &times; spool radius)</text>
<!-- Left: Full spool -->
<circle cx="155" cy="122" r="58" fill="#dce7d5" stroke="#1b4d3e" stroke-width="3"/>
<circle cx="155" cy="122" r="24" fill="#6b7a6e"/>
<line x1="155" y1="122" x2="213" y2="122" stroke="#1b4d3e" stroke-width="2.5"/>
<text x="155" y="54" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b4d3e">Full spool (radius R)</text>
<text x="155" y="198" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11.5" fill="#1b2a1f">Example: 20 lb line set at 5.0 lb (25%)</text>
<!-- Arrow -->
<line x1="255" y1="122" x2="365" y2="122" stroke="#b5651d" stroke-width="2.5"/>
<polygon points="365,116 378,122 365,128" fill="#b5651d"/>
<text x="315" y="108" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#b5651d">Fish peels line</text>
<text x="315" y="140" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#7a3e00">Radius shrinks to 0.5 R</text>
<!-- Right: Half-radius spool -->
<circle cx="485" cy="122" r="58" fill="none" stroke="#c8d1bc" stroke-width="2" stroke-dasharray="5 4"/>
<circle cx="485" cy="122" r="29" fill="#f7ead9" stroke="#b5651d" stroke-width="3"/>
<circle cx="485" cy="122" r="20" fill="#6b7a6e"/>
<line x1="485" y1="122" x2="514" y2="122" stroke="#b5651d" stroke-width="2.5"/>
<text x="485" y="54" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#8b1e1e">Half-radius spool (0.5 R)</text>
<text x="485" y="198" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11.5" font-weight="700" fill="#8b1e1e">Same drag torque = 10.0 lb (2&times; pull!)</text>
<text x="20" y="218" font-family="system-ui,sans-serif" font-size="10.5" fill="#3d5242">Keep strike drag at 25%–33% of your weakest link (line or leader) so knots and line survive half-spool runs.</text>
</svg></div>'''


CHART_LBS = [4, 6, 8, 10, 12, 15, 20, 30, 40, 50, 65, 80, 130]


def install(pages, root, add):
    faq = [
        ('What percentage of fishing line strength should you set your reel drag to?', 'The standard baseline for most freshwater and saltwater angling is 25% to 33% of the breaking strength of your weakest link (either your mainline or your leader). For example, on 12 lb line, set drag between 3.0 lb (25%) and 4.0 lb (33%).'),
        ('Why should you set drag to your leader strength if your leader is lighter than your mainline?', 'Your tackle fails at its weakest point. If you spool 30 lb braided mainline tied to a 12 lb fluorocarbon leader, setting drag to 30 lb braid (7.5–10 lb) puts 62%–83% of the leader’s breaking strength on the knot before the fish even runs—set drag based on the 12 lb leader (3.0–4.0 lb) instead.'),
        ('How do you test fishing reel drag accurately with a scale?', 'Thread your line through every rod guide—not straight off the reel—attach the line end to a spring or digital hanging scale, hold the rod at a normal fighting angle (about 45 degrees), and pull steadily until line peels smoothly off the spool while reading the scale.'),
        ('Why does reel drag feel much heavier when a fish takes a long run?', 'A reel’s drag washers resist a fixed rotational torque (torque = force × spool radius). When a fast fish pulls off half the line radius, the lever arm drops in half, doubling the linear tension on your line and knots unless you back the drag off slightly.'),
        ('When should you use a lighter 20% drag setting instead of 33%?', 'Drop toward 20% when using light-wire treble hooks, soft-mouthed species (such as crappie, shad, or weakfish), or fast-running pelagic fish that take long runs down into the spool. Step up toward 30%–33% when pulling bass, snook, or reef fish away from docks, roots, or ledges.'),
        ('How should you store your fishing reel drag between trips?', 'Back the drag star or front drag knob down to light tension after each trip (and rinse saltwater reels lightly with fresh water while the drag is still snug before loosening). Leaving drag cranked tight in storage compresses drag washers and causes jerky startup tension.'),
    ]

    steps = [
        ('Identify the weakest link in your line-to-leader setup', 'Use the lower pound-test between your mainline and your leader—never calculate drag off 30 lb braid if you are fishing a 10 lb fluorocarbon leader.'),
        ('Pick your target percentage (20%, 25%, or 33%) in the calculator', 'Use 20% for light-wire hooks and soft mouths, 25% for balanced all-around strike drag, and 33% when turning fish out of heavy cover.'),
        ('Measure through the rigged rod guides with a scale', 'Pull steadily through all rod guides at a ~45-degree rod angle so guide friction is included in your reading.'),
        ('Account for long runs and back drag off for storage', 'Expect effective tension to climb as spool radius drops on long runs, and loosen your drag knob after rinsing and storing the reel.'),
    ]

    chart_rows = []
    for lb in CHART_LBS:
        d20 = lb * 0.20
        d25 = lb * 0.25
        d33 = lb / 3.0
        half_r = d25 * 2.0
        chart_rows.append(
            f'<tr><th scope="row">{lb} lb</th>'
            f'<td>{d20:.1f} lb ({d20 / 2.20462:.2f} kg)</td>'
            f'<td>{d25:.1f} lb ({d25 / 2.20462:.2f} kg)</td>'
            f'<td>{d33:.1f} lb ({d33 / 2.20462:.2f} kg)</td>'
            f'<td>{half_r:.1f} lb (at 25% base)</td></tr>'
        )

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Fishing reel drag setting calculator &amp; chart</h1>
<p class="tide-lead">Calculate exact reel drag tension in pounds, ounces, and kilograms using the 20%–33% breaking-strength rule, spool-radius torque physics, and <a href="''' + NIST_URL + '''">NIST</a> unit conversions—paired with <a href="''' + IGFA_URL + '''">IGFA line classes</a> and <a href="''' + NY_URL + '''">NYSDEC</a> / <a href="''' + NJ_URL + '''">NJDEP</a> tackle basics.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Drag calculator sections"><a href="#calculator">Drag calculator</a> · <a href="#physics">Spool-radius physics</a> · <a href="#drag-chart">4–130 lb chart</a> · <a href="#how-to-set">How to test drag</a> · <a href="#drag-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Set fishing reel strike drag to 25%–33% of your weakest line or leader breaking strength (20% for soft mouths or light wire hooks). Measure through every rod guide at 45 degrees using a scale; <a href="''' + IGFA_URL + '''">IGFA</a> line classes and <a href="''' + NIST_URL + '''">NIST</a> conversions guide the chart below.</p></aside>

<section id="calculator" class="fw-box" data-drag-tool>
<h2>Interactive fishing reel drag calculator</h2>
<p class="small">Enter the pound-test of the weakest line or leader in your setup, pick your drag percentage, and optionally test how effective drag rises when a fish empties part of your spool. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="drag-lb">Weakest line or leader (lb-test)</label><input id="drag-lb" type="number" step="1" min="2" max="200" value="15" data-drag-lb></div>
<div class="fw-field"><label for="drag-pct">Target drag setting (% of line)</label><select id="drag-pct" data-drag-pct>
<option value="20">20% — Light wire hooks / soft mouths / long runs</option>
<option value="25" selected>25% — Standard all-around strike drag</option>
<option value="30">30% — Firm pressure / moderate structure</option>
<option value="33">33% — Heavy cover / max safe strike setting</option>
</select></div>
<div class="fw-field"><label for="drag-radius">Remaining spool radius during run</label><select id="drag-radius" data-drag-radius>
<option value="1.0" selected>100% full spool (at the strike)</option>
<option value="0.75">75% spool radius (moderate run)</option>
<option value="0.60">60% spool radius (deep run)</option>
<option value="0.50">50% spool radius (half radius — 2&times; tension)</option>
</select></div>
</div>
<div class="fw-out" data-drag-output aria-live="polite"><p class="fw-res-main"><strong>Recommended strike drag (15 lb line @ 25%):</strong> 3.75 lb (60.0 oz / 1.70 kg)</p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-drag-print>Print reel drag setting chart</button></div>
<noscript><p class="small">Enable JavaScript for custom pound-test calculations, or read the complete 4–130 lb drag chart below.</p></noscript>
</section>
''' + tool_hero_figure('fishing-drag-calculator') + '''

<section id="physics"><h2>Why effective drag climbs as a fish runs</h2>
<p>Setting drag at 25%–33% at the start of the fight is not just for knot margin—it protects your line when a fast fish reduces the effective lever arm of your reel spool during a long run.</p>
''' + DRAG_SVG + '''</section>

<section id="drag-chart"><h2>Fishing reel drag setting chart (4 lb to 130 lb line)</h2>
<p>Calculations use 1 lb = 0.4535924 kg (NIST SP 811, Appendix B), which gives about 2.20462 lb per kg. Always base your drag on the weakest section between your reel spool and hook (usually your leader or terminal knot).</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Weakest line / leader</th><th>Light (20%)</th><th>Standard (25%)</th><th>Heavy cover (33%)</th><th>Effective pull at 50% radius</th></tr></thead><tbody>
''' + ''.join(chart_rows) + '''
</tbody></table></div></section>

<section id="how-to-set"><h2>How to set and test reel drag in 4 steps</h2>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Pair your drag setup with exact line conversions in our <a href="/tools/fishing-line-diameter-chart/">fishing line diameter chart</a>, calculate spool yardage in the <a href="/tools/fishing-line-spool-calculator/">line spool calculator</a>, tie stronger terminal knots in our <a href="/tools/fishing-knots/">fishing knots guide</a>, and match your blank rating on the <a href="/tools/fishing-rod-power-action-chart/">rod power &amp; action chart</a>.</p></section>

<section id="drag-faq"><h2>Fishing reel drag questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (5)</summary><ul class="field-sources">
<li><a href="''' + IGFA_URL + '''">International Game Fish Association (IGFA): International Angling Rules (line classes 1 kg–60 kg)</a></li>
<li><a href="''' + NIST_URL + '''">NIST SP 811: Metric / SI Unit Conversion Factors (1 lb = 0.4535924 kg, so 1 kg is about 2.20462 lb; 1 lb = 16 oz)</a></li>
<li><a href="''' + NY_URL + '''">NYSDEC: Beginners’ Guide to Freshwater Fishing — Reel &amp; Tackle Setup (PDF)</a></li>
<li><a href="''' + NJ_URL + '''">New Jersey DEP Fish &amp; Wildlife: Basic Fishing Booklet (PDF)</a></li>
<li><a href="''' + FWC_URL + '''">Florida FWC: Freshwater Fishing Tips &amp; Fish Handling Guidance</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Always check your rod blank’s maximum line rating and reel manufacturer’s maximum drag specification.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Fishing Reel Drag Setting Calculator',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive fishing reel drag setting calculator computing 20% to 33% breaking-strength tension in pounds, ounces, and kilograms plus half-spool drag rise.'
            },
            {
                '@type': 'Article',
                'headline': 'Fishing Reel Drag Setting Calculator & Chart: 25%–33% Rule & Spool Physics',
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'citation': [IGFA_URL, NIST_URL, NY_URL, NJ_URL, FWC_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'Fishing reel drag calculator & setting chart',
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
        'Fishing Reel Drag Calculator & Setting Chart | Castward',
        'Calculate exact fishing reel drag tension (20%–33% rule) in lbs, oz, and kg—plus how spool-radius drop increases drag on long runs.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fishing-drag.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
