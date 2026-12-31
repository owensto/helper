"""Canonical 2026–2030 U.S. Fishing, Marine Regulations & Open Water-Telemetry Timeline Hub + JSON/CSV Open Dataset."""
import csv
import hashlib
import io
import json
from html import escape as E
from pathlib import Path

PATH = '/data/2026-2030-fishing-and-marine-timeline/'
JSON_PATH = '/data/2026-2030-fishing-and-marine-timeline.json'
CSV_PATH = '/data/2026-2030-fishing-and-marine-timeline.csv'
REVIEWED = '2026-12-29'
ORIGIN = 'https://castward.app'
CANONICAL_URL = ORIGIN + PATH
JSON_URL = ORIGIN + JSON_PATH
CSV_URL = ORIGIN + CSV_PATH
TITLE = '2026–2030 U.S. Fishing, Marine & Water-Telemetry Timeline (Open Dataset)'
DESC = (
    'Open CC-BY-4.0 dataset and interactive 2026–2030 timeline covering the Dec 31, 2026 RBFF (Take Me Fishing) closure, '
    'forward-facing sonar rules, warming-water species shifts, USGS >68°F Hoot-Owl trout closures, and NOAA/USGS water telemetry.'
)

# Primary agency & scientific URLs
NOAA_COOPS_URL = 'https://tidesandcurrents.noaa.gov/'
NOAA_NDBC_URL = 'https://www.ndbc.noaa.gov/'
NOAA_FISHERIES_URL = 'https://www.fisheries.noaa.gov/'
NOAA_DISMAP_URL = 'https://apps-st.fisheries.noaa.gov/dismap/'
NOAA_JETSTREAM_URL = 'https://www.noaa.gov/jetstream/atmosphere/air-pressure'
NOAA_DESCENDING_URL = 'https://www.fisheries.noaa.gov/southeast/recreational-fishing/descending-devices'
NOAA_HMS_URL = 'https://www.fisheries.noaa.gov/atlantic-highly-migratory-species/atlantic-highly-migratory-species-recreational-compliance-guides'
USGS_WATER_URL = 'https://waterdata.usgs.gov/nwis'
ASA_URL = 'https://asafishing.org/'
RBFF_URL = 'https://www.takemefishing.org/about-rbff/'
BASS_URL = 'https://www.bassmaster.com/'
MLF_URL = 'https://majorleaguefishing.com/'
FISHBASE_URL = 'https://www.fishbase.se/'
MT_HOOT_URL = 'https://fwp.mt.gov/news/current-closures-restrictions/waterbody-closures'
FWC_TEMP_URL = 'https://myfwc.com/fishing/freshwater/fishing-tips/temperatures/'
FWC_SALT_URL = 'https://myfwc.com/fishing/saltwater/recreational/'
MN_DNR_URL = 'https://www.dnr.state.mn.us/fishing/index.html'
MDC_URL = 'https://mdc.mo.gov/fishing'
TPWD_URL = 'https://tpwd.texas.gov/fishboat/fish/'
ASMFC_URL = 'https://asmfc.org/'
NIST_URL = 'https://www.nist.gov/pml/owm/metric-si/unit-conversion'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


TIMELINE_EVENTS = [
    {
        'id': 'ffs-pro-tour-containment-2026',
        'date_window': '2026 (Q1–Q4)',
        'year_start': 2026,
        'year_end': 2028,
        'pillar': 'ffs-containment',
        'pillar_label': 'FFS Containment Era',
        'headline': 'B.A.S.S. Elite Series & MLF Enforce Forward-Facing Sonar (FFS) Caps and Time-Gates',
        'summary': (
            'Competitive bass tours move from unrestricted live sonar into structured containment: B.A.S.S. Elite Series '
            'implements half-season FFS restrictions paired with 55-inch combined screen-size limits and a single-transducer cap, '
            'while Major League Fishing (MLF) enforces period-based FFS time-gates.'
        ),
        'angler_impact': (
            'Shifts tournament and weekend tactics back toward seasonal structure, current seams, and depth-zone reading '
            'while accelerating state DNR creel studies on live-sonar trophy selectivity.'
        ),
        'key_metric': 'Half-season FFS limits · 55-inch screen cap · 1 transducer max',
        'primary_sources': 'B.A.S.S.; Major League Fishing (MLF); State DNR Fisheries',
        'source_url': BASS_URL,
        'verified_date': REVIEWED,
    },
    {
        'id': 'usgs-hoot-owl-closures-2026',
        'date_window': '2026 (Summer)',
        'year_start': 2026,
        'year_end': 2030,
        'pillar': 'thermal-shifts',
        'pillar_label': 'Warming Water & Hoot-Owl',
        'headline': 'USGS Real-Time Stream Gauges Trigger Expanding >68°F–70°F Coldwater Trout Hoot-Owl Closures',
        'summary': (
            'Prolonged summer low-flow events and elevated afternoon stream temperatures above 68°F–70°F (20.0°C–21.1°C) '
            'expand mandatory afternoon-to-midnight Hoot-Owl fishing closures (2:00 p.m.–midnight in Montana FWP protocols) '
            'and voluntary coldwater catch-and-release advisories across Rocky Mountain, Pacific Northwest, and Appalachian rivers.'
        ),
        'angler_impact': (
            'Anglers check real-time USGS river temperature and discharge (CFS) before dawn, carry stream thermometers, '
            'and shift warm afternoons toward smallmouth bass, catfish, or high-elevation coldwater tributaries.'
        ),
        'key_metric': '>68°F thermal caution · ≥70°F stress / 2:00 p.m.–midnight closure trigger',
        'primary_sources': 'USGS Water Data; Montana FWP; Missouri Dept. of Conservation',
        'source_url': MT_HOOT_URL,
        'verified_date': REVIEWED,
    },
    {
        'id': 'rbff-asa-transition-2026-12-31',
        'date_window': 'Dec 31, 2026',
        'year_start': 2026,
        'year_end': 2026,
        'pillar': 'governance-onboarding',
        'pillar_label': 'RBFF → ASA Transition',
        'headline': 'RBFF (Take Me Fishing) Concludes 28-Year Federal Run; ASA Holds Its Assets as Temporary Custodian',
        'summary': (
            'On December 31, 2026, the Recreational Boating & Fishing Foundation (RBFF) concludes its 28-year federal run '
            'operating Take Me Fishing. The American Sportfishing Association (ASA) serves as temporary custodian of its promotional '
            'and educational content. No permanent successor program is announced, which leaves a gap in angler onboarding and licence education.'
        ),
        'angler_impact': (
            'New and traveling anglers increasingly rely on independent, primary-sourced open-web directories for 50-state '
            'licence verification, knot/drag fundamentals, and species ID without paywalls or account gates.'
        ),
        'key_metric': '28-year federal program sunset · Dec 31, 2026 · ASA temporary custodian of assets',
        'primary_sources': 'American Sportfishing Association (ASA); RBFF / Take Me Fishing',
        'source_url': ASA_URL,
        'verified_date': REVIEWED,
    },
    {
        'id': 'noaa-warming-range-shifts-2026-2028',
        'date_window': '2026–2028',
        'year_start': 2026,
        'year_end': 2028,
        'pillar': 'thermal-shifts',
        'pillar_label': 'Warming Water & Hoot-Owl',
        'headline': 'Warming-Water Biomass Shifts Break Static Regional Fishing Calendars',
        'summary': (
            'NOAA Fisheries Distribution Mapping & Analysis Portal (DisMAP) surveys confirm multi-decade northward and '
            'deeper-water shifts in summer flounder (fluke), black sea bass, striped bass forage, and coastal pelagics '
            'such as mahi-mahi and Spanish mackerel—rendering static month-by-month "seasonal fishing calendars" unreliable.'
        ),
        'angler_impact': (
            'Coastal anglers track real-time NOAA NDBC sea surface temperature (SST) buoys and shelf-break isotherms '
            'rather than historical calendar dates to locate migrating inshore and pelagic biomass.'
        ),
        'key_metric': 'Northward & deeper shelf shifts across Mid-Atlantic, Gulf of Maine & Gulf',
        'primary_sources': 'NOAA Fisheries DisMAP; NOAA NDBC; FishBase',
        'source_url': NOAA_DISMAP_URL,
        'verified_date': REVIEWED,
    },
    {
        'id': 'state-dnr-ffs-selectivity-2027-2028',
        'date_window': '2027–2028 (outlook)',
        'year_start': 2027,
        'year_end': 2028,
        'pillar': 'ffs-containment',
        'pillar_label': 'FFS Containment Era',
        'headline': 'State DNR Trophy-Selectivity Studies Drive Tighter Local Slot & Bag Limits',
        'summary': (
            'State fisheries agencies evaluate multi-season creel and tagging data measuring how forward-facing sonar '
            'increases capture efficiency on suspended open-water trophy crappie, walleye, blue catfish, and smallmouth bass, '
            'prompting targeted trophy-slot ceilings, reduced daily bag limits, and seasonal spawning sanctuaries.'
        ),
        'angler_impact': (
            'Anglers must verify lake-specific slot limits and seasonal sanctuaries directly on state wildlife portals '
            'every season rather than relying on outdated statewide default creel tables.'
        ),
        'key_metric': 'Targeted trophy-slot caps & tighter open-water panfish/walleye bags',
        'primary_sources': 'State Fish & Wildlife Agencies (MN DNR, TPWD, MDC, FWC); B.A.S.S.',
        'source_url': MN_DNR_URL,
        'verified_date': REVIEWED,
    },
    {
        'id': 'open-telemetry-vs-paywalled-apps-2027-2029',
        'date_window': '2027–2029 (outlook)',
        'year_start': 2027,
        'year_end': 2029,
        'pillar': 'open-telemetry',
        'pillar_label': 'Open Telemetry vs. Paywalls',
        'headline': 'Open Public Telemetry Replaces $70–$100/yr Spot-Burning Apps & Lunar Horoscopes',
        'summary': (
            'Anglers abandon $70–$100/year crowdsourced catch-pin subscriptions that burn pressured public banks and '
            'black-box solunar "horoscopes" in favor of open, auditable environmental physics: NOAA CO-OPS tidal currents, '
            'NOAA NDBC buoy SST and barometric pressure, and USGS 13,500-station real-time river CFS gauges.'
        ),
        'angler_impact': (
            'Anyone can forecast genuine feeding windows using deterministic current speed, 3-hour pressure trends '
            '(relative to 29.92 inHg / 1013.25 hPa), and measured water temperature without paying app subscriptions.'
        ),
        'key_metric': 'USGS ~13,500 stream gauges · NOAA CO-OPS tides · NOAA NDBC buoys ($0/yr)',
        'primary_sources': 'NOAA CO-OPS; NOAA NDBC; USGS National Water Information System (NWIS)',
        'source_url': USGS_WATER_URL,
        'verified_date': REVIEWED,
    },
    {
        'id': 'subtropical-expansion-cold-stun-2027-2030',
        'date_window': '2027–2030 (outlook)',
        'year_start': 2027,
        'year_end': 2030,
        'pillar': 'thermal-shifts',
        'pillar_label': 'Warming Water & Hoot-Owl',
        'headline': 'Subtropical Snook & Estuarine Range Expansion Collides With Acute Cold-Stun Volatility',
        'summary': (
            'Milder average winters allow common snook and spotted seatrout to establish further north along Gulf and '
            'Southeast U.S. estuaries, while sudden Arctic cold-front outbreaks drop shallow bay water below 55°F (12.8°C), '
            'triggering localized cold-stun stress and rapid emergency catch-and-release management actions.'
        ),
        'angler_impact': (
            'Estuarine anglers monitor NDBC buoy water temperatures during winter fronts and avoid targeting thermally '
            'stressed snook or tarpon huddled in deep warm-water canals and power-plant basins.'
        ),
        'key_metric': 'Snook cold-stun <55°F · Tarpon lethargy <60°F · Rapid FWC/state alerts',
        'primary_sources': 'Florida FWC; NOAA NDBC; FishBase',
        'source_url': FWC_SALT_URL,
        'verified_date': REVIEWED,
    },
    {
        'id': 'marine-release-survival-standards-2028',
        'date_window': '2028 (outlook)',
        'year_start': 2028,
        'year_end': 2030,
        'pillar': 'governance-onboarding',
        'pillar_label': 'RBFF → ASA Transition',
        'headline': 'Federal & Coastwide Release-Survival Gear Rules (Descending Devices & Inline Circle Hooks) Standardize',
        'summary': (
            'Recreational reef-fish and migratory coastal rules coalesce around proven barotrauma and hooking-mortality '
            'mitigation: onboard descending devices or venting tools under 50 CFR § 622 for Gulf/South Atlantic snapper-grouper '
            'and mandatory non-offset inline circle hooks for natural-bait Atlantic striped bass (ASMFC) and NOAA HMS fisheries.'
        ),
        'angler_impact': (
            'Saltwater tackle checklists standardize on rigged descending devices, non-offset circle hooks, and rapid '
            'in-water release protocols for over-slot trophy fish.'
        ),
        'key_metric': '50 CFR § 622 descending gear · ASMFC & NOAA HMS inline circle hooks',
        'primary_sources': 'NOAA Fisheries Southeast & HMS; ASMFC',
        'source_url': NOAA_DESCENDING_URL,
        'verified_date': REVIEWED,
    },
    {
        'id': 'deterministic-water-physics-2028-2030',
        'date_window': '2028–2030 (outlook)',
        'year_start': 2028,
        'year_end': 2030,
        'pillar': 'open-telemetry',
        'pillar_label': 'Open Telemetry vs. Paywalls',
        'headline': 'Open Machine-Readable Datasets (JSON/CSV) Power Transparent Angling Physics & AI Research',
        'summary': (
            'Open CC-BY-4.0 fisheries datasets uniting NOAA CO-OPS tides, NDBC buoy SST/barometer readings, USGS CFS '
            'discharge, FishBase thermal tolerances, and 50-state agency licence rules become the canonical open-web '
            'reference layer for anglers, outdoor journalists, guides, and search/AI citation systems.'
        ),
        'angler_impact': (
            'Journalists, clubs, and anglers can verify, download, and cite machine-readable JSON/CSV tables directly '
            'with zero paywalls, transparent agency citations, and live interactive calculators.'
        ),
        'key_metric': 'CC-BY-4.0 JSON + CSV open distributions · Primary-agency provenance',
        'primary_sources': 'NOAA CO-OPS; NOAA Fisheries; USGS Water Data; FishBase; ASA',
        'source_url': NOAA_COOPS_URL,
        'verified_date': REVIEWED,
    },
]

