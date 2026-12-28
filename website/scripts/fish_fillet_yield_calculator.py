"""FAO fish fillet yield calculator and FDA safe seafood cooler/cooking guide."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/fish-fillet-yield-calculator/'
REVIEWED = '2026-12-15'

FAO_MAIN_URL = 'https://www.fao.org/4/t0219e/T0219E00.htm'
FAO_P3_URL = 'https://www.fao.org/4/t0219e/T0219E03.htm'
FAO_P4_URL = 'https://www.fao.org/4/t0219e/T0219E04.htm'
FAO_P5_URL = 'https://www.fao.org/4/t0219e/T0219E05.htm'
FDA_SEAFOOD_URL = 'https://www.fda.gov/food/buy-store-serve-safe-food/selecting-and-serving-fresh-and-frozen-seafood-safely'
NIST_URL = 'https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:.85rem;margin-bottom:1rem}
.fw-field label{display:block;font-weight:600;font-size:.92rem;margin-bottom:.3rem;color:#1b2a1f}
.fw-field select,.fw-field input{width:100%;padding:.6rem .7rem;border:1px solid #b8c2a8;border-radius:8px;font-size:1rem;background:#fff;color:#1b2a1f;box-sizing:border-box}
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


YIELD_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 226" role="img" aria-label="Diagram showing FAO whole-fish to skinless-fillet yield ranges and FDA safe seafood storage at 40 degrees F and cooking at 145 degrees F">
<rect width="680" height="226" rx="10" fill="#fbfcf8"/>
<text x="20" y="25" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">FAO Skinless Fillet Yield Ranges &amp; FDA Safe Handling Temperatures</text>
<!-- Bar 1: Groundfish -->
<text x="20" y="54" font-family="system-ui,sans-serif" font-size="11.5" font-weight="600" fill="#1b2a1f">Cod, Whiting &amp; Haddock</text>
<rect x="205" y="40" width="440" height="20" rx="5" fill="#e8ece2"/>
<rect x="205" y="40" width="154" height="20" rx="5" fill="#2e6f5b"/>
<text x="368" y="54" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#1b4d3e">30%–35% skinless fillet (41%–49% edible)</text>
<!-- Bar 2: Salmon & Tuna -->
<text x="20" y="84" font-family="system-ui,sans-serif" font-size="11.5" font-weight="600" fill="#1b2a1f">Pacific Salmon &amp; Skipjack</text>
<rect x="205" y="70" width="440" height="20" rx="5" fill="#e8ece2"/>
<rect x="205" y="70" width="215" height="20" rx="5" fill="#1b4d3e"/>
<text x="428" y="84" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#1b4d3e">46%–50% skinless fillet (62% edible)</text>
<!-- Bar 3: Mackerel / Seerfish -->
<text x="20" y="114" font-family="system-ui,sans-serif" font-size="11.5" font-weight="600" fill="#1b2a1f">Mackerel &amp; Seerfish</text>
<rect x="205" y="100" width="440" height="20" rx="5" fill="#e8ece2"/>
<rect x="205" y="100" width="242" height="20" rx="5" fill="#245c4b"/>
<text x="455" y="114" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#1b4d3e">46%–57% skinless fillet (57%–67% edible)</text>
<!-- FDA Cold Chain Boxes -->
<rect x="20" y="138" width="202" height="62" rx="8" fill="#e6f2ec" stroke="#1b4d3e" stroke-width="1.8"/>
<text x="32" y="158" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b4d3e">Store at &le; 40&deg;F (4&deg;C)</text>
<text x="32" y="175" font-family="system-ui,sans-serif" font-size="10.5" fill="#1b2a1f">Use within 2 days or freeze</text>
<text x="32" y="190" font-family="system-ui,sans-serif" font-size="10" fill="#3d5242">FDA refrigerator rule</text>
<rect x="238" y="138" width="204" height="62" rx="8" fill="#fdf4e3" stroke="#b5651d" stroke-width="1.8"/>
<text x="250" y="158" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#8a5300">2-Hour Max Unchilled (1 hr &gt; 90&deg;F)</text>
<text x="250" y="175" font-family="system-ui,sans-serif" font-size="10.5" fill="#1b2a1f">Out of the fridge: 2 hr at most</text>
<text x="250" y="190" font-family="system-ui,sans-serif" font-size="10" fill="#3d5242">Chill on ice immediately</text>
<rect x="458" y="138" width="202" height="62" rx="8" fill="#fbe9e7" stroke="#8b1e1e" stroke-width="1.8"/>
<text x="470" y="158" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#8b1e1e">Cook to 145&deg;F (63&deg;C)</text>
<text x="470" y="175" font-family="system-ui,sans-serif" font-size="10.5" fill="#1b2a1f">Internal temperature (FDA)</text>
<text x="470" y="190" font-family="system-ui,sans-serif" font-size="10" fill="#3d5242">Fish flesh clear, flakes with a fork</text>
<text x="20" y="216" font-family="system-ui,sans-serif" font-size="10" fill="#3d5242">Sources: FAO Fisheries Technical Paper 309 (Torry Research Station) &amp; FDA Selecting and Serving Fresh and Frozen Seafood Safely.</text>
</svg></div>'''


# Selected values from FAO Fisheries Technical Paper 309 (T0219E03, T0219E04, T0219E05)
# (id, label, scientific, skinless_pct, edible_pct, fao_url, castward_species_link_or_None)
FAO_YIELDS = [
    ('pacific-salmon', 'Pacific salmon (Chinook, coho, sockeye, pink, chum)', 'Oncorhynchus spp.', 50, 62, FAO_P5_URL, '/species/chinook-salmon/'),
    ('atlantic-mackerel', 'Atlantic mackerel', 'Scomber scombrus', 54, 61, FAO_P3_URL, '/species/atlantic-mackerel/'),
    ('chub-mackerel', 'Chub mackerel (Pacific mackerel)', 'Scomber japonicus', 46, 57, FAO_P3_URL, '/species/pacific-chub-mackerel/'),
    ('seerfish', 'Seerfish (king & Spanish mackerel group)', 'Scomberomorus spp.', 57, 67, FAO_P5_URL, '/species/king-mackerel/'),
    ('skipjack-tuna', 'Skipjack tuna', 'Katsuwonus pelamis', 46, 62, FAO_P5_URL, '/species/skipjack-tuna/'),
    ('yellowfin-tuna', 'Tunas (FAO group value)', 'Thunnus spp.', 30, 58, FAO_P5_URL, '/species/yellowfin-tuna/'),
    ('pacific-cod', 'Pacific cod', 'Gadus macrocephalus', 30, 41, FAO_P4_URL, '/species/pacific-cod/'),
    ('haddock', 'Haddock', 'Melanogrammus aeglefinus', 35, 48, FAO_P4_URL, '/species/haddock/'),
    ('alaska-pollock', 'Alaska pollock', 'Gadus chalcogrammus', 36, 41, FAO_P3_URL, None),
    ('saithe', 'Saithe (pollock / coalfish)', 'Pollachius virens', 34, 47, FAO_P5_URL, None),
    ('whiting', 'Whiting', 'Merlangius merlangus', 32, 49, FAO_P5_URL, '/species/whiting/'),
    ('common-carp', 'Common carp', 'Cyprinus carpio', 36, 54, FAO_P3_URL, '/species/common-carp/'),
    ('flathead-mullet', 'Flathead mullet', 'Mugil cephalus', 34, 50, FAO_P4_URL, None),
    ('atlantic-redfish', 'Atlantic redfish (ocean perch group)', 'Sebastes spp.', 29, 45, FAO_P3_URL, None),
    ('pacific-herring', 'Pacific herring', 'Clupea pallasii', 52, 60, FAO_P4_URL, None),
]


def install(pages, root, add):
    faq = [
        ('What percentage of a whole fish becomes skinless fillets?', 'In FAO Fisheries Technical Paper 309 (Torry Research Station), selected skinless fillet yields from whole round weight range from about 29%–36% for lean groundfish like Pacific cod (30%), whiting (32%), haddock (35%), and Alaska pollock (36%), up to 46%–57% for streamlined pelagics and salmonids like skipjack tuna (46%), Pacific salmon (50%), Atlantic mackerel (54%), and seerfishes (57%).'),
        ('What is the difference between skinless fillet yield and total edible flesh in FAO Paper 309?', 'FAO Paper 309 gives two selected values for each species: skinless fillets and edible flesh, both as a percentage of whole fish weight. Edible flesh is the larger number. FAO notes that the original studies seldom say exactly how a fillet was prepared and trimmed, and it prints tentative values in square brackets. For example, FAO lists Pacific salmon at a tentative 50% skinless fillet and 62% edible flesh.'),
        ('How cold should my refrigerator or cooler keep fresh fish?', 'The FDA advises storing fresh seafood at 40°F (4°C) or below and using it within 2 days, or wrapping it tightly in plastic, foil, or moisture-proof paper and freezing it.'),
        ('How long can raw or cooked fish stay unrefrigerated?', 'The FDA states never to leave seafood or other perishable food out of the refrigerator for more than 2 hours, or for more than 1 hour when temperatures are above 90°F.'),
        ('What is the FDA safe internal cooking temperature for fish?', 'The FDA recommends cooking most seafood to an internal temperature of 145°F (63°C), checked with a food thermometer. Without a thermometer, the FDA says fish is done when the flesh is clear and separates easily with a fork.'),
        ('Can I check mercury safety before deciding how many servings to keep?', 'Yes. Use Castward’s FDA & EPA Fish Mercury Safe-Eating Chart to verify Best Choices, Good Choices, Choices to Avoid, and the 1-serving rule for locally caught fish with no waterbody advisory.'),
    ]

    steps = [
        ('Weigh the whole fish or estimate live weight first', 'Use a scale—or estimate weight from length and girth on Castward’s fish weight calculator—before cleaning (check first whether your fishery requires fish to stay whole until you are ashore).'),
        ('Select the closest species from the FAO Paper 309 table', 'Choose the matching species to apply FAO’s selected skinless fillet percentage and total edible flesh percentage.'),
        ('Chill the catch immediately at or below 40°F (4°C)', 'Never leave fish unchilled for more than 2 hours (1 hour above 90°F); store cleaned fillets at 40°F or below and cook within 2 days or freeze tightly wrapped.'),
        ('Cook fillets to an internal temperature of 145°F (63°C)', 'Confirm doneness with a food thermometer and match raw portion sizes to the FDA/EPA weekly mercury guide.'),
    ]

    select_opts = []
    table_rows = []
    for sid, label, sci, sk, ed, furl, sp_link in FAO_YIELDS:
        select_opts.append(f'<option value="{E(sid)}" data-skinless="{sk}" data-edible="{ed}">{E(label)} — {sk}% fillet / {ed}% edible</option>')
        name_html = f'<a href="{sp_link}">{E(label)}</a>' if sp_link else E(label)
        table_rows.append(
            f'<tr><th scope="row">{name_html} <em>({E(sci)})</em></th><td>{sk}%</td><td>{ed}%</td>'
            f'<td><a href="{furl}">FAO Paper 309</a></td></tr>'
        )

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>Fish fillet yield calculator &amp; cooler care guide</h1>
<p class="tide-lead">Calculate expected skinless fillet weight, total edible flesh, and 4-oz adult raw servings from whole-fish weight using <a href="''' + FAO_MAIN_URL + '''">FAO Fisheries Technical Paper 309</a> recovery benchmarks and <a href="''' + FDA_SEAFOOD_URL + '''">FDA safe seafood storage rules</a>.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Fish fillet yield sections"><a href="#yield-calc">Fillet yield calculator</a> · <a href="#yield-chart">FAO species yield table</a> · <a href="#fda-care">FDA cooler &amp; cooking rules</a> · <a href="#how-to-yield">4-step workflow</a> · <a href="#yield-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Per <a href="''' + FAO_MAIN_URL + '''">FAO Fisheries Technical Paper 309</a>, skinless fillet yield from whole fish runs about 29%–36% for lean groundfish (cod, haddock, pollock) and 46%–57% for Pacific salmon, skipjack tuna, and mackerel. Follow <a href="''' + FDA_SEAFOOD_URL + '''">FDA rules</a>: chill at or below 40&deg;F within 2 hours (1 hour over 90&deg;F) and cook to 145&deg;F.</p></aside>

<section id="yield-calc" class="fw-box" data-yield-tool>
<h2>Interactive FAO fish fillet yield calculator</h2>
<p class="small">Select a species from FAO Fisheries Technical Paper 309 and enter whole (round) fish weight in pounds or kilograms. Uses NIST SP 811 unit conversions (1 lb = 0.4535924 kg, 1 oz = 28.34952 g). Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="fy-species">Fish species (FAO Paper 309)</label><select id="fy-species" data-fy-species>
''' + '\n'.join(select_opts) + '''
</select></div>
<div class="fw-field"><label for="fy-weight">Whole (round) fish weight</label><input id="fy-weight" type="number" min="0.2" max="1000" step="0.1" value="10" data-fy-weight></div>
<div class="fw-field"><label for="fy-unit">Weight unit</label><select id="fy-unit" data-fy-unit>
<option value="lb" selected>Pounds (lb)</option>
<option value="kg">Kilograms (kg)</option>
</select></div>
</div>
<div class="fw-out" data-fy-output aria-live="polite"><p class="fw-res-main"><strong>10.0 lb whole Pacific salmon:</strong> ~5.00 lb (2.27 kg / 80 oz) skinless fillets (50% FAO yield) · ~6.20 lb (2.81 kg) total edible flesh (62%).</p><p class="fw-res-sub">Equals roughly <strong>20.0 adult 4-oz raw servings</strong> from skinless fillets. Store at or below 40&deg;F (4&deg;C) and cook to 145&deg;F (63&deg;C).</p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-fy-print>Print fillet yield chart</button></div>
<noscript><p class="small">Enable JavaScript for live calculations, or multiply whole weight by the FAO percentage in the table below.</p></noscript>
</section>
''' + tool_hero_figure('fish-fillet-yield-calculator') + '''

<section id="yield-chart"><h2>FAO Fisheries Technical Paper 309 fillet &amp; edible yield table</h2>
<p>Every percentage below is taken from the selected-value monographs in <a href="''' + FAO_MAIN_URL + '''">FAO Fisheries Technical Paper 309</a> (Torry Research Station). FAO marks six of these values as tentative (printed in square brackets in the paper): the skinless fillet values for Pacific salmon, skipjack tuna, tunas and Pacific herring, and the edible flesh values for common carp and whiting. The tuna fillet value comes from one albacore figure. Actual angler recovery varies with fish spawning condition, trim style (skin-on vs skinless, pin-bones removed), and knife technique.</p>
''' + YIELD_SVG + '''
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Fish species</th><th>Skinless fillet yield</th><th>Total edible flesh</th><th>Primary source</th></tr></thead><tbody>
''' + ''.join(table_rows) + '''
</tbody></table></div></section>

<section id="fda-care"><h2>FDA cold-chain storage &amp; safe cooking thresholds</h2>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Handling stage</th><th>Official FDA threshold</th><th>Practical angler rule</th></tr></thead><tbody>
<tr><th scope="row">Unrefrigerated time limit</th><td>Maximum 2 hours (1 hour above 90&deg;F)</td><td>Never leave harvested fish or fillets out of ice/refrigeration for more than 2 hours, or 1 hour in heat above 90&deg;F.</td></tr>
<tr><th scope="row">Refrigerator / cooler storage</th><td>40&deg;F (4&deg;C) or below</td><td>Store fresh fish at &le;40&deg;F and eat within 2 days, or wrap tightly and freeze.</td></tr>
<tr><th scope="row">Internal cooking temperature</th><td>145&deg;F (63&deg;C)</td><td>Cook fish to 145&deg;F internal temperature; without a thermometer, fish is done when the flesh is clear and separates easily with a fork.</td></tr>
<tr><th scope="row">Cross-contamination</th><td>Separate raw &amp; cooked</td><td>Wash boards, fillet knives, and hands with hot soapy water after cleaning raw fish.</td></tr>
</tbody></table></div></section>

<section id="how-to-yield"><h2>How to estimate yield and keep fish fresh in 4 steps</h2>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Pair this tool with Castward’s <a href="/tools/fish-mercury-safe-eating-chart/">FDA fish mercury safe-eating chart</a>, <a href="/tools/how-to-measure-a-fish/">fish measurement guide</a>, and <a href="/tools/fish-weight-calculator/">fish weight calculator</a>.</p></section>

<section id="yield-faq"><h2>Fish fillet yield and storage questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (6)</summary><ul class="field-sources">
<li><a href="''' + FAO_MAIN_URL + '''">FAO Fisheries Technical Paper 309: Yield and Nutritional Value of the Commercially More Important Fish Species (Overview)</a></li>
<li><a href="''' + FAO_P3_URL + '''">FAO Paper 309 Part 3 (T0219E03): Alaska Pollock, Atlantic Mackerel, Chub Mackerel, Common Carp, Atlantic Redfish</a></li>
<li><a href="''' + FAO_P4_URL + '''">FAO Paper 309 Part 3 (T0219E04): Haddock, Flathead Mullet, Pacific Cod, Pacific Herring</a></li>
<li><a href="''' + FAO_P5_URL + '''">FAO Paper 309 Part 3 (T0219E05): Pacific Salmon, Saithe, Seerfishes, Skipjack Tuna, Whiting, Yellowfin &amp; Bluefin Tuna</a></li>
<li><a href="''' + FDA_SEAFOOD_URL + '''">U.S. Food and Drug Administration (FDA): Selecting and Serving Fresh and Frozen Seafood Safely (40&deg;F storage, 2-hour rule, 145&deg;F cooking)</a></li>
<li><a href="''' + NIST_URL + '''">NIST SP 811, Appendix B.8: Mass Conversion Factors (1 lb = 0.4535924 kg; 1 oz = 28.34952 g)</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Check state and federal rules before filleting fish on boats or shorelines where whole-fish transport is required for size inspection.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward FAO Fish Fillet Yield & Cooler Storage Calculator',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'UtilitiesApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive calculator using FAO Fisheries Technical Paper 309 species yields, NIST mass factors, and FDA 40 F / 145 F safe seafood handling rules.'
            },
            {
                '@type': 'Article',
                'headline': 'Fish Fillet Yield Calculator & Cooler Care Guide (FAO)',
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'citation': [FAO_MAIN_URL, FAO_P3_URL, FAO_P4_URL, FAO_P5_URL, FDA_SEAFOOD_URL, NIST_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'Fish fillet yield calculator & cooler care guide',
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
        'Fish Fillet Yield Calculator & Cooler Care Guide (FAO)',
        'Calculate fish fillet weight, edible yield, and 4-oz raw servings from whole weight with FAO Paper 309 percentages and FDA 40°F storage & 145°F cooking rules.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fish-fillet-yield.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
