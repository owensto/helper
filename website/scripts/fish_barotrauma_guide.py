"""Fish barotrauma depth-pressure calculator and US agency descending device rules."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/fish-barotrauma-descending-guide/'
REVIEWED = '2026-12-16'

ECFR_SA_URL = 'https://www.ecfr.gov/current/title-50/chapter-VI/part-622/subpart-I/section-622.188'
ECFR_GULF_URL = 'https://www.ecfr.gov/current/title-50/chapter-VI/part-622/subpart-B/section-622.30'
FWC_URL = 'https://myfwc.com/fishing/saltwater/recreational/gear-rules/'
ODFW_PDF_URL = 'https://myodfw.com/sites/default/files/2025-11/26_Fish_regs.pdf'
ODFW_RECOMP_URL = 'https://myodfw.com/articles/rockfish-recompression'
ADFG_URL = 'https://www.adfg.alaska.gov/index.cfm?adfg=fishingRockfish.main'
NIST_URL = 'https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:.85rem;margin-bottom:1rem}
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


BARO_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 244" role="img" aria-label="Hydrostatic pressure and swim bladder gas expansion diagram from surface to 180 feet (30 fathoms)">
<rect width="680" height="244" rx="10" fill="#fbfcf8"/>
<text x="20" y="26" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">Why Deepwater Fish Suffer Barotrauma: Hydrostatic Pressure &amp; Gas Expansion</text>
<rect x="20" y="42" width="120" height="162" rx="8" fill="#e9f4f8" stroke="#2c6b82" stroke-width="1.5"/>
<text x="80" y="64" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b4d3e">Surface (0 ft)</text>
<text x="80" y="82" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">1.0 atm</text>
<circle cx="80" cy="134" r="12" fill="#2e6f5b"/>
<text x="80" y="190" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#1b2a1f">1.0&times; baseline vol.</text>
<rect x="150" y="42" width="120" height="162" rx="8" fill="#d9edf5" stroke="#2c6b82" stroke-width="1.5"/>
<text x="210" y="64" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b4d3e">33 ft (5.5 fm)</text>
<text x="210" y="82" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">2.0 atm</text>
<circle cx="210" cy="134" r="17" fill="#3a7d66"/>
<text x="210" y="190" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#1b2a1f">2.0&times; gas expansion</text>
<rect x="280" y="42" width="120" height="162" rx="8" fill="#c6e3ef" stroke="#2c6b82" stroke-width="1.5"/>
<text x="340" y="64" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#8a5300">66 ft (11 fm)</text>
<text x="340" y="82" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">3.0 atm</text>
<circle cx="340" cy="134" r="22" fill="#b5651d"/>
<text x="340" y="190" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#8a5300">3.0&times; gas expansion</text>
<rect x="410" y="42" width="120" height="162" rx="8" fill="#b4d8e8" stroke="#2c6b82" stroke-width="1.5"/>
<text x="470" y="64" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#8b1e1e">100 ft (16.7 fm)</text>
<text x="470" y="82" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">4.0 atm</text>
<circle cx="470" cy="134" r="28" fill="#a83232"/>
<text x="470" y="190" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#8b1e1e">4.0&times; gas expansion</text>
<rect x="540" y="42" width="120" height="162" rx="8" fill="#a1cde0" stroke="#2c6b82" stroke-width="1.5"/>
<text x="600" y="64" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#8b1e1e">180 ft (30 fm)</text>
<text x="600" y="82" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">6.5 atm</text>
<circle cx="600" cy="134" r="35" fill="#8b1e1e"/>
<text x="600" y="190" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" fill="#8b1e1e">6.5&times; gas expansion</text>
<text x="20" y="226" font-family="system-ui,sans-serif" font-size="10.5" fill="#3d5242">Boyle’s Law: ambient seawater pressure rises ~1 atm per 33 ft (10 m). Recompressing with a descending device reverses gas expansion at depth.</text>
</svg></div>'''


DEPTH_ROWS_FT = [30, 50, 66, 90, 100, 120, 150, 180, 240, 300]


def install(pages, root, add):
    faq = [
        ('What is fish barotrauma and what are its visible signs?', 'Barotrauma is a pressure-related injury caused when gases inside a deepwater fish’s swim bladder expand as the fish is reeled up toward the surface. Oregon ODFW lists visible signs as a swollen body, the stomach or esophagus protruding into the mouth, and distended or bulging eyes (“pop-eye”).'),
        ('How much does swim-bladder gas expand when a fish is reeled up from depth?', 'By Boyle’s Law, ambient seawater pressure increases by about 1 atmosphere for every 33 feet (10 meters) of depth. A fish brought from 66 feet (3 atm) to the surface (1 atm) experiences roughly a 3× gas-volume expansion; from 180 feet (30 fathoms, ~6.5 atm), gas expands roughly 6.5×.'),
        ('Does recompression with a descending device actually improve rockfish survival?', 'Yes. The Alaska Department of Fish and Game (ADF&G) rockfish conservation page reports 98% yelloweye rockfish survival when released at depth with a deepwater release device compared with 22% survival when released at the surface.'),
        ('What are the federal descending-device rules for South Atlantic snapper-grouper?', 'Under 50 CFR § 622.188(a)(4), vessels fishing for or possessing South Atlantic snapper-grouper in federal waters must have at least one descending device on board and ready for use, attached to a minimum 16-ounce (454-gram) weight and a minimum 60-foot (18.3-meter) length of line.'),
        ('What are the Oregon and Florida state rules for descending devices?', 'Under the 2026 Oregon Sport Fishing Regulations, every vessel fishing for or possessing ocean groundfish or Pacific halibut must carry a functional descending device on board and use it on any rockfish released seaward of the 30-fathom (180 ft) regulatory line. Under Florida FWC rules (effective April 1, 2023), vessels fishing for reef fish in Florida Gulf and Atlantic state waters must have a descending device or venting tool rigged and ready for use.'),
        ('What happened to the federal Gulf DESCEND Act requirement in 50 CFR § 622.30(c)?', 'The text of 50 CFR § 622.30(c) specifies that the Gulf reef fish DESCEND Act paragraph was effective until January 14, 2026, while non-stainless steel circle hooks (natural bait) and a blunt dehooking device remain permanent under § 622.30(a)–(b). Always verify current Gulf federal fishery bulletins and Florida state rules before offshore trips.'),
    ]

    steps = [
        ('Identify barotrauma signs immediately after unhooking', 'Check for bloated abdomen, bulging eyes, or a stomach protruding into the mouth—never puncture bulging eyes or an everted stomach.'),
        ('Attach the fish securely to a rigged descending device', 'Clip a pressure-activated jaw clamp to the lower lip, hook an inverted barbless descender through the thin membrane behind the lower lip, or place the fish in a weighted release crate.'),
        ('Lower the fish smoothly back toward capture depth', 'Use enough weight (at least 16 oz / 454 g in South Atlantic federal snapper-grouper waters) to overcome positive buoyancy and return the fish rapidly to depth so gases recompress.'),
        ('Release at target depth and retrieve the device', 'Allow a pressure-activated clamp to open automatically at its set depth, or give a firm upward tug on an inverted barbless descender once the fish reaches target depth.'),
    ]

    depth_rows = []
    for ft in DEPTH_ROWS_FT:
        fm = ft / 6.0
        m = ft * 0.3048
        atm = 1.0 + (ft / 33.0)
        depth_rows.append(
            f'<tr><th scope="row">{ft} ft</th><td>{fm:.1f} fathoms</td><td>{m:.1f} m</td><td>{atm:.2f} atm</td><td>{atm:.2f}&times; surface volume</td></tr>'
        )

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Fish barotrauma depth calculator &amp; descending device rules</h1>
<p class="tide-lead">Calculate hydrostatic pressure and swim-bladder gas expansion by capture depth (feet, fathoms, or meters) and check official US descending-device rules from <a href="''' + ECFR_SA_URL + '''">50 CFR &sect; 622.188</a>, <a href="''' + FWC_URL + '''">Florida FWC</a>, <a href="''' + ODFW_PDF_URL + '''">Oregon ODFW</a>, and <a href="''' + ADFG_URL + '''">Alaska ADF&amp;G</a>.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Barotrauma guide sections"><a href="#calculator">Depth calculator</a> · <a href="#pressure-chart">Depth-pressure chart</a> · <a href="#agency-rules">US agency rules</a> · <a href="#how-to-descend">How to descend a fish</a> · <a href="#baro-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Seawater pressure increases by roughly 1 atmosphere (atm) every 33 feet, expanding swim-bladder gas proportionally when deepwater fish surface. South Atlantic (<a href="''' + ECFR_SA_URL + '''">50 CFR &sect; 622.188</a>), <a href="''' + ODFW_PDF_URL + '''">Oregon ODFW</a>, and <a href="''' + ADFG_URL + '''">Alaska ADF&amp;G</a> require descending devices, <a href="''' + FWC_URL + '''">Florida FWC</a> allows a descender or venting tool, and Gulf <a href="''' + ECFR_GULF_URL + '''">50 CFR &sect; 622.30(c)</a> lists a Jan 14, 2026 sunset.</p></aside>

<section id="calculator" class="fw-box" data-baro-tool>
<h2>Interactive barotrauma depth-pressure &amp; rules checker</h2>
<p class="small">Enter capture depth in feet, fathoms, or meters and pick your fishing region to compute ambient pressure, Boyle’s Law gas expansion ratio, and applicable descending-device requirements. Runs offline.</p>
<div class="fw-grid">
<div class="fw-field"><label for="baro-depth">Capture depth</label><input id="baro-depth" type="number" step="5" min="10" max="1500" value="120" data-baro-depth></div>
<div class="fw-field"><label for="baro-unit">Depth unit</label><select id="baro-unit" data-baro-unit>
<option value="ft" selected>Feet (ft)</option>
<option value="fm">Fathoms (1 fathom = 6 ft)</option>
<option value="m">Meters (m)</option>
</select></div>
<div class="fw-field"><label for="baro-region">US coastal region</label><select id="baro-region" data-baro-region>
<option value="sa" selected>South Atlantic Federal (50 CFR &sect; 622.188 — snapper-grouper)</option>
<option value="fl">Florida State Waters (FWC — Gulf &amp; Atlantic reef fish)</option>
<option value="gulf">Gulf Federal Waters (50 CFR &sect; 622.30 — reef fish)</option>
<option value="or">Oregon Ocean (ODFW 2026 — groundfish &amp; halibut)</option>
<option value="ak">Alaska Saltwater (ADF&amp;G — rockfish deepwater release)</option>
</select></div>
</div>
<div class="fw-out" data-baro-output aria-live="polite"><p class="fw-res-main"><strong>120 ft (20.0 fathoms / 36.6 m):</strong> 4.64 atm ambient pressure — 4.64&times; swim-bladder gas expansion at the surface.</p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-baro-print>Print barotrauma &amp; descending guide</button></div>
<noscript><p class="small">Enable JavaScript for custom depth calculations, or check the static depth-pressure and US agency rules tables below.</p></noscript>
</section>
''' + tool_hero_figure('fish-barotrauma-descending-guide') + '''

<section id="pressure-chart"><h2>Depth, hydrostatic pressure &amp; swim-bladder expansion chart</h2>
<p>Conversions use exact <a href="''' + NIST_URL + '''">NIST SP 811</a> units (1 fathom = 6 ft; 1 ft = 0.3048 m). Seawater pressure increases by roughly 1 atmosphere (atm) every 33 feet (~10 meters).</p>
''' + BARO_SVG + '''
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Depth (ft)</th><th>Fathoms</th><th>Meters</th><th>Ambient pressure</th><th>Gas expansion at surface (Boyle’s Law)</th></tr></thead><tbody>
''' + ''.join(depth_rows) + '''
</tbody></table></div></section>

<section id="agency-rules"><h2>Official US descending-device &amp; reef release rules</h2>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Jurisdiction</th><th>Carriage &amp; hardware rule</th><th>Usage / survival note</th><th>Primary source</th></tr></thead><tbody>
<tr><th scope="row">South Atlantic Federal (EEZ)</th><td>At least 1 descending device on board and ready for use while fishing for or possessing snapper-grouper; minimum 16 oz (454 g) weight and minimum 60 ft (18.3 m) line; plus blunt dehooking device &amp; non-offset non-stainless circle hooks (natural bait north of 28&deg; N)</td><td>Permanent federal gear rule for snapper-grouper</td><td><a href="''' + ECFR_SA_URL + '''">50 CFR &sect; 622.188</a></td></tr>
<tr><th scope="row">Florida State Waters (Gulf &amp; Atlantic)</th><td>Descending device or venting tool rigged and ready for use (effective April 1, 2023), plus dehooking device and non-stainless circle hooks (natural bait)</td><td>Applies to vessels targeting state-waters reef fish (snappers, groupers, amberjacks, triggerfish, hogfish, sea bass, porgy, tilefish)</td><td><a href="''' + FWC_URL + '''">Florida FWC Gear Rules</a></td></tr>
<tr><th scope="row">Gulf Federal Waters (EEZ)</th><td>Non-stainless circle hooks (natural bait) and blunt dehooking device required; DESCEND Act paragraph &sect; 622.30(c) for rigged descending device/venting tool states an effective end date of January 14, 2026</td><td>Verify current NOAA Southeast Fishery Bulletins and state rules before offshore Gulf trips</td><td><a href="''' + ECFR_GULF_URL + '''">50 CFR &sect; 622.30</a></td></tr>
<tr><th scope="row">Oregon Ocean Waters</th><td>Every vessel fishing for or possessing groundfish (bottomfish) or Pacific halibut in the ocean must carry a functional descending device on board</td><td>Mandatory use on any rockfish released seaward of the 30-fathom (180 ft) regulatory line</td><td><a href="''' + ODFW_PDF_URL + '''">ODFW 2026 Regs PDF</a></td></tr>
<tr><th scope="row">Alaska Saltwater (Rockfish)</th><td>Deepwater release mechanism carried and used for released rockfish</td><td>ADF&amp;G reports 98% yelloweye rockfish survival when released at depth vs 22% when released at the surface</td><td><a href="''' + ADFG_URL + '''">ADF&amp;G Rockfish Conservation</a></td></tr>
</tbody></table></div></section>

<section id="how-to-descend"><h2>How to descend a deepwater fish in 4 steps</h2>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Pair deepwater release gear with compliant circle hooks from the <a href="/tools/fishing-hook-size-chart/">fishing hook size &amp; circle-hook chart</a>, verify legal harvest lengths in the <a href="/tools/how-to-measure-a-fish/">fish measurement guide</a>, and check reef species like <a href="/species/mutton-snapper/">mutton snapper</a>, <a href="/species/greater-amberjack/">greater amberjack</a>, and <a href="/species/brown-rockfish/">brown rockfish</a>.</p></section>

<section id="baro-faq"><h2>Barotrauma and descending device questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (6)</summary><ul class="field-sources">
<li><a href="''' + ECFR_SA_URL + '''">Electronic Code of Federal Regulations: 50 CFR &sect; 622.188 (South Atlantic Snapper-Grouper Required Gear &amp; Descending Device Specs)</a></li>
<li><a href="''' + ECFR_GULF_URL + '''">Electronic Code of Federal Regulations: 50 CFR &sect; 622.30 (Gulf Reef Fish Required Gear &amp; DESCEND Act Statutory Effective Dates)</a></li>
<li><a href="''' + FWC_URL + '''">Florida Fish and Wildlife Conservation Commission (FWC): Reef Fish Gear Rules</a></li>
<li><a href="''' + ODFW_PDF_URL + '''">Oregon Department of Fish and Wildlife (ODFW): 2026 Oregon Sport Fishing Regulations (PDF)</a></li>
<li><a href="''' + ODFW_RECOMP_URL + '''">Oregon Department of Fish and Wildlife (ODFW): Rockfish Recompression &amp; Barotrauma Signs</a></li>
<li><a href="''' + ADFG_URL + '''">Alaska Department of Fish and Game (ADF&amp;G): Rockfish Conservation &amp; Deepwater Release Survival</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Check state marine agency bulletins for seasonal depth closures and current federal reef-fish gear updates.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward Fish Barotrauma Depth Calculator & Descending Device Guide',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive fish barotrauma hydrostatic pressure and gas-expansion calculator paired with official US federal and state descending-device requirements.'
            },
            {
                '@type': 'Article',
                'headline': 'Fish Barotrauma Depth Calculator & US Descending Device Rules',
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'citation': [ECFR_SA_URL, ECFR_GULF_URL, FWC_URL, ODFW_PDF_URL, ODFW_RECOMP_URL, ADFG_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'Fish barotrauma depth calculator & descending device guide',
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
        'Fish Barotrauma Depth Calculator & Descending Device Map',
        'Calculate fish barotrauma hydrostatic pressure & swim-bladder gas expansion by depth, plus 50 CFR 622.188, Florida FWC, Oregon ODFW & Alaska ADF&G rules.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fish-barotrauma.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