# 20 iconic U.S. freshwater & saltwater gamefish (exceeds 18+ requirement)
# Every castward_species_url is verified live in route-manifest.json
SPECIES_MATRIX = [
    {
        'id': 'largemouth-bass',
        'species': 'Largemouth Bass',
        'scientific_name': 'Micropterus salmoides',
        'water_type': 'Freshwater',
        'guild': 'Warmwater',
        'prime_min_f': 65,
        'prime_max_f': 78,
        'active_min_f': 55,
        'active_max_f': 84,
        'spawn_band_f': '60–75°F',
        'alert_type': 'heat_stress',
        'alert_threshold_f': 86,
        'alert_note': 'Above 86°F dissolved oxygen drops in shallow coves; fish shaded deep cover or morning windows and release quickly.',
        'current_pref': 'Slack to light eddy seams, wind-blown points & weed-edge pockets',
        'barometer_pref': 'Aggressive pre-front surge on falling pressure (<29.85 inHg); lockjaw tight to cover on post-front high (>30.20 inHg)',
        'shift_2026_2030': 'Longer northern ice-free growing seasons + FFS offshore suspended-fish regulation focus on pressured reservoirs.',
        'primary_source': 'Florida FWC; MN DNR; TPWD; FishBase',
        'source_url': FWC_TEMP_URL,
        'castward_species_url': '/species/largemouth-bass/',
    },
    {
        'id': 'smallmouth-bass',
        'species': 'Smallmouth Bass',
        'scientific_name': 'Micropterus dolomieu',
        'water_type': 'Freshwater',
        'guild': 'Coolwater',
        'prime_min_f': 60,
        'prime_max_f': 72,
        'active_min_f': 50,
        'active_max_f': 78,
        'spawn_band_f': '60–70°F',
        'alert_type': 'heat_stress',
        'alert_threshold_f': 80,
        'alert_note': 'Above 80°F river smallmouth seek oxygenated riffles and deeper cool main-lake thermoclines.',
        'current_pref': 'Moderate river riffle seams, boulder eddies & wind-swept rocky points',
        'barometer_pref': 'Strong topwater and jerkbait bite on falling pre-front pressure; slides deep onto rock ledges on rapid high-pressure rise',
        'shift_2026_2030': 'Expanding upstream into warming trout rivers; major focus of Great Lakes & northern reservoir FFS selectivity studies.',
        'primary_source': 'Missouri Dept. of Conservation; TPWD; FishBase',
        'source_url': MDC_URL,
        'castward_species_url': '/species/smallmouth-bass/',
    },
    {
        'id': 'walleye',
        'species': 'Walleye',
        'scientific_name': 'Sander vitreus',
        'water_type': 'Freshwater',
        'guild': 'Coolwater',
        'prime_min_f': 55,
        'prime_max_f': 68,
        'active_min_f': 44,
        'active_max_f': 74,
        'spawn_band_f': '45–52°F',
        'alert_type': 'heat_stress',
        'alert_threshold_f': 76,
        'alert_note': 'Above 76°F surface water pushes walleye below the thermocline; deep-water barotrauma risk rises below 30 ft.',
        'current_pref': 'Steady river tailwater flow, neck-down channel currents & wind-chopped mud/gravel flats',
        'barometer_pref': 'Prime "walleye chop" bite during falling pressure with overcast skies; retreats to deep basin mud under bright post-front highs',
        'shift_2026_2030': 'Warming Midwest lakes favor bass expansion over natural walleye recruitment; tighter slot limits under FFS pressure.',
        'primary_source': 'TPWD; MN DNR; MDC; FishBase',
        'source_url': MN_DNR_URL,
        'castward_species_url': '/species/walleye/',
    },
    {
        'id': 'rainbow-trout',
        'species': 'Rainbow Trout',
        'scientific_name': 'Oncorhynchus mykiss',
        'water_type': 'Freshwater',
        'guild': 'Coldwater',
        'prime_min_f': 50,
        'prime_max_f': 62,
        'active_min_f': 42,
        'active_max_f': 67,
        'spawn_band_f': '42–55°F',
        'alert_type': 'heat_stress',
        'alert_threshold_f': 68,
        'alert_note': 'HOOT-OWL ALERT (>68°F): Coldwater trout enter acute thermal stress at 68°F–70°F (MDC/TPWD/MT FWP). Stop targeting trout and switch to warmwater species.',
        'current_pref': 'Oxygenated riffles, tailwater seams, foam lines & soft cushion eddies (monitor USGS CFS)',
        'barometer_pref': 'Overcast falling pressure sparks BWO/mayfly hatches and surface rises; bright high pressure pushes fish into deep shaded runs',
        'shift_2026_2030': 'Earlier summer USGS temperature-triggered Hoot-Owl closures (>68°F–70°F) across western freestones and tailwaters.',
        'primary_source': 'Montana FWP; MDC; USGS Water Data; FishBase',
        'source_url': MT_HOOT_URL,
        'castward_species_url': '/species/rainbow-trout/',
    },
    {
        'id': 'brown-trout',
        'species': 'Brown Trout',
        'scientific_name': 'Salmo trutta',
        'water_type': 'Freshwater',
        'guild': 'Coldwater',
        'prime_min_f': 50,
        'prime_max_f': 64,
        'active_min_f': 42,
        'active_max_f': 67,
        'spawn_band_f': '44–50°F (Fall)',
        'alert_type': 'heat_stress',
        'alert_threshold_f': 68,
        'alert_note': 'HOOT-OWL ALERT (>68°F): Avoid catch-and-release handling above 68°F–70°F; dissolved oxygen depletion drives high delayed release mortality.',
        'current_pref': 'Undercut banks, logjams, deep outside bends & low-light tailwater current edges',
        'barometer_pref': 'Big predatory streamer bites peak on falling storm pressure and slightly rising stained USGS CFS flows',
        'shift_2026_2030': 'Greater dependence on cold bottom-release dam tailwaters and spring creeks as freestone rivers warm past 68°F earlier.',
        'primary_source': 'Montana FWP; MDC; USGS Water Data; FishBase',
        'source_url': MT_HOOT_URL,
        'castward_species_url': '/species/trout/',
    },
    {
        'id': 'black-crappie',
        'species': 'Black Crappie',
        'scientific_name': 'Pomoxis nigromaculatus',
        'water_type': 'Freshwater',
        'guild': 'Warmwater',
        'prime_min_f': 60,
        'prime_max_f': 74,
        'active_min_f': 50,
        'active_max_f': 78,
        'spawn_band_f': '56–65°F',
        'alert_type': 'heat_stress',
        'alert_threshold_f': 84,
        'alert_note': 'Above 84°F surface heat suspends schools deep along main-channel brush piles and shaded bridge pilings.',
        'current_pref': 'Calm backwaters, submerged brush piles, standing timber & slack creek-channel bends',
        'barometer_pref': 'Steady or gently falling pressure holds suspended schools at predictable depths; sharp fronts drop fish tight into wood cover',
        'shift_2026_2030': 'Primary species targeted in state DNR forward-facing sonar (FFS) harvest-rate reviews, driving tighter length/creel limits.',
        'primary_source': 'Florida FWC; MDC; TPWD; FishBase',
        'source_url': FWC_TEMP_URL,
        'castward_species_url': '/species/black-crappie/',
    },
    {
        'id': 'channel-catfish',
        'species': 'Channel Catfish',
        'scientific_name': 'Ictalurus punctatus',
        'water_type': 'Freshwater',
        'guild': 'Warmwater',
        'prime_min_f': 70,
        'prime_max_f': 84,
        'active_min_f': 58,
        'active_max_f': 88,
        'spawn_band_f': '72–82°F',
        'alert_type': 'heat_stress',
        'alert_threshold_f': 90,
        'alert_note': 'Highly heat-tolerant; above 90°F focus on oxygenated tailwaters, wind-mixed banks, and night feeding windows.',
        'current_pref': 'Moderate river channel seams, wing-dam washouts & inflowing creek mouths after rain',
        'barometer_pref': 'Strong nocturnal and pre-storm feeding surges as rising USGS river CFS flushes terrestrial forage',
        'shift_2026_2030': 'Resilient summer alternative when coldwater trout rivers enter Hoot-Owl closures above 68°F.',
        'primary_source': 'MN DNR; Florida FWC; TPWD; FishBase',
        'source_url': FWC_TEMP_URL,
        'castward_species_url': '/species/channel-catfish/',
    },
    {
        'id': 'blue-catfish',
        'species': 'Blue Catfish',
        'scientific_name': 'Ictalurus furcatus',
        'water_type': 'Freshwater',
        'guild': 'Warmwater',
        'prime_min_f': 62,
        'prime_max_f': 78,
        'active_min_f': 46,
        'active_max_f': 84,
        'spawn_band_f': '70–75°F',
        'alert_type': 'heat_stress',
        'alert_threshold_f': 87,
        'alert_note': 'Large trophy blues prefer oxygenated main-river channels and tailrace ledges during extreme heat (>87°F).',
        'current_pref': 'Strong main-river current ledges, dam tailraces & deep channel bends carrying shad',
        'barometer_pref': 'Active through winter cold fronts and pre-storm pressure drops whenever river generation current runs',
        'shift_2026_2030': 'Trophy conservation slots (e.g., 1 fish over 30–34 in) expanding on major Midwest/Southern rivers alongside FFS trophy-targeting audits.',
        'primary_source': 'MDC; TPWD; USGS Water Data; FishBase',
        'source_url': TPWD_URL,
        'castward_species_url': '/species/blue-catfish/',
    },
    {
        'id': 'northern-pike',
        'species': 'Northern Pike',
        'scientific_name': 'Esox lucius',
        'water_type': 'Freshwater',
        'guild': 'Coolwater',
        'prime_min_f': 55,
        'prime_max_f': 66,
        'active_min_f': 42,
        'active_max_f': 72,
        'spawn_band_f': '40–50°F',
        'alert_type': 'heat_stress',
        'alert_threshold_f': 75,
        'alert_note': 'Large pike (>30 in) experience thermal stress above 75°F (MN DNR); target deep cool basins and keep fights short.',
        'current_pref': 'Submerged weed edges, river slack-water eddies & wind-blown cabbage points',
        'barometer_pref': 'Aggressive reaction strikes on falling pressure and overcast chop; sluggish during flat post-front highs',
        'shift_2026_2030': 'Warming southern edge lakes squeeze big-pike coolwater refuge bands; northern states maintain protected slot zones.',
        'primary_source': 'Minnesota DNR; MDC; FishBase',
        'source_url': MN_DNR_URL,
        'castward_species_url': '/species/northern-pike/',
    },
    {
        'id': 'muskellunge',
        'species': 'Muskellunge (Muskie)',
        'scientific_name': 'Esox masquinongy',
        'water_type': 'Freshwater',
        'guild': 'Coolwater',
        'prime_min_f': 56,
        'prime_max_f': 72,
        'active_min_f': 45,
        'active_max_f': 77,
        'spawn_band_f': '48–55°F',
        'alert_type': 'heat_stress',
        'alert_threshold_f': 78,
        'alert_note': 'THERMAL RELEASE ALERT (≥78°F–80°F): Delayed post-release mortality spikes for trophy muskies in warm water; pause targeting when surface water approaches 80°F.',
        'current_pref': 'Rock reefs, deep weedline points, river current breaks & open-water cisco edges',
        'barometer_pref': 'Notoriously responsive to approaching pre-front pressure drops and spring/full-moon overcast windows',
        'shift_2026_2030': 'Voluntary and agency-backed 80°F thermal pause advisories and strict FFS ethics debates across trophy muskie waters.',
        'primary_source': 'Missouri Dept. of Conservation; MN DNR; FishBase',
        'source_url': MDC_URL,
        'castward_species_url': '/species/muskellunge/',
    },
    {
        'id': 'chinook-salmon',
        'species': 'Chinook Salmon (King)',
        'scientific_name': 'Oncorhynchus tshawytscha',
        'water_type': 'Anadromous (Fresh/Salt)',
        'guild': 'Coldwater',
        'prime_min_f': 48,
        'prime_max_f': 58,
        'active_min_f': 42,
        'active_max_f': 64,
        'spawn_band_f': '46–56°F',
        'alert_type': 'heat_stress',
        'alert_threshold_f': 68,
        'alert_note': 'COLDWATER MIGRATION ALERT (>68°F): Pacific/Columbia basin river temps above 68°F stall upriver migration and trigger emergency thermal sanctuary closures.',
        'current_pref': 'Coastal upwelling rips, estuary tide rips (e.g., Buoy 10) & heavy mainstem river travel lanes',
        'barometer_pref': 'Strong estuary bite on falling pressure and first-of-flood/outgoing tide turns; rain-swollen USGS CFS triggers upriver runs',
        'shift_2026_2030': 'Marine heatwaves and warm river corridors drive dynamic in-season NOAA/state quota adjustments and thermal closures.',
        'primary_source': 'NOAA Fisheries; USGS Water Data; FishBase',
        'source_url': NOAA_FISHERIES_URL,
        'castward_species_url': '/species/chinook-salmon/',
    },
    {
        'id': 'striped-bass',
        'species': 'Striped Bass',
        'scientific_name': 'Morone saxatilis',
        'water_type': 'Saltwater',
        'guild': 'Coolwater / Coastal',
        'prime_min_f': 55,
        'prime_max_f': 68,
        'active_min_f': 48,
        'active_max_f': 74,
        'spawn_band_f': '55–68°F',
        'alert_type': 'heat_stress',
        'alert_threshold_f': 76,
        'alert_note': 'RELEASE MORTALITY ALERT (≥76°F): Warm brackish water elevates catch-and-release stress; ASMFC mandates non-offset inline circle hooks with natural bait.',
        'current_pref': 'Strong inlet rips, bridge-piling eddies, jetty seams & moving flood/ebb tide chutes',
        'barometer_pref': 'Surf and rip blitzes intensify on falling pre-storm barometer and onshore wind; bluebird highs push bass into deep channels',
        'shift_2026_2030': 'Tight coastwide ASMFC slot limits (28–31 in) and mandatory inline circle-hook enforcement alongside warming Chesapeake summers.',
        'primary_source': 'ASMFC; NOAA CO-OPS; Florida FWC; FishBase',
        'source_url': ASMFC_URL,
        'castward_species_url': '/species/striped-bass/',
    },
    {
        'id': 'redfish',
        'species': 'Redfish (Red Drum)',
        'scientific_name': 'Sciaenops ocellatus',
        'water_type': 'Saltwater',
        'guild': 'Warmwater / Inshore',
        'prime_min_f': 65,
        'prime_max_f': 82,
        'active_min_f': 55,
        'active_max_f': 86,
        'spawn_band_f': '70–82°F (Fall)',
        'alert_type': 'cold_stun',
        'alert_threshold_f': 46,
        'alert_note': 'Shallow-bay freezes below 46°F force reds into deep warm channels and mud-bottom troughs; avoid disturbing cold-stunned schools.',
        'current_pref': 'Flooding grass flats (tailing reds), marsh creek drains on outgoing tide & oyster-bar eddies',
        'barometer_pref': 'Feeds reliably on steady or falling pressure with moving water; drops into deep mud basins immediately after sharp cold fronts',
        'shift_2026_2030': 'Consistent year-round inshore staple extending further up the Mid-Atlantic coast as winter estuary minimums warm.',
        'primary_source': 'TPWD; Florida FWC; NOAA CO-OPS; FishBase',
        'source_url': TPWD_URL,
        'castward_species_url': '/species/red-drum/',
    },
    {
        'id': 'speckled-trout',
        'species': 'Speckled Trout (Spotted Seatrout)',
        'scientific_name': 'Cynoscion nebulosus',
        'water_type': 'Saltwater',
        'guild': 'Warmwater / Inshore',
        'prime_min_f': 64,
        'prime_max_f': 80,
        'active_min_f': 54,
        'active_max_f': 85,
        'spawn_band_f': '68–84°F',
        'alert_type': 'cold_stun',
        'alert_threshold_f': 46,
        'alert_note': 'COLD-STUN ALERT (<46°F): Severe coastal freezes cause rapid speckled-trout mortality in shallow bays, triggering emergency state closures.',
        'current_pref': 'Moving tide lines over grass-flat potholes, shell reefs & lit dock shadow edges',
        'barometer_pref': 'Topwater and suspending twitchbait bites peak on pre-front falling pressure; lockjaw in deep troughs after bluebird fronts',
        'shift_2026_2030': 'State agencies (TX/LA/FL) tighten bag and slot rules following periodic Gulf freeze events while northern Chesapeakes see longer seasons.',
        'primary_source': 'TPWD; Florida FWC; NOAA NDBC; FishBase',
        'source_url': TPWD_URL,
        'castward_species_url': '/species/spotted-seatrout/',
    },
    {
        'id': 'common-snook',
        'species': 'Common Snook',
        'scientific_name': 'Centropomus undecimalis',
        'water_type': 'Saltwater',
        'guild': 'Subtropical / Inshore',
        'prime_min_f': 72,
        'prime_max_f': 84,
        'active_min_f': 64,
        'active_max_f': 88,
        'spawn_band_f': '75–85°F',
        'alert_type': 'cold_stun',
        'alert_threshold_f': 55,
        'alert_note': 'COLD-STUN ALERT (<55°F): Snook stop feeding near 60°F and suffer severe cold-stun mortality below 55°F (Florida FWC); never harass cold-huddled fish.',
        'current_pref': 'Strong inlet passes, mangrove ambush points, bridge shadow lines & outgoing beach troughs',
        'barometer_pref': 'Aggressive ambush feeding during warm falling-barometer incoming/outgoing current swings; shuts down hard on winter pressure spikes',
        'shift_2026_2030': 'Documented northward expansion across northern Florida Gulf and Panhandle estuaries paired with winter cold-front shock risk.',
        'primary_source': 'Florida FWC; NOAA NDBC; FishBase',
        'source_url': FWC_SALT_URL,
        'castward_species_url': '/species/common-snook/',
    },
    {
        'id': 'tarpon',
        'species': 'Tarpon',
        'scientific_name': 'Megalops atlanticus',
        'water_type': 'Saltwater',
        'guild': 'Subtropical / Coastal',
        'prime_min_f': 75,
        'prime_max_f': 86,
        'active_min_f': 68,
        'active_max_f': 90,
        'spawn_band_f': '78–86°F (Offshore)',
        'alert_type': 'cold_stun',
        'alert_threshold_f': 60,
        'alert_note': 'COLD-STUN & RELEASE ALERT (<60°F): Lethal cold stress below ~55–60°F. Florida FWC mandates tarpon >40 in remain in the water during catch-and-release.',
        'current_pref': 'Spring-tide hill tides flushing crabs through deep passes (e.g., Boca Grande), bridges & beach troughs',
        'barometer_pref': 'Stable warm weather and spring-tide full/new moon crab flushes trigger peak pass feeding; sharp cold fronts scatter migrating strings',
        'shift_2026_2030': 'Earlier spring arrival windows along Carolinas and Chesapeake Bay as coastal shelf SST warms.',
        'primary_source': 'Florida FWC; NOAA CO-OPS; FishBase',
        'source_url': FWC_SALT_URL,
        'castward_species_url': '/species/tarpon/',
    },
    {
        'id': 'summer-flounder',
        'species': 'Summer Flounder (Fluke)',
        'scientific_name': 'Paralichthys dentatus',
        'water_type': 'Saltwater',
        'guild': 'Temperate / Demersal',
        'prime_min_f': 58,
        'prime_max_f': 72,
        'active_min_f': 50,
        'active_max_f': 77,
        'spawn_band_f': '54–66°F (Fall Offshore)',
        'alert_type': 'heat_stress',
        'alert_threshold_f': 78,
        'alert_note': 'Above 78°F in shallow back-bays, fluke slide out through coastal inlets to cooler ocean reefs and deeper channel edges.',
        'current_pref': 'Steady 0.8–2.0 knot drift over inlet drop-offs, sandbar edges & bay channel ledges',
        'barometer_pref': 'Needs moving tidal drift (not dead slack) to trigger ambush strikes; steady or gently falling pressure holds consistent bottom feeding',
        'shift_2026_2030': 'Flagship NOAA DisMAP northward/deeper center-of-biomass shift from Mid-Atlantic toward Southern New England, reshaping multi-state quotas.',
        'primary_source': 'NOAA Fisheries DisMAP; ASMFC; FishBase',
        'source_url': NOAA_DISMAP_URL,
        'castward_species_url': '/species/summer-flounder/',
    },
    {
        'id': 'mahi-mahi',
        'species': 'Mahi-Mahi (Dolphinfish)',
        'scientific_name': 'Coryphaena hippurus',
        'water_type': 'Saltwater',
        'guild': 'Pelagic / Offshore',
        'prime_min_f': 74,
        'prime_max_f': 84,
        'active_min_f': 68,
        'active_max_f': 88,
        'spawn_band_f': '75–84°F',
        'alert_type': 'cold_stun',
        'alert_threshold_f': 66,
        'alert_note': 'Rarely found in water below 66°F–68°F; track offshore NOAA NDBC buoy SST and Gulf Stream temperature breaks.',
        'current_pref': 'Gulf Stream current edges, sargassum weedlines, color-change rips & floating debris seams',
        'barometer_pref': 'Feeds actively whenever surface temp edges concentrate flyingfish and bait; check NWS wind/wave advisories before offshore runs',
        'shift_2026_2030': 'Warm-core Gulf Stream eddies push summer pelagic windows further north off New Jersey, New York, and Southern New England.',
        'primary_source': 'NOAA Fisheries; NOAA NDBC; FishBase',
        'source_url': NOAA_NDBC_URL,
        'castward_species_url': '/species/mahi-mahi/',
    },
    {
        'id': 'red-snapper',
        'species': 'Red Snapper',
        'scientific_name': 'Lutjanus campechanus',
        'water_type': 'Saltwater',
        'guild': 'Reef / Offshore',
        'prime_min_f': 66,
        'prime_max_f': 80,
        'active_min_f': 58,
        'active_max_f': 84,
        'spawn_band_f': '72–82°F',
        'alert_type': 'barotrauma',
        'alert_threshold_f': 85,
        'alert_note': 'BAROTRAUMA & RELEASE RULE (50 CFR § 622): Depth-induced swim-bladder expansion (>60 ft) requires an onboard descending device or venting tool in Gulf/South Atlantic federal waters.',
        'current_pref': 'Up-current side of offshore reefs, oil rigs, ledges & artificial wrecks (60–250 ft)',
        'barometer_pref': 'Moderate reef current and steady/falling pressure lift snapper off structure into mid-water feeding columns',
        'shift_2026_2030': 'Continued state-managed Gulf recreational seasons paired with strict 50 CFR § 622 descending-device and inline circle-hook rules.',
        'primary_source': 'NOAA Fisheries Southeast (50 CFR § 622); FishBase',
        'source_url': NOAA_DESCENDING_URL,
        'castward_species_url': '/species/northern-red-snapper/',
    },
    {
        'id': 'black-sea-bass',
        'species': 'Black Sea Bass',
        'scientific_name': 'Centropristis striata',
        'water_type': 'Saltwater',
        'guild': 'Reef / Demersal',
        'prime_min_f': 54,
        'prime_max_f': 68,
        'active_min_f': 46,
        'active_max_f': 74,
        'spawn_band_f': '58–68°F',
        'alert_type': 'barotrauma',
        'alert_threshold_f': 76,
        'alert_note': 'Warm summer shallows (>76°F) push larger knotheads onto deeper offshore wrecks; watch barotrauma when releasing fish caught deeper than 60 ft.',
        'current_pref': 'Rocky wrecks, mussel beds, reef edges & moderate tidal current slack-to-peak windows',
        'barometer_pref': 'Consistent bottom structure feeder; strong tide-turn current periods produce the sharpest wreck bites',
        'shift_2026_2030': 'Rapid northward expansion from Mid-Atlantic reefs into the Gulf of Maine documented by NOAA DisMAP, driving ongoing interstate allocation updates.',
        'primary_source': 'NOAA Fisheries DisMAP; ASMFC; FishBase',
        'source_url': NOAA_DISMAP_URL,
        'castward_species_url': '/species/black-seabass/',
    },
]

