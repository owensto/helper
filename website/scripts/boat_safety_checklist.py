"""Interactive USCG Fishing Boat Safety Equipment Checklist by vessel length and water type."""
import hashlib
import json
from html import escape as E
from tool_images import TOOL_HERO_CSS, tool_hero_figure

PATH = '/tools/fishing-boat-safety-checklist/'
REVIEWED = '2026-12-16'

USCG_GUIDE_PDF = 'https://www.uscgboating.org/assets/1/AssetManager/Boaters-Guide-to-Federal-Requirements-for-Receational-Boats-20231108.pdf'
USCG_FIRE_FAQ = 'https://uscgboating.org/recreational-boaters/fire-extinguisher-faq.php'
USCG_ECOS_URL = 'https://uscgboating.org/recreational-boaters/engine-cut-off-devices.php'
USCG_PFD_URL = 'https://uscgboating.org/recreational-boaters/life-jacket-wear-wearing-your-life-jacket.php'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.bs-box{background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;padding:1.25rem;margin:1.25rem 0}
.bs-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:.85rem;margin-bottom:1rem}
.bs-field label{display:block;font-weight:600;font-size:.92rem;margin-bottom:.3rem;color:#1b2a1f}
.bs-field select{width:100%;padding:.6rem .7rem;border:1px solid #b8c2a8;border-radius:8px;font-size:1rem;background:#fff;color:#1b2a1f;box-sizing:border-box}
.bs-summary{font-weight:600;color:#163020;margin:.5rem 0 .75rem}
.bs-list{list-style:none;padding:0;margin:0;display:grid;gap:.65rem}
.bs-item{background:#fff;border:1px solid #cad3bc;border-radius:10px;padding:.85rem 1rem}
.bs-row{display:flex;align-items:flex-start;gap:.7rem;cursor:pointer;line-height:1.45}
.bs-row input[type="checkbox"]{margin-top:.22rem;width:1.15rem;height:1.15rem;flex-shrink:0}
.bs-actions{display:flex;flex-wrap:wrap;gap:.65rem;margin-top:.9rem}
.bs-svg-wrap{background:#fff;border:1px solid #d7dccb;border-radius:12px;padding:1rem;margin:1rem 0;overflow-x:auto}
.bs-svg-wrap svg{max-width:100%;height:auto;display:block;margin:0 auto}
.geo-answer-box{background:#eef3e7;border-left:4px solid #173a2f;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#1b2a1f;line-height:1.55}
@media print{.site-header,.site-footer,.field-local-nav,.bs-actions{display:none!important}}
''' + TOOL_HERO_CSS + '''
</style>'''


BOAT_SVG = '''<div class="bs-svg-wrap"><svg viewBox="0 0 680 225" role="img" aria-label="Fishing boat deck layout showing six U.S. Coast Guard federal safety equipment zones: bow navigation lights, accessible wearable life jackets, throwable Type IV cushion, helm engine cut-off switch and sound device, mounted 5-B marine fire extinguisher, and coastal visual distress signals">
<rect width="680" height="225" rx="10" fill="#fbfcf8"/>
<text x="20" y="25" font-family="system-ui,sans-serif" font-size="14" font-weight="700" fill="#1b2a1f">USCG Federal Safety Gear Zones on a 16–26 ft Fishing Boat</text>
<!-- Boat hull outline -->
<path d="M90 112 Q145 64 255 64 L545 64 Q565 64 565 82 L565 142 Q565 160 545 160 L255 160 Q145 160 90 112 Z" fill="#eaf1e6" stroke="#1b4d3e" stroke-width="2.5"/>
<!-- Console -->
<rect x="315" y="92" width="70" height="40" rx="6" fill="#fff" stroke="#4f6454" stroke-width="1.8"/>
<text x="350" y="116" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10.5" font-weight="700" fill="#1b2a1f">Helm</text>
<!-- Outboard -->
<rect x="565" y="98" width="28" height="28" rx="4" fill="#4f6454"/>
<!-- Zone 1: Nav lights -->
<circle cx="116" cy="96" r="5" fill="#b91c1c"/>
<circle cx="116" cy="128" r="5" fill="#15803d"/>
<line x1="116" y1="90" x2="116" y2="50" stroke="#4f6454" stroke-width="1.2"/>
<text x="116" y="45" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" font-weight="700" fill="#1b2a1f">1. Nav Lights</text>
<!-- Zone 2: Wearable PFDs -->
<rect x="188" y="88" width="54" height="48" rx="6" fill="#fef3c7" stroke="#b45309" stroke-width="1.4"/>
<text x="215" y="115" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" font-weight="700" fill="#92400e">PFDs</text>
<line x1="215" y1="88" x2="215" y2="50" stroke="#4f6454" stroke-width="1.2"/>
<text x="215" y="45" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" font-weight="700" fill="#1b2a1f">2. 1 PFD / Person</text>
<!-- Zone 3: ECOS + Sound at helm -->
<line x1="350" y1="92" x2="350" y2="50" stroke="#4f6454" stroke-width="1.2"/>
<text x="350" y="45" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" font-weight="700" fill="#1b2a1f">3. ECOS + Whistle/Horn</text>
<!-- Zone 4: Fire extinguisher -->
<rect x="424" y="80" width="26" height="22" rx="4" fill="#fee2e2" stroke="#b91c1c" stroke-width="1.4"/>
<text x="437" y="95" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.5" font-weight="700" fill="#991b1b">5-B</text>
<line x1="437" y1="80" x2="460" y2="50" stroke="#4f6454" stroke-width="1.2"/>
<text x="476" y="45" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" font-weight="700" fill="#1b2a1f">4. 5-B Extinguisher</text>
<!-- Zone 5: Type IV throwable -->
<rect x="466" y="114" width="44" height="32" rx="5" fill="#e0f2fe" stroke="#0369a1" stroke-width="1.4"/>
<text x="488" y="134" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.5" font-weight="700" fill="#075985">Type IV</text>
<line x1="488" y1="146" x2="488" y2="184" stroke="#4f6454" stroke-width="1.2"/>
<text x="488" y="198" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" font-weight="700" fill="#1b2a1f">5. Throwable PFD (&gt;=16 ft)</text>
<!-- Zone 6: VDS dry box -->
<rect x="255" y="116" width="46" height="30" rx="5" fill="#ffedd5" stroke="#c2410c" stroke-width="1.4"/>
<text x="278" y="135" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.5" font-weight="700" fill="#9a3412">VDS</text>
<line x1="278" y1="146" x2="255" y2="184" stroke="#4f6454" stroke-width="1.2"/>
<text x="255" y="198" text-anchor="middle" font-family="system-ui,sans-serif" font-size="10" font-weight="700" fill="#1b2a1f">6. Coastal / Great Lakes VDS</text>
<text x="340" y="216" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.5" fill="#526658">Source: U.S. Coast Guard Boater&apos;s Guide to Federal Requirements for Recreational Boats (33 CFR Part 175 &amp; Part 83)</text>
</svg></div>'''


LENGTH_ROWS = [
    ('Under 16 ft (Class A)',
     '1 USCG-approved wearable PFD per person (children <13 must wear underway unless below deck/enclosed cabin)',
     'Not federally required',
     '1 marine 5-B (exempt if open outboard with portable tank and zero enclosed fume spaces)',
     'Coastal/Great Lakes: night VDS only (sunset to sunrise); day signals exempt',
     'Efficient sound signal (whistle/horn); wear the ECOS link if one is installed (>=3 HP)'),
    ('16 ft to <26 ft (Class 1)',
     '1 wearable PFD per person',
     '1 throwable PFD (Type IV) immediately available (canoes/kayaks exempt)',
     '1 marine 5-B (same open-outboard portable-tank exemption applies)',
     'Coastal/Great Lakes: day AND night VDS (3 unexpired flares or orange flag + electric SOS light)',
     'Efficient sound signal; wear the ECOS link if one is installed (>=3 HP)'),
    ('26 ft to <40 ft (Class 2)',
     '1 wearable PFD per person',
     '1 throwable PFD (Type IV) immediately available',
     '2 marine 5-B OR 1 marine 20-B (1 5-B if approved fixed machinery-space system)',
     'Coastal/Great Lakes: day AND night VDS',
     'Whistle/horn (a whistle is required from 12 m / 39.4 ft) + 5 x 8 in oil discharge placard (machinery space) + 5 x 8 in MARPOL garbage placard'),
    ('40 ft to 65 ft (Class 3)',
     '1 wearable PFD per person',
     '1 throwable PFD (Type IV) immediately available',
     '3 marine 5-B OR 1 20-B + 1 5-B (2 5-B or 1 20-B if fixed system)',
     'Coastal/Great Lakes: day AND night VDS',
     'Whistle (no bell needed under 20 m / 65.6 ft) + 5 x 8 in oil discharge placard + 5 x 8 in MARPOL garbage placard'),
]

HOWTO_STEPS = [
    ('Confirm your vessel length and water jurisdiction', 'Measure overall hull length to find your USCG tier (<16 ft, 16 to <26 ft, 26 to <40 ft, or 40 to 65 ft), and verify whether you are launching on inland waters or coastal/Great Lakes waters subject to VDS rules.'),
    ('Count and size every wearable life jacket', 'Carry at least one serviceable USCG-approved wearable PFD sized for each angler on board, plus one immediately available Type IV throwable device on boats 16 feet and longer (canoes and kayaks exempt).'),
    ('Inspect fire extinguisher dates and gauges', 'Under 33 CFR 175.320 (effective April 20, 2022), verify your marine USCG-approved 5-B or 20-B gauge is in the green zone, seals are intact, and disposable units are no older than 12 years from the manufacture date stamped on the bottle.'),
    ('Check pyrotechnic flare expiration dates', 'On coastal waters, Great Lakes, and territorial seas, pyrotechnic flares expire 42 months after manufacture. Expired flares may stay aboard as backups only and do not count toward the 3-day / 3-night minimum.'),
    ('Clip the Engine Cut-Off Switch (ECOS) and test lights', 'On boats under 26 feet with 3 HP or more, wear the ECOS lanyard or wireless link whenever operating on plane or above displacement speed, and test navigation lights and whistle/horn before leaving the ramp.'),
]

FAQS = [
    ('What safety gear is federally required on a 16- to 25-foot fishing boat?',
     'Under U.S. Coast Guard federal rules (33 CFR Part 175 and Part 83), a 16- to <26-foot motorized fishing boat needs one USCG-approved wearable life jacket per person, one immediately available Type IV throwable device, an efficient sound-producing device, navigation lights between sunset and sunrise or in restricted visibility, an Engine Cut-Off Switch (ECOS) worn above displacement speed when installed (>=3 HP), at least one 5-B marine fire extinguisher unless exempt as an open outboard with portable tank and no enclosed fume spaces, and day-and-night Visual Distress Signals on coastal waters or the Great Lakes.'),
    ('When does a marine fire extinguisher expire under USCG rules?',
     'Under 33 CFR 175 Subpart E (effective April 20, 2022), disposable (non-rechargeable) UL-rated marine fire extinguishers expire 12 years after the date of manufacture stamped on the bottle and must be removed from service. Boats model year 2018 and newer must carry 5-B or 20-B rated extinguishers; 1953–2017 boats may keep serviceable B-I/B-II units until replaced.'),
    ('Do open outboard fishing boats under 26 feet need a fire extinguisher?',
     'Only if they have a permanently installed fuel tank or any enclosed space capable of trapping fuel vapors—such as closed compartments under seats where portable tanks can be stored, an unsealed double bottom, closed living spaces, or closed stowage compartments holding combustible items. Open outboards under 26 feet using only portable tanks with none of those spaces are federally exempt.'),
    ('Who must wear the Engine Cut-Off Switch (ECOS) lanyard?',
     'Under federal law effective April 1, 2021 (46 U.S.C. 4312), operators of covered recreational boats less than 26 feet long with 3 or more horsepower must use the installed ECOS link whenever operating on plane or above displacement speed. It is not required while docking, idling at displacement speed, or operating inside an enclosed helm.'),
    ('When are Visual Distress Signals (flares or SOS lights) required?',
     'USCG Visual Distress Signals (33 CFR 175.101–140) are required on U.S. coastal waters, the Great Lakes, territorial seas, and waterways connected directly to them up to the point where the waterway narrows below two nautical miles wide. Boats 16 feet and longer need day and night signals; boats under 16 feet and manually propelled craft need night signals only between sunset and sunrise.'),
    ('Do children have to wear a life jacket on a fishing boat?',
     'Under federal regulation (33 CFR 175.15), children under age 13 must wear a properly sized USCG-approved life jacket whenever a recreational vessel is underway, unless below deck or inside an enclosed cabin. Where a state sets its own child life-jacket age or cold-water wear rule on state waters, the state law applies.'),
]


def install(pages, root, add):
    js_src = asset(root, 'boat-safety-checklist.js')
    origin = 'https://castward.app'
    title = 'Fishing Boat Safety Checklist: USCG Rules by Boat Length'
    desc = 'Interactive USCG boat safety checklist by vessel length (<16 to 65 ft): PFDs, Type IV throwables, 5-B/20-B extinguishers, ECOS law, and coastal flares.'

    table_tbody = ''.join(
        f'<tr><th scope="row">{E(r[0])}</th><td>{E(r[1])}</td><td>{E(r[2])}</td><td>{E(r[3])}</td><td>{E(r[4])}</td><td>{E(r[5])}</td></tr>'
        for r in LENGTH_ROWS
    )
    howto_html = '<ol>' + ''.join(f'<li><strong>{E(t)}:</strong> {E(b)}</li>' for t, b in HOWTO_STEPS) + '</ol>'
    faq_html = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQS)

    sources = [
        ("U.S. Coast Guard: A Boater's Guide to Federal Requirements for Recreational Boats (PDF)", USCG_GUIDE_PDF),
        ('U.S. Coast Guard: Fire Extinguisher Requirements FAQ (33 CFR 175 Subpart E)', USCG_FIRE_FAQ),
        ('U.S. Coast Guard: Engine Cut-Off Devices (ECOS Law, 46 U.S.C. 4312)', USCG_ECOS_URL),
        ('U.S. Coast Guard: Life Jacket Wear & Carriage Requirements (33 CFR 175.15)', USCG_PFD_URL),
    ]
    sources_html = ''.join(f'<li><a href="{E(u, quote=True)}">{E(l)}</a> (checked {REVIEWED})</li>' for l, u in sources)

    schemas = [
        {
            '@context': 'https://schema.org',
            '@type': 'WebApplication',
            'name': 'Castward USCG Fishing Boat Safety Equipment Checklist',
            'url': origin + PATH,
            'applicationCategory': 'SportsApplication',
            'operatingSystem': 'Any',
            'isAccessibleForFree': True,
            'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
            'description': desc,
        },
        {
            '@context': 'https://schema.org',
            '@type': 'Article',
            'headline': title,
            'description': desc,
            'mainEntityOfPage': origin + PATH,
            'dateModified': REVIEWED,
            'author': {'@type': 'Organization', 'name': 'Castward', 'url': origin + '/about/'},
            'citation': [u for _, u in sources],
        },
        {
            '@context': 'https://schema.org',
            '@type': 'HowTo',
            'name': 'How to verify U.S. Coast Guard safety equipment before launching a fishing boat',
            'step': [{'@type': 'HowToStep', 'position': i, 'name': t, 'text': b} for i, (t, b) in enumerate(HOWTO_STEPS, 1)],
        },
        {
            '@context': 'https://schema.org',
            '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQS],
        },
    ]
    schema_tags = ''.join('<script type="application/ld+json">' + json.dumps(s).replace('</', '<\\/') + '</script>' for s in schemas)

    body = (
        '<link rel="stylesheet" href="/assets/field-reference.css">' + STYLE +
        '<section class="page-hero"><div class="wrap">'
        '<span class="eyebrow">BOATING SAFETY &amp; TOOLS</span>'
        '<h1>Fishing Boat Safety Equipment Checklist (USCG Federal Rules)</h1>'
        '<p class="lede">Every recreational fishing boat on U.S. waters must carry one USCG-approved wearable life jacket per person, plus a Type IV throwable device on boats 16 feet and longer (except canoes and kayaks), a 5-B or 20-B marine fire extinguisher when fuel hazards exist, an Engine Cut-Off Switch link under 26 feet, and coastal Visual Distress Signals where required.</p>'
        f'<p class="small">Updated {REVIEWED} · Offline printable checklist · Sources: U.S. Coast Guard Federal Requirements (33 CFR Part 175, 33 CFR Part 83, 46 U.S.C. 4312). State boating laws may add extra rules.</p>'
        '</div></section>'

        '<section class="wrap prose-block" id="checklist">'
        f'<aside class="geo-answer-box" aria-label="Quick answer"><p><strong>Quick answer:</strong> Under <a href="{USCG_GUIDE_PDF}">U.S. Coast Guard federal rules</a> (33 CFR Part 175, Part 83, and 46 U.S.C. 4312), recreational fishing boats need one wearable <a href="{USCG_PFD_URL}">USCG-approved life jacket</a> per person, a Type IV throwable at 16+ feet, an <a href="{USCG_ECOS_URL}">ECOS link</a> under 26 feet, <a href="{USCG_FIRE_FAQ}">marine fire extinguishers</a> when fuel hazards exist, sound devices, and coastal distress signals.</p></aside>'
        '<h2>Interactive USCG Safety Checklist Builder</h2>'
        '<p>Choose your boat length, water type, fuel setup, and model year to generate your exact federal launch checklist. Checkboxes save automatically in your browser.</p>'
        '<div class="bs-box">'
        '<div class="bs-grid">'
        '<div class="bs-field"><label for="bs-len">Boat length</label><select id="bs-len">'
        '<option value="under16">Under 16 ft (Class A)</option>'
        '<option value="16to26" selected>16 ft to less than 26 ft (Class 1)</option>'
        '<option value="26to40">26 ft to less than 40 ft (Class 2)</option>'
        '<option value="40to65">40 ft to 65 ft (Class 3)</option>'
        '</select></div>'
        '<div class="bs-field"><label for="bs-water">Waterway type</label><select id="bs-water">'
        '<option value="coastal" selected>Coastal, Great Lakes, or &ge;2 nm wide bay</option>'
        '<option value="inland">Inland lake or river (&lt;2 nm wide)</option>'
        '</select></div>'
        '<div class="bs-field"><label for="bs-fuel">Propulsion &amp; fuel setup</label><select id="bs-fuel">'
        '<option value="installed" selected>Built-in fuel tank or closed compartments</option>'
        '<option value="open-outboard">Open outboard + portable tank (no closed spaces)</option>'
        '<option value="paddle">Canoe, kayak, or manually propelled</option>'
        '</select></div>'
        '<div class="bs-field"><label for="bs-year">Boat model year</label><select id="bs-year">'
        '<option value="2018plus" selected>2018 or newer (5-B / 20-B required)</option>'
        '<option value="pre2018">1953 to 2017 (B-I/B-II or 5-B/20-B)</option>'
        '</select></div>'
        '</div>'
        '<p class="bs-summary" id="bs-summary">Checklist progress: 0 of 7 federal checkpoints verified for your boat profile.</p>'
        '<ul class="bs-list" id="bs-list">'
        '<li class="bs-item"><strong>Life Jackets (33 CFR 175.15):</strong> 1 USCG-approved wearable PFD per person on board.</li>'
        '<li class="bs-item"><strong>Throwable PFD (33 CFR 175.15):</strong> 1 immediately available Type IV throwable device (&ge;16 ft).</li>'
        '<li class="bs-item"><strong>Fire Extinguishers (33 CFR 175.320):</strong> At least 1 USCG-approved marine 5-B extinguisher (within 12-year disposable limit).</li>'
        '<li class="bs-item"><strong>Visual Distress Signals (33 CFR 175.101–140):</strong> Day and night USCG-approved VDS on coastal waters and the Great Lakes.</li>'
        '<li class="bs-item"><strong>Engine Cut-Off Switch (46 U.S.C. 4312):</strong> Wear the ECOS link, if one is installed, when on plane or above displacement speed (&lt;26 ft, &ge;3 HP).</li>'
        '</ul>'
        '<div class="bs-actions">'
        '<button type="button" class="btn-secondary" id="bs-print">Print Launch Checklist</button>'
        '<button type="button" class="btn-secondary" id="bs-reset">Reset Checkboxes</button>'
        '</div>'
        '</div>'
        + BOAT_SVG +
        '</section>'
        + '<div class="wrap">' + tool_hero_figure('fishing-boat-safety-checklist') + '</div>' +

        '<section class="wrap prose-block" id="length-table">'
        '<h2>USCG Federal Minimum Equipment Table by Boat Length</h2>'
        '<p>Every row below matches the official U.S. Coast Guard <em>Boater\'s Guide to Federal Requirements for Recreational Boats</em> (checked December 10, 2026). Always verify state-specific rules—such as cold-water PFD wear dates or state boater-education cards—before launch.</p>'
        '<div class="field-table-scroll"><table><thead><tr>'
        '<th>Vessel length</th><th>Wearable PFDs</th><th>Throwable (Type IV)</th><th>Fire extinguishers (no fixed system)</th><th>Visual distress signals (VDS)</th><th>Sound, ECOS &amp; placards</th>'
        f'</tr></thead><tbody>{table_tbody}</tbody></table></div>'
        '</section>'

        '<section class="wrap prose-block" id="how-to">'
        '<h2>How to Complete a 5-Minute Pre-Launch Safety Check</h2>'
        + howto_html +
        '<p>Before launching, pair this checklist with our <a href="/tools/weather/">marine weather forecast</a>, <a href="/tools/barometric-pressure-fishing-chart/">NWS wind warning &amp; barometric pressure chart</a>, <a href="/tools/tides/">local tide tables</a>, and <a href="/guides/first-offshore-fishing-charter-checklist/">first offshore charter checklist</a>.</p>'
        '</section>'

        '<section class="wrap prose-block" id="faq">'
        '<h2>USCG Boat Safety Equipment Questions</h2>'
        + faq_html +
        f'<details><summary>Sources ({len(sources)})</summary><ul>{sources_html}</ul></details>'
        '</section>'
        + schema_tags
    )

    add(
        PATH,
        title,
        desc,
        body,
        'tool'
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + js_src + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
