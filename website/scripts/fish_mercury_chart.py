"""FDA/EPA fish mercury safe-eating chart and weekly serving-size calculator."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/fish-mercury-safe-eating-chart/'
REVIEWED = '2026-12-15'

FDA_URL = 'https://www.fda.gov/food/consumers/advice-about-eating-fish'
EPA_URL = 'https://www.epa.gov/choose-fish-and-shellfish-wisely/epa-fda-advice-about-eating-fish-and-shellfish'
NIST_URL = 'https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.fw-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:.85rem;margin-bottom:1rem}
.fw-field label{display:block;font-weight:600;font-size:.92rem;margin-bottom:.3rem;color:#1b2a1f}
.fw-field select,.fw-field input{width:100%;padding:.6rem .7rem;border:1px solid #b8c2a8;border-radius:8px;font-size:1rem;background:#fff;color:#1b2a1f;box-sizing:border-box}
.fw-out{background:#fff;border:1px solid #cad3bc;border-radius:10px;padding:1rem;margin-top:.75rem}
.fw-res-main{font-size:1.1rem;color:#163020;margin-bottom:.35rem}
.fw-res-sub{font-size:.94rem;color:#3d5242;margin:.25rem 0 0}
.fw-actions{display:flex;flex-wrap:wrap;gap:.65rem;margin-top:.85rem}
.fw-svg-wrap{background:#fff;border:1px solid #d7dccb;border-radius:12px;padding:1rem;margin:1rem 0;overflow-x:auto}
.fw-svg-wrap svg{max-width:100%;height:auto;display:block;margin:0 auto}
.tier-best{color:#1b4d3e;font-weight:700}
.tier-good{color:#8a5300;font-weight:700}
.tier-avoid{color:#8b1e1e;font-weight:700}
.geo-answer-box{background:#eef3e7;border-left:4px solid #173a2f;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#1b2a1f;line-height:1.55}
@media print{.site-header,.site-footer,.field-local-nav,.fw-actions{display:none!important}}
''' + TOOL_HERO_CSS + '''
</style>'''


MERCURY_SVG = '''<div class="fw-svg-wrap"><svg viewBox="0 0 680 236" role="img" aria-label="Diagram of FDA and EPA weekly fish mercury tiers and age-based raw serving sizes from 1 ounce to 4 ounces">
<rect width="680" height="236" rx="10" fill="#fbfcf8"/>
<text x="20" y="26" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">FDA &amp; EPA Advice About Eating Fish: Weekly Tiers &amp; Raw Serving Sizes</text>
<rect x="20" y="42" width="205" height="84" rx="8" fill="#e6f2ec" stroke="#1b4d3e" stroke-width="2"/>
<text x="32" y="64" font-family="system-ui,sans-serif" font-size="12.5" font-weight="700" fill="#1b4d3e">Best Choices</text>
<text x="32" y="83" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">2–3 servings/wk (adults)</text>
<text x="32" y="99" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">2 servings/wk (children)</text>
<text x="32" y="116" font-family="system-ui,sans-serif" font-size="10.2" fill="#3d5242">Salmon, trout, catfish, cod, perch</text>
<rect x="237" y="42" width="205" height="84" rx="8" fill="#fdf4e3" stroke="#b5651d" stroke-width="2"/>
<text x="249" y="64" font-family="system-ui,sans-serif" font-size="12.5" font-weight="700" fill="#8a5300">Good Choices</text>
<text x="249" y="83" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">1 serving/wk (adults)</text>
<text x="249" y="99" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">Limit higher-mercury picks</text>
<text x="249" y="116" font-family="system-ui,sans-serif" font-size="10.2" fill="#3d5242">Mahi mahi, snapper, halibut, striper</text>
<rect x="454" y="42" width="206" height="84" rx="8" fill="#fbe9e7" stroke="#8b1e1e" stroke-width="2"/>
<text x="466" y="64" font-family="system-ui,sans-serif" font-size="12.5" font-weight="700" fill="#8b1e1e">Choices to Avoid</text>
<text x="466" y="83" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">Highest mercury levels</text>
<text x="466" y="99" font-family="system-ui,sans-serif" font-size="11" fill="#1b2a1f">Avoid during pregnancy &amp; childhood</text>
<text x="466" y="116" font-family="system-ui,sans-serif" font-size="10.2" fill="#3d5242">King mackerel, marlin, shark, swordfish</text>
<text x="20" y="152" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#1b2a1f">Raw serving size by age (measured before cooking):</text>
<rect x="20" y="164" width="76" height="28" rx="6" fill="#2e6f5b"/><text x="58" y="182" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#fff">Age 1–3: 1 oz</text>
<rect x="106" y="164" width="116" height="28" rx="6" fill="#2e6f5b"/><text x="164" y="182" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#fff">Age 4–7: 2 oz</text>
<rect x="232" y="164" width="160" height="28" rx="6" fill="#2e6f5b"/><text x="312" y="182" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#fff">Age 8–10: 3 oz</text>
<rect x="402" y="164" width="258" height="28" rx="6" fill="#1b4d3e"/><text x="531" y="182" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700" fill="#fff">Age 11 &amp; Adults (pregnancy/breastfeeding): 4 oz</text>
<text x="20" y="218" font-family="system-ui,sans-serif" font-size="10.5" fill="#3d5242">Source: FDA/EPA Advice About Eating Fish (revised Oct. 2021). For angler-caught fish without a local advisory: max 1 serving and no other fish that week.</text>
</svg></div>'''


# Exact verbatim categories from https://www.fda.gov/food/consumers/advice-about-eating-fish
# (name, tier, dga_lower_child, castward_link_or_None)
FDA_FISH = [
    # Best Choices (37)
    ('Anchovy', 'best', True, None),
    ('Atlantic croaker', 'best', False, None),
    ('Atlantic mackerel', 'best', True, '/species/atlantic-mackerel/'),
    ('Black sea bass', 'best', False, '/species/black-seabass/'),
    ('Butterfish', 'best', False, None),
    ('Catfish', 'best', True, '/species/channel-catfish/'),
    ('Clam', 'best', True, None),
    ('Cod', 'best', False, '/species/atlantic-cod/'),
    ('Crab', 'best', True, None),
    ('Crawfish', 'best', True, None),
    ('Flounder', 'best', True, '/species/southern-flounder/'),
    ('Haddock', 'best', True, '/species/haddock/'),
    ('Hake', 'best', False, None),
    ('Herring', 'best', False, None),
    ('Lobster, American and spiny', 'best', False, None),
    ('Mullet', 'best', True, None),
    ('Oyster', 'best', True, None),
    ('Pacific chub mackerel', 'best', False, '/species/pacific-chub-mackerel/'),
    ('Perch, freshwater and ocean', 'best', False, '/species/yellow-perch/'),
    ('Pickerel', 'best', False, None),
    ('Plaice', 'best', True, None),
    ('Pollock', 'best', True, None),
    ('Salmon', 'best', True, '/species/chinook-salmon/'),
    ('Sardine', 'best', True, None),
    ('Scallop', 'best', True, None),
    ('Shad', 'best', True, None),
    ('Shrimp', 'best', True, None),
    ('Skate', 'best', False, None),
    ('Smelt', 'best', False, None),
    ('Sole', 'best', True, None),
    ('Squid', 'best', True, None),
    ('Tilapia', 'best', True, None),
    ('Trout, freshwater', 'best', True, '/species/rainbow-trout/'),
    ('Tuna, canned light (includes skipjack)', 'best', False, '/species/skipjack-tuna/'),
    ('Whitefish', 'best', False, None),
    ('Whiting', 'best', True, '/species/whiting/'),
    # Good Choices (19)
    ('Bluefish', 'good', False, '/species/bluefish/'),
    ('Buffalofish', 'good', False, None),
    ('Carp', 'good', False, '/species/grass-carp/'),
    ('Chilean sea bass / Patagonian toothfish', 'good', False, None),
    ('Grouper', 'good', False, '/species/warsaw-grouper/'),
    ('Halibut', 'good', False, '/species/greenland-halibut/'),
    ('Mahi mahi / dolphinfish', 'good', False, '/species/mahi-mahi/'),
    ('Monkfish', 'good', False, None),
    ('Rockfish', 'good', False, '/species/brown-rockfish/'),
    ('Sablefish', 'good', False, None),
    ('Sheepshead', 'good', False, '/species/sheepshead/'),
    ('Snapper', 'good', False, '/species/mutton-snapper/'),
    ('Spanish mackerel', 'good', False, None),
    ('Striped bass (ocean)', 'good', False, '/species/striped-bass/'),
    ('Tilefish (Atlantic Ocean)', 'good', False, None),
    ('Tuna, albacore / white tuna (canned & fresh/frozen)', 'good', False, None),
    ('Tuna, yellowfin', 'good', False, '/species/yellowfin-tuna/'),
    ('Weakfish / seatrout', 'good', False, '/species/spotted-seatrout/'),
    ('White croaker / Pacific croaker', 'good', False, None),
    # Choices to Avoid (7)
    ('King mackerel', 'avoid', False, '/species/king-mackerel/'),
    ('Marlin', 'avoid', False, '/species/atlantic-white-marlin/'),
    ('Orange roughy', 'avoid', False, None),
    ('Shark', 'avoid', False, '/species/bull-shark/'),
    ('Swordfish', 'avoid', False, '/species/swordfish/'),
    ('Tilefish (Gulf of Mexico)', 'avoid', False, None),
    ('Tuna, bigeye', 'avoid', False, None),
]


def install(pages, root, add):
    faq = [
        ('How many servings of fish per week do the FDA and EPA recommend during pregnancy and breastfeeding?', 'The FDA and EPA advise eating 2 to 3 servings a week from the Best Choices list (8 to 12 ounces raw total), OR 1 serving a week (4 ounces raw) from the Good Choices list, and avoiding all seven fish on the Choices to Avoid list.'),
        ('What counts as one serving of fish for adults and children?', 'Serving sizes are measured raw before cooking (about the palm of a hand for an adult): 4 ounces for adults and children age 11, 3 ounces for ages 8 to 10, 2 ounces for ages 4 to 7, and 1 ounce for ages 1 to 3.'),
        ('Which seven fish are on the FDA and EPA Choices to Avoid list?', 'The seven fish listed as Choices to Avoid due to the highest mercury levels are king mackerel, marlin, orange roughy, shark, swordfish, tilefish from the Gulf of Mexico, and bigeye tuna.'),
        ('What is the FDA and EPA rule for fish caught by family or friends?', 'Always check local state or tribal fish and shellfish consumption advisories first. If there is no advisory for that waterbody, the FDA and EPA advise eating only 1 serving of that fish and no other fish that week, noting that larger carp, catfish, trout, and perch are more likely to have local advisories.'),
        ('Are Atlantic Ocean tilefish and Gulf of Mexico tilefish in the same mercury tier?', 'No. On the official FDA/EPA chart, tilefish from the Atlantic Ocean is a Good Choice (1 serving per week), while tilefish from the Gulf of Mexico is a Choice to Avoid.'),
        ('Which Best Choices fish are listed for children eating higher amounts under the Dietary Guidelines?', 'The FDA page lists 22 even-lower-mercury Best Choices for children consuming higher Dietary Guidelines amounts: anchovies, Atlantic mackerel, catfish, clams, crab, crawfish, flounder, haddock, mullet, oysters, plaice, pollock, salmon, sardines, scallops, shad, shrimp, sole, squid, tilapia, trout, and whiting.'),
    ]

    steps = [
        ('Choose the age group or pregnancy/breastfeeding category', 'Select adult (4 oz raw per serving) or child age bracket (1 oz for ages 1–3, 2 oz for ages 4–7, 3 oz for ages 8–10, 4 oz at age 11).'),
        ('Look up the exact fish species on the FDA/EPA chart', 'Verify whether the fish falls into Best Choices, Good Choices, or Choices to Avoid—paying close attention to tuna type (light/skipjack vs albacore/yellowfin vs bigeye) and tilefish ocean basin.'),
        ('Check state or tribal advisories for locally caught fish', 'Before eating fish caught by family or friends, check your state fish consumption advisory; if no advisory exists, limit to 1 serving and eat no other fish that week.'),
        ('Weigh portions raw before cooking', 'Use a kitchen scale or the adult palm visual guide to measure raw ounces (1 oz = 28.35 g per NIST SP 811).'),
    ]

    select_opts = []
    table_rows = []
    tier_labels = {
        'best': ('Best Choice', 'tier-best', '2–3 servings/wk (adults); 2 servings/wk (children)'),
        'good': ('Good Choice', 'tier-good', '1 serving/wk (adults); prefer Best Choices for children'),
        'avoid': ('Choice to Avoid', 'tier-avoid', '0 servings (highest mercury levels — avoid)'),
    }
    for name, tier, dga, link in FDA_FISH:
        label, cls, freq = tier_labels[tier]
        select_opts.append(f'<option value="{E(name)}" data-tier="{tier}" data-dga="{"1" if dga else "0"}">{E(name)} ({label})</option>')
        name_html = f'<a href="{link}">{E(name)}</a>' if link else E(name)
        dga_txt = 'Yes (Dietary Guidelines lower-mercury child list)' if dga else '—'
        table_rows.append(
            f'<tr><th scope="row">{name_html}</th><td class="{cls}">{label}</td><td>{freq}</td><td>{dga_txt}</td></tr>'
        )

    body = STYLE + '''<div class="tide-page"><section class="tide-hero"><div class="wrap"><span class="eyebrow">CASTWARD / FIELD TOOLS</span><h1>FDA &amp; EPA fish mercury chart &amp; safe weekly servings calculator</h1>
<p class="tide-lead">Check the official <a href="''' + FDA_URL + '''">FDA</a> and <a href="''' + EPA_URL + '''">EPA</a> mercury category for 62 store-bought and sport-caught fish, calculate exact raw serving weights by age (1 oz to 4 oz), and check the angler-caught fish rule before cooking your catch.</p></div></section>
<section class="wrap cal-page">
<nav class="field-local-nav" aria-label="Fish mercury chart sections"><a href="#calculator">Servings calculator</a> · <a href="#age-table">Serving sizes by age</a> · <a href="#fda-chart">Complete 62-fish FDA chart</a> · <a href="#how-to-use">How to plan servings</a> · <a href="#mercury-faq">Questions</a></nav>
<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Under <a href="''' + FDA_URL + '''">FDA</a> and <a href="''' + EPA_URL + '''">EPA</a> guidance, adults can eat 2–3 raw 4-oz servings/week from Best Choices (salmon, trout, catfish, cod, perch) or 1 serving/week from Good Choices, while avoiding 7 high-mercury species (shark, swordfish, king mackerel, marlin, bigeye tuna, Gulf tilefish, orange roughy). For angler-caught fish without a local advisory, limit to 1 serving/week.</p></aside>

<section id="calculator" class="fw-box" data-mercury-tool>
<h2>Interactive FDA/EPA safe fish servings calculator</h2>
<p class="small">Choose an age group, pick any fish from the FDA/EPA chart (or select angler-caught fish with no local advisory), and see exact weekly servings in raw ounces and grams. Runs offline in your browser.</p>
<div class="fw-grid">
<div class="fw-field"><label for="merc-group">Age or life stage</label><select id="merc-group" data-merc-group>
<option value="adult" selected>Adult (pregnancy, breastfeeding, or general reference — 4 oz raw)</option>
<option value="child11">Child age 11 (4 oz raw per serving)</option>
<option value="child8">Child ages 8 to 10 (3 oz raw per serving)</option>
<option value="child4">Child ages 4 to 7 (2 oz raw per serving)</option>
<option value="child1">Child ages 1 to 3 (1 oz raw per serving)</option>
</select></div>
<div class="fw-field"><label for="merc-fish">Fish or shellfish species</label><select id="merc-fish" data-merc-fish>
<option value="Angler-caught fish (no local advisory)" data-tier="caught" data-dga="0">Angler-caught fish (no local advisory)</option>
''' + '\n'.join(select_opts) + '''
</select></div>
</div>
<div class="fw-out" data-merc-output aria-live="polite"><p class="fw-res-main"><strong>Salmon — Best Choice:</strong> 2 to 3 servings/week (8 to 12 oz raw / 227 to 340 g raw per week for adults).</p></div>
<div class="fw-actions"><button type="button" class="btn btn-ghost" data-merc-print>Print FDA/EPA fish mercury chart</button></div>
<noscript><p class="small">Enable JavaScript for instant portion math, or read the complete serving-size and 62-fish FDA/EPA tables below.</p></noscript>
</section>
''' + tool_hero_figure('fish-mercury-safe-eating-chart') + '''

<section id="age-table"><h2>FDA &amp; EPA raw serving sizes by age</h2>
<p>All FDA/EPA fish serving weights are measured <strong>raw before cooking</strong> (1 oz = 28.34952 g per <a href="''' + NIST_URL + '''">NIST SP 811</a>). For adults, a 4-ounce serving is roughly the size and thickness of the palm of a hand.</p>
''' + MERCURY_SVG + '''
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Age / group</th><th>1 raw serving</th><th>Metric equivalent</th><th>Weekly FDA/EPA guidance</th></tr></thead><tbody>
<tr><th scope="row">Pregnancy &amp; breastfeeding (adults)</th><td>4 oz</td><td>113 g</td><td>2–3 servings/wk from Best Choices (8–12 oz) OR 1 serving/wk from Good Choices (4 oz)</td></tr>
<tr><th scope="row">Children age 11</th><td>4 oz</td><td>113 g</td><td>2 servings/wk from Best Choices (8 oz total)</td></tr>
<tr><th scope="row">Children ages 8 to 10</th><td>3 oz</td><td>85 g</td><td>2 servings/wk from Best Choices (6 oz total)</td></tr>
<tr><th scope="row">Children ages 4 to 7</th><td>2 oz</td><td>57 g</td><td>2 servings/wk from Best Choices (4 oz total)</td></tr>
<tr><th scope="row">Children ages 1 to 3</th><td>1 oz</td><td>28 g</td><td>2 servings/wk from Best Choices (2 oz total)</td></tr>
<tr><th scope="row">Fish caught by family or friends</th><td>Same by age</td><td>Same by age</td><td>Check local advisories first; if no advisory exists, eat only 1 serving and no other fish that week</td></tr>
</tbody></table></div></section>

<section id="fda-chart"><h2>Complete FDA &amp; EPA fish mercury chart (62 species)</h2>
<p>Every fish below matches the verbatim text version of the <a href="''' + FDA_URL + '''">FDA/EPA Advice About Eating Fish</a> (revised October 2021). Linked names open Castward’s primary-sourced species ID and state rules guides.</p>
<div class="field-table-scroll"><table class="cal-table"><thead><tr><th>Fish or shellfish</th><th>FDA / EPA tier</th><th>Weekly serving limit</th><th>Dietary Guidelines child note</th></tr></thead><tbody>
''' + ''.join(table_rows) + '''
</tbody></table></div></section>

<section id="how-to-use"><h2>How to use the FDA fish mercury chart in 4 steps</h2>
<ol class="cal-steps">''' + ''.join(f'<li><strong>{E(t)}.</strong> {E(d)}</li>' for t, d in steps) + '''</ol>
<p>Before harvesting wild fish, verify legal size limits with the <a href="/tools/how-to-measure-a-fish/">fish measurement guide</a>, estimate live weight with the <a href="/tools/fish-weight-calculator/">fish weight calculator</a>, and check state licences on the <a href="/fishing-licenses/">50-state US fishing licence hub</a>.</p></section>

<section id="mercury-faq"><h2>Fish mercury and safe eating questions</h2>''' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq) + '''</section>

<details class="cal-sources"><summary>Sources (3)</summary><ul class="field-sources">
<li><a href="''' + FDA_URL + '''">U.S. Food and Drug Administration (FDA): Advice About Eating Fish (Best Choices, Good Choices, Choices to Avoid, and Serving Sizes)</a></li>
<li><a href="''' + EPA_URL + '''">U.S. Environmental Protection Agency (EPA): EPA-FDA Advice About Eating Fish and Shellfish</a></li>
<li><a href="''' + NIST_URL + '''">NIST SP 811, Appendix B.8: Mass Conversion Factors (1 avoirdupois ounce = 28.34952 grams)</a></li>
</ul><p class="small">Sources verified ''' + REVIEWED + '''. Always follow state, territorial, or tribal waterbody advisories for wild-caught fish, which supersede national retail charts.</p></details>

<script type="application/ld+json">''' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebApplication',
                'name': 'Castward FDA & EPA Fish Mercury Safe-Eating Calculator',
                'url': 'https://castward.app' + PATH,
                'applicationCategory': 'HealthApplication',
                'operatingSystem': 'Any',
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'description': 'Interactive calculator using official FDA/EPA Advice About Eating Fish tiers and age-based raw serving sizes (1 oz to 4 oz) for 62 fish and shellfish species.'
            },
            {
                '@type': 'Article',
                'headline': 'FDA & EPA Fish Mercury Chart & Safe Weekly Servings Calculator',
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                'mainEntityOfPage': 'https://castward.app' + PATH,
                'citation': [FDA_URL, EPA_URL, NIST_URL]
            },
            {
                '@type': 'WebPage',
                'name': 'FDA fish mercury chart & safe weekly servings calculator',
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
        'FDA Fish Mercury Chart & Safe Weekly Servings Calculator',
        'Official FDA/EPA fish mercury chart for 62 species: Best Choices, Good Choices, Choices to Avoid, raw serving sizes by age (1–4 oz), and angler rules.',
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'fish-mercury.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