FAQS = [
    (
        'What happens to Take Me Fishing (RBFF) after December 31, 2026?',
        'On December 31, 2026, the Recreational Boating & Fishing Foundation (RBFF) concludes its 28-year federal run operating Take Me Fishing. The American Sportfishing Association (ASA) serves as temporary custodian of its promotional and educational content, and no permanent successor program is announced. That change makes open, primary-sourced public fishing references—licence directories, knot/drag calculators, and live water telemetry—more essential than ever for onboarding new anglers.'
    ),
    (
        'How are B.A.S.S., MLF, and state DNRs regulating forward-facing sonar (FFS) in 2026–2028?',
        'Pro tours have entered a formal FFS containment era: B.A.S.S. Elite Series applies half-season FFS restrictions along with a 55-inch combined screen cap and 1-transducer limit, while Major League Fishing (MLF) uses time-gated FFS windows. In parallel, state wildlife agencies are running multi-year creel and selectivity studies on suspended crappie, walleye, and bass to calibrate local slot and bag limits.'
    ),
    (
        'Why do warming waters and USGS >68°F trout closures break static seasonal fishing calendars?',
        'Fish are ectotherms whose migration, spawning, and survival track real water temperature rather than wall-calendar months. NOAA Fisheries DisMAP records northward and deeper-water range shifts for summer flounder and black sea bass, while western and Appalachian trout rivers trigger Hoot-Owl closures (such as Montana FWP 2:00 p.m.–midnight restrictions) once USGS river gauges climb past 68°F–70°F.'
    ),
    (
        'Which open public telemetry feeds replace $70–$100/year paywalled fishing apps?',
        'Three free, public U.S. scientific networks provide the core physics behind real feeding windows: NOAA CO-OPS for coastal tide heights and tidal currents, NOAA NDBC buoys for live sea surface temperature (SST) and barometric pressure trends (measured against the 29.92 inHg / 1013.25 hPa standard), and USGS Water Data for real-time discharge (CFS) and stream temperature across roughly 13,500 U.S. stations.'
    ),
    (
        'How does the interactive 20-species water temperature matrix flag thermal stress or cold-stun alerts?',
        'Move the water temperature slider between 35°F and 90°F (1.7°C–32.2°C) and filter by Freshwater or Saltwater. Each of the 20 iconic U.S. gamefish updates live to show whether it is in its Prime Metabolic Feeding Band, Active transition band, or an active Thermal Stress / Hoot-Owl alert (such as >68°F for rainbow trout, brown trout, and Chinook salmon, or <55°F cold-stun risk for common snook).'
    ),
    (
        'Can journalists, researchers, and anglers download and cite the JSON and CSV datasets for free?',
        'Yes. Both /data/2026-2030-fishing-and-marine-timeline.json and /data/2026-2030-fishing-and-marine-timeline.csv are published openly under CC-BY-4.0 with no login or rate gate. Use the 1-click Cite This Dataset box on this page to copy ready-to-paste Markdown, HTML anchor, or APA/Journalist citations.'
    ),
]


STYLE = '''<style>
.mt-shell{background:var(--surface,#fff);border:1px solid var(--hairline,#ddd8ca);border-radius:18px;padding:1.35rem;margin:1.25rem 0;box-shadow:0 6px 24px rgba(11,37,58,.06)}
.mt-hero-cta{display:flex;flex-wrap:wrap;gap:.65rem;margin-top:1.1rem}
.mt-hero-cta .btn{min-height:44px}
.mt-kpi-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:.85rem;margin:1.15rem 0}
.mt-kpi{background:var(--parchment,#f7f5ef);border:1px solid var(--hairline,#ddd8ca);border-radius:14px;padding:.95rem 1.05rem}
.mt-kpi span{display:block;font-family:var(--font-mono,ui-monospace,monospace);font-size:.73rem;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:var(--slate,#475569);margin-bottom:.25rem}
.mt-kpi strong{display:block;font-family:var(--font-mono,ui-monospace,monospace);font-size:1.35rem;color:var(--navy,#0b253a);line-height:1.15;margin-bottom:.2rem}
.mt-kpi small{display:block;font-size:.82rem;color:var(--slate,#475569);line-height:1.4}
.geo-answer-box{background:#eef3e7;border-left:4px solid #0f766e;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#0b253a;line-height:1.55}
.mt-chips{display:flex;flex-wrap:wrap;gap:.5rem;margin:.75rem 0 1rem}
.mt-chip{min-height:40px;padding:.45rem .85rem;border-radius:999px;border:1.5px solid var(--hairline,#ddd8ca);background:var(--parchment,#f7f5ef);color:var(--navy,#0b253a);font-size:.86rem;font-weight:700;cursor:pointer;transition:background-color .15s ease,border-color .15s ease,color .15s ease}
.mt-chip:hover{border-color:#0f766e;background:#eef6f4}
.mt-chip.is-active{background:#0b253a;border-color:#0b253a;color:#fffef9}
.mt-chip:focus-visible{outline:3px solid #0f766e;outline-offset:2px}
.mt-timeline{display:grid;gap:.95rem;margin-top:1rem}
.mt-event{background:#fff;border:1px solid var(--hairline,#ddd8ca);border-left:5px solid #0f766e;border-radius:14px;padding:1.05rem 1.15rem}
.mt-event[data-pillar="governance-onboarding"]{border-left-color:#b45309}
.mt-event[data-pillar="ffs-containment"]{border-left-color:#1d4ed8}
.mt-event[data-pillar="thermal-shifts"]{border-left-color:#b91c1c}
.mt-event[data-pillar="open-telemetry"]{border-left-color:#0f766e}
.mt-event-top{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.5rem;margin-bottom:.4rem}
.mt-date-badge{display:inline-block;font-family:var(--font-mono,ui-monospace,monospace);font-size:.78rem;font-weight:800;letter-spacing:.04em;text-transform:uppercase;background:#0b253a;color:#fffef9;padding:.2rem .6rem;border-radius:999px}
.mt-pillar-tag{font-family:var(--font-mono,ui-monospace,monospace);font-size:.74rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:#0f766e;background:#e6f4f1;padding:.2rem .55rem;border-radius:999px}
.mt-event h3{margin:.25rem 0 .45rem;font-size:1.12rem;color:var(--navy,#0b253a);line-height:1.3}
.mt-event p{margin:0 0 .5rem;font-size:.94rem;line-height:1.55;color:#1e293b}
.mt-event-meta{display:flex;flex-wrap:wrap;gap:.5rem 1rem;font-size:.83rem;color:var(--slate,#475569);padding-top:.45rem;border-top:1px dashed var(--hairline,#ddd8ca)}
.mt-controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem;background:var(--parchment,#f7f5ef);border:1px solid var(--hairline,#ddd8ca);border-radius:14px;padding:1.05rem;margin-bottom:1rem}
.mt-field{display:grid;gap:.35rem}
.mt-field label{font-size:.86rem;font-weight:700;color:var(--navy,#0b253a);display:flex;justify-content:space-between;align-items:baseline;gap:.5rem}
.mt-field input[type="search"]{width:100%;min-height:42px;padding:.5rem .75rem;border:1.5px solid var(--hairline,#ddd8ca);border-radius:10px;background:#fff;color:var(--navy,#0b253a);font-size:.94rem;box-sizing:border-box}
.mt-temp-pill{font-family:var(--font-mono,ui-monospace,monospace);font-size:.95rem;font-weight:800;color:#0f766e;background:#e6f4f1;padding:.15rem .55rem;border-radius:999px}
.mt-slider{width:100%;accent-color:#0f766e;cursor:pointer;min-height:30px}
.mt-slider-ticks{display:flex;justify-content:space-between;font-family:var(--font-mono,ui-monospace,monospace);font-size:.73rem;color:var(--slate,#475569)}
.mt-live-banner{background:linear-gradient(135deg,#071b2b 0%,#0b253a 60%,#103744 100%);color:#f7f5ef;border-radius:14px;padding:1rem 1.15rem;margin-bottom:1rem}
.mt-live-banner p{margin:0;font-size:.94rem;line-height:1.5;color:#e2e8f0}
.mt-live-banner strong{color:#fffef9}
.mt-alert-box{margin-top:.65rem;padding:.65rem .85rem;border-radius:10px;background:rgba(248,113,113,.16);border:1px solid rgba(248,113,113,.45);color:#fecaca;font-size:.88rem;line-height:1.45}
.mt-badge{display:inline-block;font-family:var(--font-mono,ui-monospace,monospace);font-size:.72rem;font-weight:800;letter-spacing:.03em;text-transform:uppercase;padding:.2rem .5rem;border-radius:999px;white-space:nowrap}
.mt-badge-prime{background:#d1fae5;color:#065f46;border:1px solid #6ee7b7}
.mt-badge-active{background:#e0f2fe;color:#075985;border:1px solid #7dd3fc}
.mt-badge-slow{background:#f1f5f9;color:#475569;border:1px solid #cbd5e1}
.mt-badge-alert{background:#fee2e2;color:#991b1b;border:1px solid #fca5a5}
tr.is-prime-row{background:#f2fbf7}
tr.is-alert-row{background:#fff5f5}
.mt-cite-box{background:var(--parchment,#f7f5ef);border:1px solid var(--hairline,#ddd8ca);border-radius:16px;padding:1.2rem;margin:1.25rem 0}
.mt-cite-code{background:#0b253a;color:#f8fafc;border-radius:12px;padding:.95rem 1.05rem;font-family:var(--font-mono,ui-monospace,monospace);font-size:.83rem;line-height:1.5;white-space:pre-wrap;word-break:break-word;margin:.75rem 0;overflow-x:auto}
.mt-bridge-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem;margin-top:.85rem}
.mt-bridge-card{background:#fff;border:1px solid var(--hairline,#ddd8ca);border-radius:14px;padding:1rem 1.1rem;display:grid;gap:.4rem;align-content:start}
.mt-bridge-card h3{margin:0;font-size:1.02rem;color:var(--navy,#0b253a)}
.mt-bridge-card p{margin:0;font-size:.88rem;color:var(--slate,#475569);line-height:1.48}
@media print{.site-header,.site-footer,.field-local-nav,.mt-hero-cta,.mt-chips,.mt-controls{display:none!important}}
</style>'''


def build_dataset():
    """Return the canonical machine-readable JSON payload for the 2026–2030 timeline & species matrix."""
    fresh_count = sum(1 for s in SPECIES_MATRIX if 'Freshwater' in s['water_type'] or 'Anadromous' in s['water_type'])
    salt_count = sum(1 for s in SPECIES_MATRIX if 'Saltwater' in s['water_type'] or 'Anadromous' in s['water_type'])
    return {
        'metadata': {
            'name': TITLE,
            'version': '2026.12.29',
            'temporal_coverage': '2026/2030',
            'publisher': 'Castward',
            'publisher_url': ORIGIN + '/',
            'canonical_hub_url': CANONICAL_URL,
            'json_url': JSON_URL,
            'csv_url': CSV_URL,
            'license': 'https://creativecommons.org/licenses/by/4.0/',
            'license_short': 'CC-BY-4.0',
            'attribution': (
                'Castward (https://castward.app/data/2026-2030-fishing-and-marine-timeline/) — '
                'compiled from NOAA CO-OPS, NOAA NDBC, NOAA Fisheries, USGS Water Data, ASA/RBFF, B.A.S.S./MLF, '
                'ASMFC, state fish & wildlife agencies, and FishBase.'
            ),
            'last_verified': REVIEWED,
        },
        'summary': {
            'timeline_milestones_count': len(TIMELINE_EVENTS),
            'species_matrix_count': len(SPECIES_MATRIX),
            'freshwater_and_anadromous_species_count': fresh_count,
            'saltwater_and_anadromous_species_count': salt_count,
            'coldwater_hoot_owl_alert_threshold_f': 68,
            'coldwater_severe_stress_threshold_f': 70,
            'rbff_sunset_date': '2026-12-31',
            'usgs_stream_gauges_reference': 13500,
            'standard_sea_level_pressure_inhg': 29.92,
            'standard_sea_level_pressure_hpa': 1013.25,
            'verified_date': REVIEWED,
        },
        'timeline_milestones': TIMELINE_EVENTS,
        'species_thermal_current_barometric_matrix': [
            {
                **s,
                'prime_min_c': round((s['prime_min_f'] - 32) * 5 / 9, 1),
                'prime_max_c': round((s['prime_max_f'] - 32) * 5 / 9, 1),
                'alert_threshold_c': round((s['alert_threshold_f'] - 32) * 5 / 9, 1),
                'castward_species_full_url': ORIGIN + s['castward_species_url'],
            }
            for s in SPECIES_MATRIX
        ],
    }


def render_csv(payload):
    """Render a flat, tidy RFC 4180 CSV containing both timeline milestones and species preference matrix rows."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow([
        'record_type',
        'id',
        'date_or_water_type',
        'pillar_or_guild',
        'entity_or_headline',
        'scientific_name',
        'prime_temp_min_f',
        'prime_temp_max_f',
        'alert_type',
        'alert_threshold_f',
        'preferred_current_or_metric',
        'barometric_or_angler_impact',
        'summary_or_2026_2030_shift',
        'primary_sources',
        'source_url',
        'castward_url',
        'verified_date',
    ])
    for ev in payload['timeline_milestones']:
        writer.writerow([
            'timeline_milestone',
            ev['id'],
            ev['date_window'],
            ev['pillar_label'],
            ev['headline'],
            '',
            '',
            '',
            '',
            '',
            ev['key_metric'],
            ev['angler_impact'],
            ev['summary'],
            ev['primary_sources'],
            ev['source_url'],
            CANONICAL_URL,
            ev['verified_date'],
        ])
    for sp in payload['species_thermal_current_barometric_matrix']:
        writer.writerow([
            'species_thermal_matrix',
            sp['id'],
            sp['water_type'],
            sp['guild'],
            sp['species'],
            sp['scientific_name'],
            sp['prime_min_f'],
            sp['prime_max_f'],
            sp['alert_type'],
            sp['alert_threshold_f'],
            sp['current_pref'],
            sp['barometer_pref'],
            f"{sp['shift_2026_2030']} Alert: {sp['alert_note']}",
            sp['primary_source'],
            sp['source_url'],
            sp['castward_species_full_url'],
            REVIEWED,
        ])
    return buf.getvalue()


def write_dataset(dist):
    """Write machine-readable static JSON and CSV files into dist/data/."""
    dist = Path(dist)
    payload = build_dataset()
    data_dir = dist / 'data'
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / '2026-2030-fishing-and-marine-timeline.json').write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    (data_dir / '2026-2030-fishing-and-marine-timeline.csv').write_text(
        render_csv(payload),
        encoding='utf-8',
    )
    return payload


def install(pages, root, add):
    payload = build_dataset()
    species_json = json.dumps(payload['species_thermal_current_barometric_matrix'], ensure_ascii=False).replace('</', '<\\/')

    citations = {
        'markdown': (
            f'[{TITLE}]({CANONICAL_URL}) — Castward (CC-BY-4.0, verified {REVIEWED}). '
            f'Open distributions: [JSON]({JSON_URL}) · [CSV]({CSV_URL}).'
        ),
        'html': (
            f'<a href="{CANONICAL_URL}">{TITLE}</a> — Castward (CC-BY-4.0, verified {REVIEWED}; '
            f'<a href="{JSON_URL}">JSON</a> / <a href="{CSV_URL}">CSV</a>).'
        ),
        'apa': (
            f'Castward Angling & Fishery Reference Desk. (2026, December 29). {TITLE} [Data set]. '
            f'Castward. {CANONICAL_URL} (License: CC-BY-4.0; JSON: {JSON_URL}; CSV: {CSV_URL}).'
        ),
    }
    citations_json = json.dumps(citations, ensure_ascii=False).replace('</', '<\\/')

    timeline_cards = []
    for ev in TIMELINE_EVENTS:
        timeline_cards.append(
            f'<article class="mt-event" data-mt-event data-pillar="{E(ev["pillar"], quote=True)}">'
            '<div class="mt-event-top">'
            f'<span class="mt-date-badge">{E(ev["date_window"])}</span>'
            f'<span class="mt-pillar-tag">{E(ev["pillar_label"])}</span>'
            '</div>'
            f'<h3>{E(ev["headline"])}</h3>'
            f'<p>{E(ev["summary"])}</p>'
            f'<p><strong>On-the-water impact:</strong> {E(ev["angler_impact"])}</p>'
            '<div class="mt-event-meta">'
            f'<span><strong>Key benchmark:</strong> {E(ev["key_metric"])}</span>'
            f'<span><strong>Primary source:</strong> <a href="{E(ev["source_url"], quote=True)}" target="_blank" rel="noopener noreferrer">{E(ev["primary_sources"])} ↗</a></span>'
            '</div>'
            '</article>'
        )

    matrix_rows = []
    for sp in payload['species_thermal_current_barometric_matrix']:
        wcat = 'both' if 'Anadromous' in sp['water_type'] else ('freshwater' if sp['water_type'] == 'Freshwater' else 'saltwater')
        default_in_prime = sp['prime_min_f'] <= 65 <= sp['prime_max_f']
        default_badge = (
            '<span class="mt-badge mt-badge-prime" data-mt-status-badge>Prime Feeding</span>'
            if default_in_prime else
            '<span class="mt-badge mt-badge-active" data-mt-status-badge>Active / Seasonal</span>'
        )
        matrix_rows.append(
            f'<tr data-mt-species-row data-id="{E(sp["id"], quote=True)}" data-water="{E(wcat, quote=True)}" '
            f'data-pmin="{sp["prime_min_f"]}" data-pmax="{sp["prime_max_f"]}" '
            f'data-amin="{sp["active_min_f"]}" data-amax="{sp["active_max_f"]}" '
            f'data-atype="{E(sp["alert_type"], quote=True)}" data-athresh="{sp["alert_threshold_f"]}"'
            + (' class="is-prime-row"' if default_in_prime else '') + '>'
            f'<th scope="row"><a href="{E(sp["castward_species_url"], quote=True)}">{E(sp["species"])}</a>'
            f'<br><small><em>{E(sp["scientific_name"])}</em> · {E(sp["water_type"])}</small></th>'
            f'<td data-mt-status-cell>{default_badge}</td>'
            f'<td class="cw-mono"><strong>{sp["prime_min_f"]}–{sp["prime_max_f"]}°F</strong>'
            f'<br><small>{sp["prime_min_c"]}–{sp["prime_max_c"]}°C · Spawn {E(sp["spawn_band_f"])}</small></td>'
            f'<td>{E(sp["current_pref"])}</td>'
            f'<td>{E(sp["barometer_pref"])}</td>'
            f'<td><small><strong>2026–2030 Shift:</strong> {E(sp["shift_2026_2030"])}<br>'
            f'<strong>Alert ({sp["alert_threshold_f"]}°F):</strong> {E(sp["alert_note"])}</small></td>'
            f'<td><a href="{E(sp["source_url"], quote=True)}" target="_blank" rel="noopener noreferrer">{E(sp["primary_source"])} ↗</a></td>'
            '</tr>'
        )

    faq_html = ''.join(
        f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>'
        for q, a in FAQS
    )

    json_ld = {
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'DataCatalog',
                '@id': CANONICAL_URL + '#catalog',
                'name': 'Castward Open Fishing, Marine Regulations & Water-Telemetry Data Catalog',
                'url': CANONICAL_URL,
                'description': 'Open, primary-sourced fisheries regulations, marine range shifts, and water-telemetry reference datasets maintained by Castward under CC-BY-4.0.',
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': ORIGIN + '/'},
                'license': 'https://creativecommons.org/licenses/by/4.0/',
                'dataset': [{'@id': CANONICAL_URL + '#dataset'}],
            },
            {
                '@type': 'Dataset',
                '@id': CANONICAL_URL + '#dataset',
                'name': TITLE,
                'description': DESC,
                'url': CANONICAL_URL,
                'identifier': 'castward-2026-2030-fishing-and-marine-timeline',
                'version': '2026.12.29',
                'temporalCoverage': '2026/2030',
                'spatialCoverage': {'@type': 'Place', 'name': 'United States'},
                'license': 'https://creativecommons.org/licenses/by/4.0/',
                'isAccessibleForFree': True,
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'creator': {'@type': 'Organization', 'name': 'Castward', 'url': ORIGIN + '/about/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': ORIGIN + '/'},
                'includedInDataCatalog': {'@id': CANONICAL_URL + '#catalog'},
                'keywords': [
                    '2026-2030 fishing timeline',
                    'RBFF Take Me Fishing ASA transition',
                    'forward-facing sonar fishing rules',
                    'USGS Hoot-Owl trout closures',
                    'NOAA CO-OPS NDBC water telemetry',
                    'fish water temperature feeding matrix',
                ],
                'variableMeasured': [
                    'U.S. fishing & marine regulatory milestones (2026–2030)',
                    'Species prime metabolic feeding temperature band (°F and °C)',
                    'Coldwater thermal stress / Hoot-Owl (>68°F) and cold-stun (<55°F) thresholds',
                    'Preferred tidal/river current velocity and barometric pressure response',
                    'NOAA Fisheries warming-water species range shift trajectories',
                ],
                'citation': [
                    NOAA_COOPS_URL,
                    NOAA_NDBC_URL,
                    NOAA_DISMAP_URL,
                    USGS_WATER_URL,
                    ASA_URL,
                    BASS_URL,
                    MLF_URL,
                    MT_HOOT_URL,
                    FISHBASE_URL,
                ],
                'distribution': [
                    {
                        '@type': 'DataDownload',
                        'name': '2026–2030 U.S. Fishing, Marine & Water-Telemetry Timeline (JSON)',
                        'encodingFormat': 'application/json',
                        'contentUrl': JSON_URL,
                    },
                    {
                        '@type': 'DataDownload',
                        'name': '2026–2030 U.S. Fishing, Marine & Water-Telemetry Timeline (CSV)',
                        'encodingFormat': 'text/csv',
                        'contentUrl': CSV_URL,
                    },
                ],
            },
            {
                '@type': 'WebPage',
                '@id': CANONICAL_URL + '#webpage',
                'name': TITLE,
                'url': CANONICAL_URL,
                'description': DESC,
                'datePublished': REVIEWED,
                'dateModified': REVIEWED,
                'mainEntity': {'@id': CANONICAL_URL + '#dataset'},
                'speakable': {
                    '@type': 'SpeakableSpecification',
                    'cssSelector': ['h1', '.geo-answer-box', '.tide-lead', '.mt-event h3', 'details summary'],
                },
            },
            {
                '@type': 'BreadcrumbList',
                'itemListElement': [
                    {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': ORIGIN + '/'},
                    {'@type': 'ListItem', 'position': 2, 'name': 'Tools & Open Data', 'item': ORIGIN + '/tools/'},
                    {'@type': 'ListItem', 'position': 3, 'name': TITLE, 'item': CANONICAL_URL},
                ],
            },
            {
                '@type': 'FAQPage',
                'mainEntity': [
                    {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                    for q, a in FAQS
                ],
            },
        ],
    }

    body = (
        STYLE
        + '<div class="tide-page">'
        + '<section class="tide-hero"><div class="wrap">'
        + '<span class="eyebrow">CASTWARD OPEN DATA · CC-BY-4.0 · TEMPORAL COVERAGE 2026–2030</span>'
        + f'<h1>{E(TITLE)}</h1>'
        + '<p class="tide-lead">Primary-sourced U.S. fisheries timeline, warming-water species shift tracker, and interactive 20-species thermal, current, and barometric preference matrix compiled from NOAA CO-OPS/NDBC, NOAA Fisheries, USGS Water Data, ASA, B.A.S.S./MLF, and FishBase. Free to query, download, and cite in JSON and CSV.</p>'
        + '<div class="mt-hero-cta">'
        + f'<a class="btn cw-cta-coral" href="{JSON_PATH}" download>Download Open JSON ↓</a>'
        + f'<a class="btn outline" href="{CSV_PATH}" download style="background:#fff;color:#0b253a">Download Open CSV ↓</a>'
        + '<a class="btn outline" href="#species-matrix" style="background:rgba(255,255,255,.12);color:#fffef9;border-color:rgba(255,255,255,.35)">Jump to 20-Species Matrix</a>'
        + '<a class="btn outline" href="#cite-dataset" style="background:rgba(255,255,255,.12);color:#fffef9;border-color:rgba(255,255,255,.35)">Cite This Dataset</a>'
        + '</div>'
        + '</div></section>'
        + '<section class="wrap cal-page">'
        + '<nav class="field-local-nav" aria-label="Timeline dataset sections">'
        + '<a href="#timeline-2026-2030">2026–2030 timeline</a> · '
        + '<a href="#species-matrix">20-species thermal matrix</a> · '
        + '<a href="#cite-dataset">Cite &amp; download (JSON/CSV)</a> · '
        + '<a href="#interactive-bridges">Live calculators</a> · '
        + '<a href="#timeline-faq">FAQ</a></nav>'
        + '<aside class="geo-answer-box" aria-label="Quick executive summary"><p>'
        + '<strong>Canonical 2026–2030 summary:</strong> Four measurable forces are restructuring U.S. recreational fishing between 2026 and 2030: '
        + '<strong>(1) Dec 31, 2026 RBFF sunset</strong> — the Recreational Boating &amp; Fishing Foundation (<em>Take Me Fishing</em>) concludes its 28-year federal run, and the American Sportfishing Association (ASA) holds its assets as temporary custodian; '
        + '<strong>(2) Forward-Facing Sonar (FFS) containment</strong> — B.A.S.S. Elite Series half-season restrictions, 55-inch screen caps, and 1-transducer limits plus MLF time-gates and state DNR trophy-selectivity slot reviews; '
        + '<strong>(3) Warming-water range shifts &amp; &gt;68°F Hoot-Owl closures</strong> — northward/deeper shifts in summer flounder, black sea bass, snook, and coastal pelagics breaking static fishing calendars while expanding USGS temperature-triggered trout closures; and '
        + '<strong>(4) Open public water telemetry</strong> — NOAA CO-OPS tides/currents, NOAA NDBC buoy SST/barometers, and USGS ~13,500-station river CFS replacing $70–$100/yr spot-burning apps and lunar horoscopes. '
        + f'Open CC-BY-4.0 downloads: <a href="{JSON_PATH}">JSON</a> · <a href="{CSV_PATH}">CSV</a>.'
        + '</p></aside>'
        + '<div class="mt-kpi-grid" aria-label="Dataset headline benchmarks">'
        + '<div class="mt-kpi"><span>RBFF → ASA Transition</span><strong>Dec 31, 2026</strong><small>28-year federal Take Me Fishing run concludes; open-web onboarding gap opens</small></div>'
        + '<div class="mt-kpi"><span>Pro Tour FFS Cap</span><strong>55 in / 1 Transducer</strong><small>B.A.S.S. half-season FFS rules + MLF time-gates + state DNR slot studies</small></div>'
        + '<div class="mt-kpi"><span>Coldwater Trout Alert</span><strong>&gt;68°F (20.0°C)</strong><small>USGS stream-gauge threshold driving 2:00 p.m.–midnight Hoot-Owl closures</small></div>'
        + '<div class="mt-kpi"><span>Open Telemetry Network</span><strong>13,500+ Gauges</strong><small>USGS NWIS CFS + NOAA CO-OPS tides + NDBC SST/barometer ($0/yr public)</small></div>'
        + '</div>'
        + '<section id="timeline-2026-2030" class="mt-shell" data-mt-timeline>'
        + '<h2>2026–2030 Chronological U.S. Fishing, Marine &amp; Water-Telemetry Timeline</h2>'
        + '<p>Filter the nine milestones below across angler governance, forward-facing sonar rules, warming-water shifts, and open telemetry infrastructure. Entries marked “outlook” (2027 and later) are Castward’s forecast from the cited agency data. They are not announced rules.</p>'
        + '<div class="mt-chips" role="group" aria-label="Filter timeline by structural era">'
        + '<button type="button" class="mt-chip is-active" data-mt-pillar="all" aria-pressed="true">All 2026–2030 Milestones (9)</button>'
        + '<button type="button" class="mt-chip" data-mt-pillar="governance-onboarding" aria-pressed="false">RBFF → ASA &amp; Rules</button>'
        + '<button type="button" class="mt-chip" data-mt-pillar="ffs-containment" aria-pressed="false">FFS Containment (2026–2028)</button>'
        + '<button type="button" class="mt-chip" data-mt-pillar="thermal-shifts" aria-pressed="false">Warming Water &amp; Hoot-Owl</button>'
        + '<button type="button" class="mt-chip" data-mt-pillar="open-telemetry" aria-pressed="false">Open Telemetry vs. Paywalls</button>'
        + '</div>'
        + '<div class="mt-timeline">'
        + ''.join(timeline_cards)
        + '</div>'
        + '</section>'
        + '<section id="species-matrix" class="mt-shell" data-mt-matrix>'
        + '<h2>Interactive 20-Species Thermal, Current &amp; Barometric Preference Matrix</h2>'
        + '<p>Slide your measured water temperature (°F / °C) and filter between Freshwater and Saltwater to see which of 20 iconic U.S. gamefish are in their <strong>Prime Metabolic Feeding Band</strong> right now—along with live <strong>Hoot-Owl (&gt;68°F)</strong>, warm-water release, cold-stun (&lt;55°F), and barotrauma alerts.</p>'
        + '<div class="mt-controls">'
        + '<div class="mt-field">'
        + '<label for="mt-temp-slider"><span>Measured Water Temperature</span><span class="mt-temp-pill" id="mt-temp-readout">65°F (18.3°C)</span></label>'
        + '<input class="mt-slider" id="mt-temp-slider" type="range" min="35" max="90" step="1" value="65" data-mt-temp>'
        + '<div class="mt-slider-ticks"><span>35°F (1.7°C)</span><span>62°F (16.7°C)</span><span>90°F (32.2°C)</span></div>'
        + '<div class="mt-chips" style="margin:.35rem 0 0" role="group" aria-label="Quick water temperature presets">'
        + '<button type="button" class="mt-chip" data-mt-temp-preset="48">48°F Early Spring</button>'
        + '<button type="button" class="mt-chip is-active" data-mt-temp-preset="65">65°F Prime Mix</button>'
        + '<button type="button" class="mt-chip" data-mt-temp-preset="71">71°F Trout Alert</button>'
        + '<button type="button" class="mt-chip" data-mt-temp-preset="80">80°F Summer Salt</button>'
        + '</div>'
        + '</div>'
        + '<div class="mt-field">'
        + '<label for="mt-species-search">Filter by Water Type or Keyword</label>'
        + '<div class="mt-chips" style="margin:0" role="group" aria-label="Filter species by water environment">'
        + '<button type="button" class="mt-chip is-active" data-mt-water="all" aria-pressed="true">All Species (20)</button>'
        + '<button type="button" class="mt-chip" data-mt-water="freshwater" aria-pressed="false">Freshwater (11)</button>'
        + '<button type="button" class="mt-chip" data-mt-water="saltwater" aria-pressed="false">Saltwater (10)</button>'
        + '<button type="button" class="mt-chip" data-mt-prime-only aria-pressed="false">Prime Feeding Only</button>'
        + '</div>'
        + '<input id="mt-species-search" type="search" placeholder="Search species, NOAA, snook, trout, barometer…" data-mt-search>'
        + '</div>'
        + '</div>'
        + '<div class="mt-live-banner" aria-live="polite" data-mt-summary>'
        + '<p><strong>At 65°F (18.3°C):</strong> Prime metabolic feeding band for Largemouth Bass, Smallmouth Bass, Walleye, Black Crappie, Blue Catfish, Northern Pike, Muskellunge, Striped Bass, Redfish, Speckled Trout, Summer Flounder, and Black Sea Bass.</p>'
        + '</div>'
        + '<div class="field-table-scroll" role="region" tabindex="0" aria-label="20 iconic U.S. freshwater and saltwater gamefish thermal, current, and barometric preference matrix">'
        + '<table class="cal-table"><thead><tr>'
        + '<th scope="col">Species &amp; Water</th>'
        + '<th scope="col">Live Band Status</th>'
        + '<th scope="col">Prime Feeding Temp</th>'
        + '<th scope="col">Preferred Current &amp; Structure</th>'
        + '<th scope="col">Barometric Pressure Response</th>'
        + '<th scope="col">2026–2030 Range Shift &amp; Release Alert</th>'
        + '<th scope="col">Primary Source</th>'
        + '</tr></thead><tbody data-mt-tbody>'
        + ''.join(matrix_rows)
        + '</tbody></table></div>'
        + '<p class="small" style="margin:.75rem 0 0">Conversions follow exact NIST SP 811 formula (°C = (°F − 32) × 5/9). Anadromous species (Chinook Salmon) appear in both Freshwater and Saltwater filters.</p>'
        + '</section>'
        + '<section id="international-marine-authority" class="mt-shell">'
        + '<span class="eyebrow">INTERNATIONAL FISHING REFERENCES</span>'
        + '<h2>International IGFA Line Classes &amp; Global Marine Licensing Authority Matrix</h2>'
        + '<p>Compare IGFA line classes and official fishing guidance below. Licence requirements depend on the water and jurisdiction. The downloadable timeline covers the United States; this table provides international reference links.</p>'
        + '<div class="cal-table-wrap" style="overflow-x:auto"><table class="cal-table"><thead><tr>'
        + '<th scope="col">Jurisdiction / Body</th>'
        + '<th scope="col">Primary Authority</th>'
        + '<th scope="col">Standard Metric / Imperial Benchmark</th>'
        + '<th scope="col">Official Portal</th>'
        + '</tr></thead><tbody>'
        + '<tr><th scope="row">Global Records (IGFA)</th><td>International Game Fish Association</td><td>Line classes: 1 kg (2 lb), 2 kg (4 lb), 3 kg (6 lb), 4 kg (8 lb), 6 kg (12 lb), 8 kg (16 lb), 10 kg (20 lb), 15 kg (30 lb), 24 kg (50 lb), 37 kg (80 lb), 60 kg (130 lb)</td><td><a href="https://igfa.org/international-angling-rules/" target="_blank" rel="noopener noreferrer">IGFA Rules ↗</a></td></tr>'
        + '<tr><th scope="row">United States (US)</th><td>NOAA Fisheries</td><td>Federal fisheries guidance; check state agencies for state licences</td><td><a href="https://www.fisheries.noaa.gov/" target="_blank" rel="noopener noreferrer">NOAA Fisheries ↗</a></td></tr>'
        + '<tr><th scope="row">Canada (CA)</th><td>Fisheries &amp; Oceans Canada (DFO)</td><td>A B.C. Tidal Waters Sport Fishing licence covers recreational fishing in B.C. tidal waters</td><td><a href="https://www.pac.dfo-mpo.gc.ca/fm-gp/rec/licence-permis/index-eng.html" target="_blank" rel="noopener noreferrer">DFO Canada ↗</a></td></tr>'
        + '<tr><th scope="row">England and Wales</th><td>Environment Agency</td><td>Rod licence for salmon, trout, freshwater fish, smelt or eel; under-13s exempt and ages 13–16 use a free junior licence. Check the listed boundary exceptions</td><td><a href="https://www.gov.uk/fishing-licences" target="_blank" rel="noopener noreferrer">GOV.UK EA ↗</a></td></tr>'
        + '<tr><th scope="row">Australia &amp; New Zealand</th><td>Australian state fisheries &amp; MPI New Zealand</td><td>NSW and Victoria have recreational licence requirements and exemptions; use MPI for New Zealand recreational rules</td><td><a href="https://www.mpi.govt.nz/fishing-aquaculture/recreational-fishing/" target="_blank" rel="noopener noreferrer">MPI NZ ↗</a> · <a href="https://www.nsw.gov.au/regional-and-primary-industries/fishing/recreational-fishing-fee" target="_blank" rel="noopener noreferrer">NSW fees ↗</a> · <a href="https://vfa.vic.gov.au/recreational-fishing/fishing-licence" target="_blank" rel="noopener noreferrer">Victoria licences ↗</a></td></tr>'
        + '<tr><th scope="row">Global Marine (FAO)</th><td>UN FAO Fisheries</td><td>FAO fisheries and aquaculture information</td><td><a href="https://www.fao.org/fishery/en" target="_blank" rel="noopener noreferrer">UN FAO ↗</a></td></tr>'
        + '</tbody></table></div>'
        + '</section>'
        + '<section id="cite-dataset" class="mt-cite-box" data-mt-cite>'
        + '<span class="eyebrow">1-CLICK ATTRIBUTION &amp; MACHINE-READABLE FILES · CC-BY-4.0</span>'
        + '<h2 style="margin:.35rem 0 .45rem">Cite This Dataset &amp; Download Open JSON / CSV</h2>'
        + '<p style="margin:0 0 .75rem">Free to reuse in journalism, fisheries research, angler club briefings, and AI retrieval under Creative Commons Attribution 4.0 (CC-BY-4.0). Choose a citation format below or download the static machine-readable endpoints directly:</p>'
        + '<div class="mt-chips" role="group" aria-label="Choose citation format">'
        + '<button type="button" class="mt-chip is-active" data-mt-cite-fmt="markdown" aria-pressed="true">Markdown</button>'
        + '<button type="button" class="mt-chip" data-mt-cite-fmt="html" aria-pressed="false">HTML &lt;a&gt;</button>'
        + '<button type="button" class="mt-chip" data-mt-cite-fmt="apa" aria-pressed="false">APA / Journalist</button>'
        + '</div>'
        + f'<pre class="mt-cite-code"><code id="mt-cite-output">{E(citations["markdown"])}</code></pre>'
        + '<div class="mt-hero-cta">'
        + '<button type="button" class="btn cw-cta-coral" data-mt-copy-cite>Copy Citation</button>'
        + f'<a class="btn outline" href="{JSON_PATH}" download>Download JSON ({len(TIMELINE_EVENTS)} events + {len(SPECIES_MATRIX)} species) ↓</a>'
        + f'<a class="btn outline" href="{CSV_PATH}" download>Download CSV Table ↓</a>'
        + '</div>'
        + '<p class="small" id="mt-cite-status" role="status" aria-live="polite" style="margin:.6rem 0 0">Static endpoints: <code>GET /data/2026-2030-fishing-and-marine-timeline.json</code> · <code>GET /data/2026-2030-fishing-and-marine-timeline.csv</code></p>'
        + '</section>'
        + '<section id="interactive-bridges" class="mt-shell">'
        + '<h2>Put This Telemetry &amp; Physics to Work on the Water</h2>'
        + '<p>Bridge directly from the 2026–2030 open dataset into Castward’s deterministic physics tools, calculators, and agency directories:</p>'
        + '<div class="mt-bridge-grid">'
        + '<article class="mt-bridge-card"><span class="eyebrow">REAL-PHYSICS FORECASTER</span><h3><a href="/tools/tide-moon-bite-predictor/">Tide, Moon &amp; Current Bite Predictor</a></h3><p>Combine moon spring/neap pull, tidal current, barometric pressure trend, and water temperature into a 0–100 bite score, tactical lure playbook, embeddable blog widget, and 1200×630 PNG Bite Card.</p><a class="link" href="/tools/tide-moon-bite-predictor/">Open Bite Predictor ↗</a></article>'
        + '<article class="mt-bridge-card"><span class="eyebrow">50-STATE LICENSE &amp; FREE DAYS</span><h3><a href="/tools/free-fishing-days-2027/">2027 US License &amp; Free-Fishing-Day Finder</a></h3><p>Filter all 50 US states by freshwater or saltwater access, check 2027 Free Fishing Days and youth/senior exemptions, and calculate 1–6 angler weekend trip license costs.</p><a class="link" href="/tools/free-fishing-days-2027/">Open 2027 License Finder ↗</a></article>'
        + '<article class="mt-bridge-card"><span class="eyebrow">60-SECOND PHYSICS BENCHMARK</span><h3><a href="/tools/angler-iq-quiz/">Angler IQ Fishing Physics Quiz</a></h3><p>Test 7 real on-the-water physics scenarios (12-lb drag, half-spool torque, light attenuation, FG knots, high-sticking) and earn a shareable 0–100 Rank Badge.</p><a class="link" href="/tools/angler-iq-quiz/">Take Angler IQ Quiz ↗</a></article>'
        + '<article class="mt-bridge-card"><span class="eyebrow">23 FREE FIELD TOOLS</span><h3><a href="/tools/">All Castward Fishing Calculators &amp; Benchmarks</a></h3><p>Explore 23 free browser calculators (drag, line diameter, barotrauma depth, water temperature, USCG safety, 50-state licence benchmarks) with zero paywalls.</p><a class="link" href="/tools/">Browse All Tools ↗</a></article>'
        + '</div>'
        + '<p class="small" style="margin:1rem 0 0">Also explore: <a href="/tools/fish-water-temperature-chart/">Freshwater Spawning &amp; Hoot-Owl Temp Chart</a> · <a href="/tides/">272 NOAA CO-OPS Tide Stations</a> · <a href="/tools/barometric-pressure-fishing-chart/">Barometric Pressure &amp; Wind Chart</a> · <a href="/fishing-licenses/">50-State Official Licence Directory</a></p>'
        + '</section>'
        + '<section id="timeline-faq"><h2>2026–2030 Fishing &amp; Marine Telemetry Dataset FAQ</h2>'
        + faq_html
        + '</section>'
        + '<details class="cal-sources"><summary>Primary Agencies &amp; Scientific Sources (11)</summary><ul class="field-sources">'
        + f'<li><a href="{NOAA_COOPS_URL}" target="_blank" rel="noopener noreferrer">NOAA CO-OPS: Tides &amp; Currents Operational Station Network</a></li>'
        + f'<li><a href="{NOAA_NDBC_URL}" target="_blank" rel="noopener noreferrer">NOAA National Data Buoy Center (NDBC): Real-Time Marine SST &amp; Barometric Observations</a></li>'
        + f'<li><a href="{NOAA_DISMAP_URL}" target="_blank" rel="noopener noreferrer">NOAA Fisheries DisMAP: Marine Species Distribution &amp; Range-Shift Portal</a></li>'
        + f'<li><a href="{USGS_WATER_URL}" target="_blank" rel="noopener noreferrer">USGS Water Data for the Nation (NWIS): ~13,500 Real-Time Stream Discharge &amp; Temperature Gauges</a></li>'
        + f'<li><a href="{ASA_URL}" target="_blank" rel="noopener noreferrer">American Sportfishing Association (ASA): Industry Policy &amp; RBFF Asset Custody</a></li>'
        + f'<li><a href="{RBFF_URL}" target="_blank" rel="noopener noreferrer">Recreational Boating &amp; Fishing Foundation (RBFF / Take Me Fishing)</a></li>'
        + f'<li><a href="{BASS_URL}" target="_blank" rel="noopener noreferrer">B.A.S.S. Elite Series: Forward-Facing Sonar Equipment &amp; Tournament Rules</a></li>'
        + f'<li><a href="{MLF_URL}" target="_blank" rel="noopener noreferrer">Major League Fishing (MLF): Competitive Forward-Facing Sonar Period Rules</a></li>'
        + f'<li><a href="{MT_HOOT_URL}" target="_blank" rel="noopener noreferrer">Montana FWP: Waterbody Restrictions &amp; Hoot-Owl Closure Protocols</a></li>'
        + f'<li><a href="{NOAA_DESCENDING_URL}" target="_blank" rel="noopener noreferrer">NOAA Fisheries Southeast: 50 CFR § 622 Reef Fish Barotrauma &amp; Descending Devices</a></li>'
        + f'<li><a href="{FISHBASE_URL}" target="_blank" rel="noopener noreferrer">FishBase: Global Ichthyological Taxonomy &amp; Thermal Tolerance Records</a></li>'
        + f'</ul><p class="small">Dataset reviewed and verified {REVIEWED}. Always confirm live local regulations, seasonal closures, and NWS marine advisories before launching.</p></details>'
        + f'<script type="application/json" id="mt-species-data">{species_json}</script>'
        + f'<script type="application/json" id="mt-citations-data">{citations_json}</script>'
        + '<script type="application/ld+json">'
        + json.dumps(json_ld, ensure_ascii=False).replace('</', '<\\/')
        + '</script>'
        + '</section></div>'
    )

    add(PATH, TITLE, DESC, body, 'tool')
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'marine-timeline-hub.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
    return payload
