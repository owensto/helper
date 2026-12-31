"""Interactive Tide, Moon & Current Bite Predictor with 0-100 physics score, tactical playbook, and 1200x630 PNG Bite Card."""
import hashlib
import json
from html import escape as E

from affiliate_expansion import render_share_bar

PATH = '/tools/tide-moon-bite-predictor/'
EMBED_PATH = '/tools/tide-moon-bite-predictor/embed/'
REVIEWED = '2026-12-29'
SHARE_URL = 'https://castward.app' + PATH
EMBED_URL = 'https://castward.app' + EMBED_PATH

NOAA_SPRING_TIDE_URL = 'https://oceanservice.noaa.gov/facts/springtide.html'
NOAA_CURRENTS_URL = 'https://oceanservice.noaa.gov/education/tutorial_currents/02tidal1.html'
NOAA_GREAT_LAKES_TIDE_URL = 'https://oceanservice.noaa.gov/facts/gltides.html'
NOAA_PRESSURE_URL = 'https://www.noaa.gov/jetstream/atmosphere/air-pressure'
NASA_MOON_URL = 'https://science.nasa.gov/moon/moon-phases/'
FWC_TEMP_URL = 'https://myfwc.com/fishing/freshwater/fishing-tips/'
NIST_URL = 'https://www.nist.gov/pml/owm/metric-si/unit-conversion'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.tmbp-shell{background:var(--surface,#fff);border:1px solid var(--hairline,#ddd8ca);border-radius:18px;padding:1.35rem;margin:1.25rem 0;box-shadow:0 6px 24px rgba(11,37,58,.07)}
.tmbp-presets{display:flex;flex-wrap:wrap;gap:.55rem;align-items:center;margin-bottom:1.15rem;padding-bottom:1rem;border-bottom:1px solid var(--hairline,#ddd8ca)}
.tmbp-preset-label{font-family:var(--font-mono,ui-monospace,monospace);font-size:.78rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:var(--slate,#475569);margin-right:.25rem}
.tmbp-preset{min-height:40px;padding:.45rem .85rem;border-radius:999px;border:1.5px solid var(--hairline,#ddd8ca);background:var(--parchment,#f7f5ef);color:var(--navy,#0b253a);font-size:.88rem;font-weight:600;cursor:pointer;transition:border-color .15s ease,background-color .15s ease,color .15s ease}
.tmbp-preset:hover{border-color:#0f766e;background:#eef6f4}
.tmbp-preset.is-active{border-color:#0b253a;background:#0b253a;color:#fffef9}
.tmbp-preset:focus-visible{outline:3px solid #0f766e;outline-offset:2px}
.tmbp-layout{display:grid;grid-template-columns:minmax(280px,1.05fr) minmax(300px,1.15fr);gap:1.35rem;align-items:start}
@media (max-width:860px){.tmbp-layout{grid-template-columns:1fr}}
.tmbp-inputs{display:grid;gap:.95rem;background:var(--parchment,#f7f5ef);border:1px solid var(--hairline,#ddd8ca);border-radius:14px;padding:1.1rem}
.tmbp-field{display:grid;gap:.35rem}
.tmbp-field label{font-size:.88rem;font-weight:700;color:var(--navy,#0b253a);display:flex;justify-content:space-between;align-items:baseline;gap:.5rem}
.tmbp-field select{width:100%;min-height:46px;padding:.6rem .8rem;border:1.5px solid var(--hairline,#ddd8ca);border-radius:10px;background:#fff;color:var(--navy,#0b253a);font-size:.95rem;font-weight:600}
.tmbp-field select:focus-visible,.tmbp-field input[type="range"]:focus-visible{outline:3px solid #0f766e;outline-offset:2px}
.tmbp-temp-val{font-family:var(--font-mono,ui-monospace,monospace);font-size:.95rem;font-weight:800;color:#0f766e;background:#e6f4f1;padding:.15rem .55rem;border-radius:999px}
.tmbp-slider{width:100%;accent-color:#0f766e;cursor:pointer;min-height:32px}
.tmbp-slider-ticks{display:flex;justify-content:space-between;font-family:var(--font-mono,ui-monospace,monospace);font-size:.75rem;color:var(--slate,#475569)}
.tmbp-score-card{background:linear-gradient(135deg,#071b2b 0%,#0b253a 58%,#103744 100%);color:#f7f5ef;border-radius:16px;padding:1.25rem;border:1px solid rgba(255,255,255,.12)}
.tmbp-score-top{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.85rem;margin-bottom:.85rem}
.tmbp-score-num-wrap{display:flex;align-items:baseline;gap:.35rem}
.tmbp-score-num{font-family:var(--font-mono,ui-monospace,monospace);font-size:clamp(3.1rem,6vw,4.3rem);font-weight:800;line-height:1;color:#fffef9;font-variant-numeric:tabular-nums}
.tmbp-score-denom{font-family:var(--font-mono,ui-monospace,monospace);font-size:1.25rem;color:#94a3b8;font-weight:700}
.tmbp-grade-pill{display:inline-flex;align-items:center;justify-content:center;min-width:68px;min-height:54px;padding:.35rem .95rem;border-radius:14px;font-family:var(--font-mono,ui-monospace,monospace);font-size:1.7rem;font-weight:800;color:#071b2b;background:#34d399;letter-spacing:.02em}
.tmbp-verdict-badge{display:inline-block;font-family:var(--font-mono,ui-monospace,monospace);font-size:.75rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#fbbf24;margin-bottom:.25rem}
.tmbp-verdict-title{font-family:var(--display,Georgia,serif);font-size:clamp(1.25rem,2.4vw,1.65rem);line-height:1.22;color:#fffef9;margin:0 0 .5rem}
.tmbp-verdict-quip{margin:0;color:#cbd5e1;font-size:.94rem;line-height:1.5}
.tmbp-meter-track{width:100%;height:10px;background:rgba(255,255,255,.14);border-radius:999px;overflow:hidden;margin:.95rem 0 .35rem}
.tmbp-meter-fill{height:100%;border-radius:999px;background:linear-gradient(90deg,#f59e0b 0%,#10b981 100%);transition:width .25s ease}
.tmbp-meter-legend{display:flex;justify-content:space-between;font-family:var(--font-mono,ui-monospace,monospace);font-size:.72rem;color:#94a3b8}
.tmbp-actions{display:flex;flex-wrap:wrap;gap:.65rem;margin-top:1rem}
.tmbp-actions .btn{min-height:46px}
.tmbp-status{margin:.65rem 0 0;padding:.65rem .9rem;border-radius:10px;background:var(--fog,#ece9e0);color:var(--navy,#0b253a);font-size:.88rem;line-height:1.45}
.tmbp-panels{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:1.15rem;margin-top:1.25rem}
.tmbp-subpanel{background:var(--parchment,#f7f5ef);border:1px solid var(--hairline,#ddd8ca);border-radius:14px;padding:1.05rem}
.tmbp-subpanel h3{margin:0 0 .75rem;font-size:1.08rem;color:var(--navy,#0b253a)}
.tmbp-phys-list{display:grid;gap:.7rem}
.tmbp-phys-item{background:#fff;border:1px solid var(--hairline,#ddd8ca);border-radius:10px;padding:.75rem .85rem}
.tmbp-phys-head{display:flex;justify-content:space-between;align-items:baseline;gap:.5rem;margin-bottom:.3rem}
.tmbp-phys-name{font-weight:700;font-size:.92rem;color:var(--navy,#0b253a)}
.tmbp-phys-pts{font-family:var(--font-mono,ui-monospace,monospace);font-size:.82rem;font-weight:700;color:#0f766e}
.tmbp-phys-bar{height:6px;background:var(--fog,#ece9e0);border-radius:999px;overflow:hidden;margin-bottom:.4rem}
.tmbp-phys-bar-fill{height:100%;background:#0f766e;border-radius:999px;transition:width .22s ease}
.tmbp-phys-why{margin:0;font-size:.86rem;line-height:1.48;color:var(--slate,#475569)}
.tmbp-playbook-grid{display:grid;gap:.65rem}
.tmbp-play-row{background:#fff;border:1px solid var(--hairline,#ddd8ca);border-left:4px solid #0f766e;border-radius:10px;padding:.7rem .85rem}
.tmbp-play-row span{display:block;font-family:var(--font-mono,ui-monospace,monospace);font-size:.74rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:var(--slate,#475569);margin-bottom:.2rem}
.tmbp-play-row strong{display:block;font-size:.96rem;color:var(--navy,#0b253a);margin-bottom:.15rem}
.tmbp-play-row p{margin:0;font-size:.86rem;color:var(--slate,#475569);line-height:1.45}
.tmbp-canvas-box{margin-top:1.25rem;background:#071b2b;border-radius:16px;padding:1rem;border:1px solid var(--hairline,#ddd8ca)}
.tmbp-canvas-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.65rem;margin-bottom:.75rem;color:#e2e8f0}
.tmbp-canvas-head span{font-family:var(--font-mono,ui-monospace,monospace);font-size:.8rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:#fbbf24}
.tmbp-canvas-box canvas{display:block;width:100%;height:auto;border-radius:10px;border:1px solid rgba(255,255,255,.14)}
.geo-answer-box{background:#eef3e7;border-left:4px solid #0f766e;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#0b253a;line-height:1.55}
.tmbp-embed-section{background:var(--parchment,#f7f5ef);border:1.5px solid var(--hairline,#ddd8ca);border-radius:18px;padding:1.35rem;margin:1.5rem 0}
.tmbp-embed-modes{display:flex;flex-wrap:wrap;gap:.55rem;margin:.75rem 0}
.tmbp-embed-mode{min-height:40px;padding:.42rem .85rem;border-radius:999px;border:1.5px solid var(--hairline,#ddd8ca);background:#fff;color:var(--navy,#0b253a);font-size:.86rem;font-weight:700;cursor:pointer}
.tmbp-embed-mode.is-active{background:#0b253a;border-color:#0b253a;color:#fffef9}
.tmbp-embed-code{overflow-x:auto;background:#fff;border:1px solid var(--hairline,#ddd8ca);border-radius:10px;padding:.85rem;font-size:.82rem;line-height:1.48;margin:.65rem 0}
.tmbp-embed-actions{display:flex;flex-wrap:wrap;align-items:center;gap:.65rem;margin:.75rem 0 .25rem}
@media print{.site-header,.site-footer,.field-local-nav,.tmbp-actions,.tmbp-presets,.tmbp-embed-section{display:none!important}}
</style>'''

EMBED_STYLE = '''<style>
.site-header,.site-footer,.skip,#search-dialog,.chat-launch,.cw-context-tools,#toast{display:none!important}
html,body{background:#071b2b!important;margin:0;padding:0}
main#main{padding:0!important;margin:0!important}
.tmbp-ew-wrap{max-width:760px;margin:0 auto;padding:14px;background:linear-gradient(135deg,#071b2b 0%,#0b253a 58%,#103744 100%);color:#f7f5ef;font-family:var(--font,"Plus Jakarta Sans",system-ui,sans-serif)}
.tmbp-ew-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;padding-bottom:8px;border-bottom:1px solid rgba(255,255,255,.14)}
.tmbp-ew-h1{margin:0;font-family:var(--display,Georgia,serif);font-size:1.12rem;line-height:1.2;color:#fffef9}
.tmbp-ew-badge{font-family:var(--font-mono,ui-monospace,monospace);font-size:.7rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#5eead4}
.tmbp-ew-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:10px;align-items:start}
.tmbp-ew-inputs{display:grid;gap:7px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:10px}
.tmbp-ew-field{display:grid;gap:3px}
.tmbp-ew-field label{font-size:.76rem;font-weight:700;color:#cbd5e1;display:flex;justify-content:space-between;gap:6px}
.tmbp-ew-field select{width:100%;min-height:36px;padding:4px 8px;border-radius:8px;border:1px solid rgba(255,255,255,.22);background:#0b253a;color:#fffef9;font-size:.82rem;font-weight:600}
.tmbp-ew-slider{width:100%;accent-color:#10b981;cursor:pointer}
.tmbp-ew-score{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.16);border-radius:12px;padding:12px}
.tmbp-ew-top{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px}
.tmbp-ew-num{font-family:var(--font-mono,ui-monospace,monospace);font-size:2.6rem;font-weight:800;line-height:1;color:#fffef9}
.tmbp-ew-denom{font-family:var(--font-mono,ui-monospace,monospace);font-size:1rem;color:#94a3b8;font-weight:700}
.tmbp-ew-grade{display:inline-flex;align-items:center;justify-content:center;min-width:54px;min-height:42px;padding:4px 10px;border-radius:10px;font-family:var(--font-mono,ui-monospace,monospace);font-size:1.35rem;font-weight:800;background:#34d399;color:#062019}
.tmbp-ew-verdict{margin:0 0 4px;font-family:var(--display,Georgia,serif);font-size:1.05rem;line-height:1.25;color:#fffef9}
.tmbp-ew-quip{margin:0 0 8px;font-size:.8rem;line-height:1.42;color:#cbd5e1}
.tmbp-ew-bar{height:8px;background:rgba(255,255,255,.14);border-radius:999px;overflow:hidden;margin-bottom:8px}
.tmbp-ew-fill{height:100%;background:linear-gradient(90deg,#f59e0b 0%,#10b981 100%);border-radius:999px;transition:width .2s ease}
.tmbp-ew-tip{font-size:.79rem;line-height:1.42;color:#e2e8f0;background:rgba(16,185,129,.15);border:1px solid rgba(16,185,129,.35);border-radius:8px;padding:7px 9px}
.tmbp-ew-foot{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:6px;margin-top:10px;padding-top:8px;border-top:1px solid rgba(255,255,255,.14);font-size:.76rem;color:#94a3b8}
.tmbp-ew-foot a{color:#5eead4;font-weight:700;text-decoration:underline}
</style>'''


CONFIG = {
    'shareUrl': SHARE_URL,
    'defaults': {
        'moon': 'transition',
        'tide': 'outgoing_prime',
        'pressure': 'steady',
        'tempF': 68,
        'water': 'inshore_dock',
    },
    'presets': [
        {
            'id': 'full-moon-blitz',
            'label': 'Full Moon Outgoing Blitz',
            'moon': 'full_moon',
            'tide': 'outgoing_prime',
            'pressure': 'falling_fast',
            'tempF': 70,
            'water': 'jetty_inlet',
        },
        {
            'id': 'dead-slack-grind',
            'label': 'Dead Slack Noon Grind',
            'moon': 'quarter_neap',
            'tide': 'dead_slack',
            'pressure': 'steady',
            'tempF': 79,
            'water': 'inshore_dock',
        },
        {
            'id': 'pre-storm-drop',
            'label': 'Pre-Storm Barometer Drop',
            'moon': 'transition',
            'tide': 'mid_peak',
            'pressure': 'falling_fast',
            'tempF': 59,
            'water': 'freshwater_bass',
        },
        {
            'id': 'cold-front-lockjaw',
            'label': 'Cold-Front Bluebird Lockjaw',
            'moon': 'quarter_neap',
            'tide': 'dead_slack',
            'pressure': 'rising_rapid',
            'tempF': 48,
            'water': 'surf_beach',
        },
    ],
    'moons': {
        'new_moon': {
            'label': 'New Moon (Spring Tide)',
            'short': 'New Moon · Spring',
            'saltPts': 22,
            'freshPts': 18,
            'saltWhy': 'Sun and Moon pull along the same axis (syzygy), driving spring tides with maximum vertical range and stronger current velocity. Dark moonless nights also force visual predators to feed harder during daylight.',
            'freshWhy': 'Inland lakes have negligible tidal rise (<5 cm per NOAA), so the New Moon payoff is darker overnight water that shifts primary feeding into daylight hours plus strong overhead/underfoot lunar transit windows.',
        },
        'full_moon': {
            'label': 'Full Moon (Spring Tide)',
            'short': 'Full Moon · Spring',
            'saltPts': 21,
            'freshPts': 16,
            'saltWhy': 'Solar and lunar gravitational forces align for spring-tide range—higher highs flood back-bay flats and lower lows drain marsh creeks fast, supercharging current-funnel ambushes.',
            'freshWhy': 'Bright overnight moonlight lets bass and walleye forage after dark on open-water points; daytime fish often bite best during mid-day lunar transit or shaded structural edges.',
        },
        'quarter_neap': {
            'label': 'Waxing / Waning Quarter (Neap Tide)',
            'short': 'Quarter · Neap',
            'saltPts': 8,
            'freshPts': 9,
            'saltWhy': 'Sun and Moon pull at a 90° angle (quadrature), partially canceling tidal bulge. Neap tides produce the smallest height swings and weakest water exchange, narrowing ambush seams.',
            'freshWhy': 'Quarter-moon quadrature produces minimal gravitational pull and moderate night illumination—putting nearly all feeding control on local wind, pressure fronts, and water temperature.',
        },
        'transition': {
            'label': 'Crescent / Gibbous Transition',
            'short': 'Crescent / Gibbous',
            'saltPts': 15,
            'freshPts': 14,
            'saltWhy': 'Intermediate tidal range builds steady, fishable current without washing out shallow grass flats or making inlets unfishably dirty—often the easiest window to hold bottom with light jigs.',
            'freshWhy': 'Balanced moonlight and moderate solunar periods support reliable dawn/dusk feeding windows without triggering overnight-only feed patterns.',
        },
    },
    'tides': {
        'outgoing_prime': {
            'label': 'First 2 Hours Outgoing (Prime Funnel)',
            'short': '1st 2h Outgoing',
            'saltPts': 34,
            'freshPts': 26,
            'saltWhy': 'Falling water drains baitfish, shrimp, and crabs off shallow marshes, flats, and pilings into narrow cuts and points—creating a predictable one-way conveyor belt straight to waiting predators.',
            'freshWhy': 'On lakes and reservoirs, outgoing drawdown, spillway generation, or steady wind-driven funnel current pushes shad off shallow flats into point seams—the closest freshwater equivalent to a prime ebb.',
        },
        'incoming_flood': {
            'label': 'Last 2 Hours Incoming (Flooding Flats)',
            'short': 'Last 2h Incoming',
            'saltPts': 31,
            'freshPts': 25,
            'saltWhy': 'Clean, oxygenated ocean water pushes onto warming flats, oyster bars, and dock pilings, unlocking shallow forage zones that were too skinny to hunt at low water.',
            'freshWhy': 'Rising water or sustained onshore wind pushes warm surface water and plankton onto rocky points and flooded shoreline cover, pulling aggressive bass tight to the bank.',
        },
        'mid_peak': {
            'label': 'Mid-Tide Peak Flow',
            'short': 'Mid-Tide Peak',
            'saltPts': 27,
            'freshPts': 22,
            'saltWhy': 'Peak horizontal current velocity forces gamefish to tuck behind pilings, boulders, and sandbar drop-offs so they burn zero calories while ambushing swept baitfish.',
            'freshWhy': 'Strong mid-day wind-driven or tailwater current stacks bait on the down-current side of main-lake points and ledges; heavier weights or steeper angles keep lures in the strike zone.',
        },
        'dead_slack': {
            'label': 'Dead Slack Water (Zero Flow)',
            'short': 'Dead Slack',
            'saltPts': 4,
            'freshPts': 8,
            'saltWhy': 'At high or low tide turn, horizontal flow stalls to near zero. Without current orienting baitfish into ambush lanes, predators scatter, suspend, and ignore fast reaction lures.',
            'freshWhy': 'Glass-calm, zero-flow water removes bait direction and lets wary fish inspect lures closely—forcing subtle finesse presentations around shaded cover until flow or wind resumes.',
        },
    },
    'pressures': {
        'falling_fast': {
            'label': 'Falling Fast (<29.85 inHg — Pre-Front)',
            'short': 'Falling <29.85 inHg',
            'saltPts': 24,
            'freshPts': 28,
            'why': 'Approaching low pressure drops atmospheric weight below the 29.92 inHg (1013.25 hPa) NOAA standard. Expanding swim-bladder comfort, building cloud cover, and pre-front wind routinely trigger aggressive feeding sprees.',
        },
        'steady': {
            'label': 'Steady (29.90–30.15 inHg)',
            'short': 'Steady 29.9–30.15',
            'saltPts': 16,
            'freshPts': 18,
            'why': 'Stable atmospheric pressure near the 29.92 inHg sea-level norm lets fish stay on predictable seasonal depth patterns; current flow and water temperature decide how aggressively they chase.',
        },
        'rising_rapid': {
            'label': 'Rising Rapidly (>30.20 inHg — Post-Front)',
            'short': 'Rising >30.20 inHg',
            'saltPts': 4,
            'freshPts': 3,
            'why': 'Post-cold-front high pressure brings bright bluebird skies, high UV penetration, and compressed swim bladders—classic lockjaw conditions that pin fish tight to bottom cover and deep ledges.',
        },
    },
    'waters': {
        'inshore_dock': {
            'label': 'Inshore Saltwater / Dock Pilings',
            'short': 'Inshore / Docks',
            'isFresh': False,
            'structure': {
                'outgoing_prime': 'Down-current dock piling eddies, creek mouths & oyster-point drains',
                'incoming_flood': 'Shadowed dock fenders, flooded grass edges & seawall corners',
                'mid_peak': 'Protected back-eddies behind wide concrete pilings & bridge fenders',
                'dead_slack': 'Deepest shaded dock slips, boat-lift shadows & drop-off pockets',
            },
            'lures': {
                'hot': ['3.5" Paddle-Tail Swimbait (1/4 oz Jighead)', 'Walk-the-Dog Topwater Plug (Bone / Mullet)'],
                'mid': ['Suspending Twitchbait (3.5–4")', 'Soft-Plastic Shrimp on 1/8 oz Weighted Hook'],
                'cold': ['Slow-Fall Shrimp Imitation (1/16–1/8 oz Jighead)', 'Cut/Live Crab or Gulp! Peeler Tight to Piling'],
            },
        },
        'freshwater_bass': {
            'label': 'Freshwater Bass Lake / Points',
            'short': 'Freshwater Bass Lake',
            'isFresh': True,
            'structure': {
                'outgoing_prime': 'Secondary gravel points, cove-mouth funnels & channel swings',
                'incoming_flood': 'Windblown rocky points, flooded laydowns & shallow grass lines',
                'mid_peak': 'Down-current tips of main-lake points & submerged riprap ledges',
                'dead_slack': 'Shaded boat docks, brush piles & vertical main-channel drop-offs',
            },
            'lures': {
                'hot': ['3/8–1/2 oz Vibrating Jig (ChatterBait) or Squarebill Crankbait', 'Walking Topwater / Buzzbait across Point Tips'],
                'mid': ['Suspending Jerkbait (3–5 sec pauses)', '1/2 oz Football Jig or Texas-Rigged Craw'],
                'cold': ['1/8 oz Ned Rig / Finesse Drop-Shot Worm', 'Hair Jig or Blade Bait Slow-Hopped on Ledges'],
            },
        },
        'jetty_inlet': {
            'label': 'Jetty / Inlet Current Seam',
            'short': 'Jetty / Inlet Seam',
            'isFresh': False,
            'structure': {
                'outgoing_prime': 'Inlet rip line where clean green water meets outflowing bay plume',
                'incoming_flood': 'Inside jetty rock elbows & submerged channel drop-off shelves',
                'mid_peak': 'Slack back-eddy pockets tucked immediately behind protruding jetty boulders',
                'dead_slack': 'Deep rock crevices along the channel toe & bridge-piling bases',
            },
            'lures': {
                'hot': ['1–2 oz Bucktail Jig w/ Curly Tail Strip', 'Deep-Diving Lipped Plug / Heavy Topwater Pencil'],
                'mid': ['3/4–1 oz Paddle-Tail Jig Bounced Along Seam', 'Heavy Metal Jigging Spoon / Lipless Swimbait'],
                'cold': ['Lighter 3/8–1/2 oz Jighead Vertical-Drifted Near Rocks', 'Live Shrimp / Fiddler Crab Tight on Bottom Rig'],
            },
        },
        'surf_beach': {
            'label': 'Surf / Beach Troughs',
            'short': 'Surf / Beach Troughs',
            'isFresh': False,
            'structure': {
                'outgoing_prime': 'Rip-channel outflow cuts slicing through the inner sandbar',
                'incoming_flood': 'First deep trough lip & flooded outer bar wash zone',
                'mid_peak': 'Lateral longshore current seam running parallel inside the sandbar',
                'dead_slack': 'Deepest bowl pockets of the inner trough & structure near groins',
            },
            'lures': {
                'hot': ['1–1.5 oz Casting Spoon / Metal Tin (Kastmaster)', 'Floating-to-Mid-Depth Surf Minnow Plug (SP Minnow)'],
                'mid': ['3/4 oz Bucktail or Paddle-Tail Worked Across Trough', 'Double-Drop High-Low Surf Rig w/ Sand Fleas or Shrimp'],
                'cold': ['Fish-Finder Bottom Rig w/ Fresh Cut Bait / Clams', 'Slow-Rolled 1/2 oz Soft Plastic Tight in Trough Bowl'],
            },
        },
    },
    'verdicts': [
        {
            'min': 90,
            'max': 100,
            'headline': 'Ocean Drive-Thru Open — Cancel Work',
            'tier': 'hot',
            'accent': '#10B981',
            'pillText': '#062019',
            'quip': 'Every feeding switch is flipped to ON: strong flow, ideal barometric comfort, and peak metabolism. Cover water fast with reaction lures before the tide turns.',
        },
        {
            'min': 75,
            'max': 89,
            'headline': 'Dinner Bell Ringing — Tie On Moving Bait',
            'tier': 'hot',
            'accent': '#34D399',
            'pillText': '#062019',
            'quip': 'High-percentage strike window. Fish are positioned along predictable current edges and points—throw moving baits that flash and displace water.',
        },
        {
            'min': 55,
            'max': 74,
            'headline': 'Picky Biter Window — Slow Down & Match Hatch',
            'tier': 'mid',
            'accent': '#FBBF24',
            'pillText': '#1F1402',
            'quip': 'Fish are catchable, but one major variable is working against you. Downsize leader, match local forage silhouette, and stretch pauses between twitches.',
        },
        {
            'min': 35,
            'max': 54,
            'headline': 'Grind Mode — Finesse or Stay Home',
            'tier': 'cold',
            'accent': '#FB923C',
            'pillText': '#220E03',
            'quip': 'Weak current or post-front pressure has shut down chasing fish. Trade reaction lures for light-line finesse pinned right inside shaded cover or deep troughs.',
        },
        {
            'min': 0,
            'max': 34,
            'headline': 'Swimming Pool Mode — Bring Extra Snacks',
            'tier': 'cold',
            'accent': '#F87171',
            'pillText': '#260606',
            'quip': 'Dead slack water meets cold-front lockjaw or sluggish water temperature. Expect tough bites—soak natural scent, fish excruciatingly slow, and pack elite boat snacks.',
        },
    ],
}

SCIENCE_ROWS = [
    (
        'Spring vs. Neap Moon Pull',
        'New & Full Moon (syzygy) align solar + lunar gravity for ~20%+ wider tidal swings; Quarter Moon (quadrature) cancels pull into weaker neap tides.',
        'Stronger tidal range accelerates current speed through inlets, creek mouths, and sandbar cuts.',
        'NOAA Ocean Service & NASA Lunar Phases',
        NOAA_SPRING_TIDE_URL,
    ),
    (
        'Moving Water vs. Dead Slack',
        'Tidal currents peak near mid-tide and approach 0 knots during high/low slack water.',
        'Moving water acts as a food conveyor belt; predators stage in eddies and seams, then scatter during dead slack.',
        'NOAA Tides & Currents Tutorial',
        NOAA_CURRENTS_URL,
    ),
    (
        'Inland Lake Tidal Limit',
        'Great Lakes and inland reservoirs experience true astronomical tides under 5 cm (<2 inches).',
        'On freshwater lakes, wind-driven current, dam generation, fronts, and water temperature dominate over moon tides.',
        'NOAA National Ocean Service',
        NOAA_GREAT_LAKES_TIDE_URL,
    ),
    (
        'Barometric Pressure Trend',
        'Standard sea-level pressure is 29.92 inHg (1013.25 hPa / mb). Falling <29.85 inHg precedes fronts; rising >30.20 inHg follows cold fronts.',
        'Falling pressure + cloud cover commonly spark pre-front feeding; rapid post-front high pressure triggers bluebird lockjaw.',
        'NOAA JetStream Air Pressure',
        NOAA_PRESSURE_URL,
    ),
    (
        'Water Temp & Metabolism',
        'Fish are ectotherms: digestion and strike speed peak in species comfort bands (e.g., 62–76°F / 16.7–24.4°C for warm-water bass & inshore gamefish).',
        'Cold water (<54°F) slows metabolism to finesse speeds; overheated water (>80°F) reduces dissolved oxygen and pushes fish deeper.',
        'Florida FWC & NIST SP 811 (°F/°C)',
        FWC_TEMP_URL,
    ),
]

VERDICT_ROWS = [
    ('90–100', 'A / A+', 'Ocean Drive-Thru Open — Cancel Work', 'Fast reaction baits across current rips, drains, and windblown points.'),
    ('75–89', 'B / A-', 'Dinner Bell Ringing — Tie On Moving Bait', 'Steady-retrieve swimbaits, crankbaits, and spoons along ambush seams.'),
    ('55–74', 'C / B-', 'Picky Biter Window — Slow Down & Match Hatch', 'Downsize hooks/leaders, natural colors, suspending twitchbaits with pauses.'),
    ('35–54', 'D / C-', 'Grind Mode — Finesse or Stay Home', 'Slow bottom-contact jigs, Ned rigs, or natural scent tight to shaded cover.'),
    ('0–34', 'F', 'Swimming Pool Mode — Bring Extra Snacks', 'Ultra-slow finesse or live bait in deep pockets—wait for the tide or front shift.'),
]

FAQS = [
    (
        'How does the Tide, Moon & Current Bite Predictor calculate the 0–100 score?',
        'The predictor scores four deterministic physical drivers on a 0–100 scale: current/flow state (up to 34 pts saltwater / 26 pts freshwater), lunar phase & spring/neap tidal range (up to 22 pts salt / 18 pts freshwater), 3-hour barometric pressure trend (up to 24 pts salt / 28 pts freshwater), and water-temperature ectotherm metabolism (up to 20 pts salt / 26 pts freshwater), plus small water-type seam synergies.'
    ),
    (
        'Why is the first 2 hours of an outgoing tide often the strongest saltwater bite window?',
        'As tide drops off shallow grass flats, marshes, and oyster bars, baitfish, shrimp, and crabs are forced out through narrow creek mouths, jetty rips, and piling lanes. Gamefish conserve energy by staging down-current of those choke points and ambushing flushed prey.'
    ),
    (
        'Do moon phases and spring tides create real tides on freshwater bass lakes?',
        'No—NOAA confirms that even the Great Lakes experience true astronomical tides of less than 5 cm (2 inches). On freshwater lakes, moon phases mainly change overnight light levels and solunar transit timing, so our model shifts more scoring weight onto barometric trends, water temperature, and wind-driven or spillway current.'
    ),
    (
        'Why does rapidly rising barometric pressure (>30.20 inHg) cause post-front "lockjaw"?',
        'Rapidly rising pressure typically arrives behind a passing cold front along with bright, cloudless bluebird skies and cooler surface water. Increased atmospheric weight plus sudden high UV light pushes baitfish and predators tight to bottom cover, shaded pilings, and deeper ledges where only slow finesse presentations draw strikes.'
    ),
    (
        'What water temperature range produces peak feeding activity for inshore and bass species?',
        'Most warm-water inshore and freshwater predators (such as largemouth bass, redfish, and speckled trout) show their broadest active feeding metabolism between 62°F and 76°F (16.7°C–24.4°C). Below 54°F (12.2°C), cold-blooded digestion slows sharply; above 80°F (26.7°C), lower dissolved oxygen pushes fish toward moving oxygenated current or deeper thermoclines.'
    ),
    (
        'Can I download the 1200×630 PNG Bite Card and share it in fishing group chats for free?',
        'Yes. The 1200×630 PNG Bite Card renders 100% inside your browser using native HTML5 Canvas with no login or server upload. Click "Download 1200×630 PNG Bite Card" to save the image, or click "Copy Fishing Group-Chat / Reddit Verdict" for an instant shareable text summary.'
    ),
]


def install(pages, root, add):
    cfg_json = json.dumps(CONFIG, ensure_ascii=False).replace('</', '<\\/')

    preset_btns = ''.join(
        f'<button type="button" class="tmbp-preset" data-tmbp-preset="{E(p["id"], quote=True)}">{E(p["label"])}</button>'
        for p in CONFIG['presets']
    )

    moon_opts = ''.join(
        f'<option value="{E(k, quote=True)}"{" selected" if k == CONFIG["defaults"]["moon"] else ""}>{E(v["label"])}</option>'
        for k, v in CONFIG['moons'].items()
    )
    tide_opts = ''.join(
        f'<option value="{E(k, quote=True)}"{" selected" if k == CONFIG["defaults"]["tide"] else ""}>{E(v["label"])}</option>'
        for k, v in CONFIG['tides'].items()
    )
    pressure_opts = ''.join(
        f'<option value="{E(k, quote=True)}"{" selected" if k == CONFIG["defaults"]["pressure"] else ""}>{E(v["label"])}</option>'
        for k, v in CONFIG['pressures'].items()
    )
    water_opts = ''.join(
        f'<option value="{E(k, quote=True)}"{" selected" if k == CONFIG["defaults"]["water"] else ""}>{E(v["label"])}</option>'
        for k, v in CONFIG['waters'].items()
    )

    science_rows_html = ''.join(
        f'<tr>'
        f'<th scope="row">{E(driver)}</th>'
        f'<td>{E(mech)}</td>'
        f'<td><strong>{E(impact)}</strong></td>'
        f'<td><a href="{E(url, quote=True)}" target="_blank" rel="noopener noreferrer">{E(src)} ↗</a></td>'
        f'</tr>'
        for driver, mech, impact, src, url in SCIENCE_ROWS
    )

    verdict_rows_html = ''.join(
        f'<tr>'
        f'<th scope="row" class="cw-mono">{E(band)} / 100</th>'
        f'<td class="cw-mono"><strong>{E(grade)}</strong></td>'
        f'<td><strong>{E(verdict)}</strong></td>'
        f'<td>{E(tactic)}</td>'
        f'</tr>'
        for band, grade, verdict, tactic in VERDICT_ROWS
    )

    body = (
        STYLE
        + '<div class="tide-page"><section class="tide-hero"><div class="wrap">'
        + '<span class="eyebrow">CASTWARD / REAL-PHYSICS FISHING BITE PREDICTOR</span>'
        + '<h1>Tide, Moon &amp; Current Bite Predictor — When Fish Actually Turn On</h1>'
        + '<p class="tide-lead">Dial in moon phase, tidal flow, barometric pressure trend, water temperature, and water type to score your 0–100 bite window (Grade A+ to F), unlock a structure-and-lure playbook, and download a 1200×630 PNG Bite Card for your fishing crew.</p>'
        + '</div></section>'
        + '<section class="wrap cal-page">'
        + '<nav class="field-local-nav" aria-label="Bite predictor sections">'
        + '<a href="#bite-predictor-app">Live predictor</a> · '
        + '<a href="#embed-widget">Embed free widget</a> · '
        + '<a href="#physics-reference">NOAA &amp; metabolism science</a> · '
        + '<a href="#bite-verdict-tiers">0–100 verdict scale</a> · '
        + '<a href="#related-tools">Related tools</a> · '
        + '<a href="#bite-predictor-faq">Questions</a></nav>'
        + '<aside class="geo-answer-box" aria-label="Quick fishing bite physics answer"><p>'
        + '<strong>Quick physics answer:</strong> Fish turn on hardest when four measurable drivers align: '
        + '<strong>moving current</strong> (especially the first 2 hours outgoing or last 2 hours incoming rather than dead slack), '
        + '<strong>spring-tide lunar pull</strong> (new or full moon on coastal water), '
        + '<strong>falling barometric pressure</strong> (&lt;29.85 inHg before a front vs. &gt;30.20 inHg post-front lockjaw), '
        + 'and <strong>active ectotherm water temperature</strong> (62°F–76°F / 16.7°C–24.4°C). '
        + 'On inland freshwater lakes where NOAA confirms astronomical tides stay under 5 cm, wind-driven current, pressure drops, and water temperature carry the bite.'
        + '</p></aside>'
        + '<section id="bite-predictor-app" class="tmbp-shell" data-tide-moon-predictor aria-label="Interactive Tide, Moon and Current Bite Predictor">'
        + '<div class="tmbp-presets" role="group" aria-label="One-click fishing condition presets">'
        + '<span class="tmbp-preset-label">Quick Presets:</span>'
        + preset_btns
        + '</div>'
        + '<div class="tmbp-layout">'
        + '<form class="tmbp-inputs" id="tmbp-form" aria-label="Fishing condition inputs">'
        + '<div class="tmbp-field"><label for="tmbp-moon">1. Moon Phase</label>'
        + '<select id="tmbp-moon" name="moon">' + moon_opts + '</select></div>'
        + '<div class="tmbp-field"><label for="tmbp-tide">2. Tide / Current State</label>'
        + '<select id="tmbp-tide" name="tide">' + tide_opts + '</select></div>'
        + '<div class="tmbp-field"><label for="tmbp-pressure">3. Barometric Pressure Trend</label>'
        + '<select id="tmbp-pressure" name="pressure">' + pressure_opts + '</select></div>'
        + '<div class="tmbp-field"><label for="tmbp-temp"><span>4. Water Temperature</span>'
        + '<span class="tmbp-temp-val" id="tmbp-temp-readout">68°F (20.0°C)</span></label>'
        + '<input class="tmbp-slider" id="tmbp-temp" name="tempF" type="range" min="45" max="85" step="1" value="68">'
        + '<div class="tmbp-slider-ticks"><span>45°F (7.2°C)</span><span>65°F (18.3°C)</span><span>85°F (29.4°C)</span></div></div>'
        + '<div class="tmbp-field"><label for="tmbp-water">5. Water Type</label>'
        + '<select id="tmbp-water" name="water">' + water_opts + '</select></div>'
        + '</form>'
        + '<div>'
        + '<div class="tmbp-score-card" aria-live="polite">'
        + '<div class="tmbp-score-top">'
        + '<div><span class="tmbp-verdict-badge">DETERMINISTIC BITE-WINDOW SCORE</span>'
        + '<div class="tmbp-score-num-wrap"><span class="tmbp-score-num" data-tmbp-score>85</span><span class="tmbp-score-denom">/100</span></div></div>'
        + '<div class="tmbp-grade-pill" data-tmbp-grade aria-label="Bite grade">A-</div>'
        + '</div>'
        + '<h2 class="tmbp-verdict-title" data-tmbp-verdict>Dinner Bell Ringing — Tie On Moving Bait</h2>'
        + '<p class="tmbp-verdict-quip" data-tmbp-quip>High-percentage strike window. Fish are positioned along predictable current edges and points—throw moving baits that flash and displace water.</p>'
        + '<div class="tmbp-meter-track" aria-hidden="true"><div class="tmbp-meter-fill" data-tmbp-meter style="width:85%"></div></div>'
        + '<div class="tmbp-meter-legend"><span>0 · Swimming Pool</span><span>55 · Picky</span><span>75 · Dinner Bell</span><span>90+ · Cancel Work</span></div>'
        + '</div>'
        + '<div class="tmbp-actions">'
        + '<button type="button" class="btn cw-cta-coral" data-tmbp-download>Download 1200×630 PNG Bite Card ↓</button>'
        + '<button type="button" class="btn" data-tmbp-copy>Copy Fishing Group-Chat / Reddit Verdict</button>'
        + '<button type="button" class="btn outline" data-tmbp-native-share hidden>Share Forecast</button>'
        + '</div>'
        + '<p class="tmbp-status" data-tmbp-status role="status" aria-live="polite">Adjust any condition or tap a preset above—your physics breakdown, tactical playbook, and 1200×630 PNG Bite Card update live.</p>'
        + '</div>'
        + '</div>'
        + '<div class="tmbp-panels">'
        + '<div class="tmbp-subpanel"><h3>Exact Feeding Physics Breakdown</h3>'
        + '<div class="tmbp-phys-list" data-tmbp-physics>'
        + '<noscript><p>JavaScript is off. Review the complete NOAA tides, barometric pressure, and water-temperature physics reference tables below.</p></noscript>'
        + '</div></div>'
        + '<div class="tmbp-subpanel"><h3>Tactical Lure, Depth &amp; Structure Playbook</h3>'
        + '<div class="tmbp-playbook-grid" data-tmbp-playbook></div>'
        + '<p class="small" style="margin:.85rem 0 0">Pair this playbook with '
        + '<a href="/tools/fishing-calendar/">NASA Moon Calendar</a> · '
        + '<a href="/tools/fishing-drag-calculator/">Reel Drag Calculator</a> · '
        + '<a href="/tools/angler-iq-quiz/">Angler IQ Quiz</a></p>'
        + '</div>'
        + '</div>'
        + '<div class="tmbp-canvas-box">'
        + '<div class="tmbp-canvas-head"><span>LIVE 1200×630 SHAREABLE PNG BITE CARD PREVIEW</span><small>100% browser-rendered · castward.app/tools/tide-moon-bite-predictor/</small></div>'
        + '<canvas id="tmbp-card-canvas" width="1200" height="630" aria-label="Live shareable 1200 by 630 PNG Bite Card preview"></canvas>'
        + '</div>'
        + '</section>'
        + render_share_bar(PATH, 'Tide, Moon & Current Bite Predictor — When Fish Actually Turn On')
        + '<section id="embed-widget" class="tmbp-embed-section cw-embed-box" aria-label="Embed Free Tide and Moon Bite Widget">'
        + '<span class="eyebrow">FREE EMBEDDABLE WIDGET · ZERO PAYWALLS · DOFOLLOW ATTRIBUTION</span>'
        + '<h2 style="margin:.25rem 0 .45rem">Embed Free Tide &amp; Moon Bite Widget on Your Fishing Blog or Club Site</h2>'
        + '<p style="margin:0 0 .65rem">Drop this interactive real-physics Bite Predictor onto your fishing blog, charter website, tackle shop page, or angling club forum. It runs 100% client-side with zero cookies or sign-ins.</p>'
        + '<div class="tmbp-embed-modes" role="group" aria-label="Choose embed widget layout">'
        + '<button type="button" class="tmbp-embed-mode is-active" data-tmbp-embed-mode="compact" aria-pressed="true">Compact Bite Widget (540px)</button>'
        + '<button type="button" class="tmbp-embed-mode" data-tmbp-embed-mode="full" aria-pressed="false">Full Predictor + Bite Card (760px)</button>'
        + '</div>'
        + '<pre class="tmbp-embed-code"><code id="tmbp-embed-snippet">'
        + E(
            f'<iframe src="{EMBED_URL}" width="100%" height="540" '
            'style="border:1px solid #d7dccb;border-radius:14px;max-width:760px;" loading="lazy" '
            'title="Castward Tide, Moon & Current Bite Predictor Widget"></iframe>'
            f'<p style="font-size:12px;margin-top:6px;">Powered by '
            f'<a href="{SHARE_URL}">Free Tide &amp; Moon Bite Predictor — Castward</a></p>'
        )
        + '</code></pre>'
        + '<div class="tmbp-embed-actions">'
        + '<button type="button" class="btn cw-cta-coral cw-embed-copy" data-tmbp-embed-copy>Copy Embed HTML</button>'
        + f'<a class="btn outline" href="{EMBED_PATH}" target="_blank" rel="noopener">Preview Standalone Widget ↗</a>'
        + '<span class="small cw-embed-status" data-tmbp-embed-status role="status" aria-live="polite" style="color:#0f766e;font-weight:600"></span>'
        + '</div>'
        + '</section>'
        + f'<script type="application/json" id="tmbp-config">{cfg_json}</script>'
        + '<section id="physics-reference"><h2>NOAA Tides, Solunar &amp; Fish Metabolism Primary-Source Reference</h2>'
        + '<p>Every weight in the Tide, Moon &amp; Current Bite Predictor maps directly to documented oceanographic, atmospheric, and fishery biology mechanics rather than secret black-box astrology.</p>'
        + '<div class="field-table-scroll" role="region" tabindex="0" aria-label="NOAA tides, barometric pressure and fish metabolism reference table">'
        + '<table class="cal-table"><thead><tr>'
        + '<th scope="col">Physical Driver</th><th scope="col">Measured Mechanism</th><th scope="col">On-the-Water Feeding Effect</th><th scope="col">Primary Source</th>'
        + '</tr></thead><tbody>'
        + science_rows_html
        + '</tbody></table></div></section>'
        + '<section id="bite-verdict-tiers"><h2>0–100 Bite-Window Score &amp; Verdict Tiers</h2>'
        + '<p>Use the five bite bands below to decide whether to burn moving reaction lures along current seams or downsize into slow finesse presentations.</p>'
        + '<div class="field-table-scroll" role="region" tabindex="0" aria-label="Bite predictor 0 to 100 verdict tiers">'
        + '<table class="cal-table"><thead><tr>'
        + '<th scope="col">Score Band</th><th scope="col">Grade</th><th scope="col">Shareable Verdict</th><th scope="col">Tactical Adjustment</th>'
        + '</tr></thead><tbody>'
        + verdict_rows_html
        + '</tbody></table></div></section>'
        + '<section id="related-tools"><h2>Verify Local Tides, Moon Dates &amp; Tackle Math</h2>'
        + '<p>Combine your physics score with Castward’s live agency data tables and free field calculators:</p>'
        + '<ul>'
        + '<li><a href="/play/">Cast &amp; Catch 5.0 Free Browser Fishing Simulator</a> — Practice spring/neap tide stages, falling pre-front barometer bites, active retrieve cadences, and live sonar reads across 6 waters with no download.</li>'
        + '<li><a href="/tools/free-fishing-days-2027/">2027 US Fishing License &amp; Free-Fishing-Day Finder (All 50 States)</a> — Compare resident/non-resident fees, 2027 free fishing weekends, and calculate 1–6 angler trip costs before you launch.</li>'
        + '<li><a href="/data/2026-2030-fishing-and-marine-timeline/">2026–2030 Fishing &amp; Marine Timeline (Open CC-BY-4.0 Dataset)</a> — Explore the 20-species thermal/current matrix, USGS &gt;68°F Hoot-Owl thresholds, and downloadable JSON/CSV data.</li>'
        + '<li><a href="/tools/angler-iq-quiz/">60-Second Angler IQ Fishing Physics Quiz</a> — Test 7 real on-the-water physics scenarios and earn a 0–100 Rank Badge.</li>'
        + '<li><a href="/tools/fishing-calendar/">Fishing Calendar (2026–2027 NASA Moon &amp; Spring/Neap Dates)</a> — Look up exact new moon, full moon, spring tide, and neap tide dates in your local time zone.</li>'
        + '<li><a href="/tools/fishing-drag-calculator/">Fishing Reel Drag Calculator</a> — Set 20%–33% strike drag and see half-spool drag doubling before hooking into current-fed fish.</li>'
        + '<li><a href="/tools/tides/">Live NOAA Tide Lookup</a> &amp; <a href="/tides/">45-Day NOAA Tide Charts (272 Stations)</a> — Pinpoint exact high, low, and slack times on your coast.</li>'
        + '<li><a href="/tools/barometric-pressure-fishing-chart/">Barometric Pressure &amp; Wind Chart</a> — Convert inHg/hPa and check NWS Small Craft Advisory thresholds before a pre-storm drop.</li>'
        + '<li><a href="/tools/fish-water-temperature-chart/">Fish Water Temperature Chart</a> — Check species-specific feeding, spawning, and coldwater thermal stress ranges.</li>'
        + '</ul></section>'
        + '<section id="bite-predictor-faq"><h2>Tide, Moon &amp; Current Bite Predictor Questions</h2>'
        + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQS)
        + '</section>'
        + '<details class="cal-sources"><summary>Primary Scientific &amp; Agency Sources (7)</summary><ul class="field-sources">'
        + f'<li><a href="{NOAA_SPRING_TIDE_URL}" target="_blank" rel="noopener noreferrer">NOAA National Ocean Service: What Is a Spring Tide vs. Neap Tide?</a></li>'
        + f'<li><a href="{NOAA_CURRENTS_URL}" target="_blank" rel="noopener noreferrer">NOAA Ocean Service: Tidal Currents &amp; Slack Water Mechanics</a></li>'
        + f'<li><a href="{NOAA_GREAT_LAKES_TIDE_URL}" target="_blank" rel="noopener noreferrer">NOAA Ocean Service: Do the Great Lakes Have Tides? (&lt;5 cm Astronomical Limit)</a></li>'
        + f'<li><a href="{NOAA_PRESSURE_URL}" target="_blank" rel="noopener noreferrer">NOAA JetStream: Atmospheric Air Pressure (29.92 inHg / 1013.25 hPa Standard)</a></li>'
        + f'<li><a href="{NASA_MOON_URL}" target="_blank" rel="noopener noreferrer">NASA Science: Moon Phases &amp; Earth-Moon-Sun Alignment</a></li>'
        + f'<li><a href="{FWC_TEMP_URL}" target="_blank" rel="noopener noreferrer">Florida FWC: Freshwater Fishing Tips &amp; Seasonal Water Temperature Behavior</a></li>'
        + f'<li><a href="{NIST_URL}" target="_blank" rel="noopener noreferrer">NIST SP 811: Exact SI Temperature &amp; Pressure Conversion Factors</a></li>'
        + f'</ul><p class="small">Physics model and agency citations reviewed {REVIEWED}. Always verify live NWS marine warnings and local fishing regulations before launching.</p></details>'
        + '<script type="application/ld+json">'
        + json.dumps({
            '@context': 'https://schema.org',
            '@graph': [
                {
                    '@type': 'WebApplication',
                    'name': 'Tide, Moon & Current Bite Predictor — When Fish Actually Turn On',
                    'url': SHARE_URL,
                    'applicationCategory': 'UtilitiesApplication',
                    'operatingSystem': 'Any',
                    'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                    'description': 'Interactive real-physics fishing bite-window predictor scoring moon phase (spring vs. neap tide), tidal current velocity, barometric pressure trend, water temperature metabolism, and water type on a 0-100 scale with tactical lure playbooks and a 1200x630 PNG Bite Card.',
                },
                {
                    '@type': 'Article',
                    'headline': 'Tide, Moon & Current Bite Predictor — When Fish Actually Turn On',
                    'datePublished': REVIEWED,
                    'dateModified': REVIEWED,
                    'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                    'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                    'mainEntityOfPage': SHARE_URL,
                    'citation': [
                        NOAA_SPRING_TIDE_URL,
                        NOAA_CURRENTS_URL,
                        NOAA_GREAT_LAKES_TIDE_URL,
                        NOAA_PRESSURE_URL,
                        NASA_MOON_URL,
                        FWC_TEMP_URL,
                        NIST_URL,
                    ],
                },
                {
                    '@type': 'WebPage',
                    'name': 'Tide, Moon & Current Bite Predictor — When Fish Actually Turn On',
                    'url': SHARE_URL,
                    'speakable': {
                        '@type': 'SpeakableSpecification',
                        'cssSelector': ['h1', '.geo-answer-box', '.tide-lead', 'details summary'],
                    },
                },
                {
                    '@type': 'FAQPage',
                    'mainEntity': [
                        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                        for q, a in FAQS
                    ],
                },
            ],
        }).replace('</', '<\\/')
        + '</script></section></div>'
    )

    add(
        PATH,
        'Tide, Moon & Current Bite Predictor — When Fish Actually Turn On | Castward',
        'Score your 0–100 fishing bite window from moon phase, tidal current, barometric pressure, water temp, and water type. Get a lure playbook + 1200×630 PNG Bite Card.',
        body,
        'tool',
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'tide-moon-bite-predictor.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED

    # Lightweight standalone embeddable widget page (iframe-ready, noindex so canonical stays on /tools/tide-moon-bite-predictor/)
    embed_body = (
        EMBED_STYLE
        + '<section class="tmbp-ew-wrap" data-tide-moon-predictor aria-label="Embeddable Tide, Moon and Current Bite Widget">'
        + '<div class="tmbp-ew-head">'
        + '<h1 class="tmbp-ew-h1">Tide, Moon &amp; Current Bite Predictor</h1>'
        + '<span class="tmbp-ew-badge">0–100 REAL-PHYSICS SCORE</span>'
        + '</div>'
        + '<div class="tmbp-ew-grid">'
        + '<form class="tmbp-ew-inputs" id="tmbp-form" aria-label="Widget fishing condition inputs">'
        + '<div class="tmbp-ew-field"><label for="tmbp-moon">Moon Phase</label><select id="tmbp-moon" name="moon">' + moon_opts + '</select></div>'
        + '<div class="tmbp-ew-field"><label for="tmbp-tide">Tide / Current</label><select id="tmbp-tide" name="tide">' + tide_opts + '</select></div>'
        + '<div class="tmbp-ew-field"><label for="tmbp-pressure">Barometric Trend</label><select id="tmbp-pressure" name="pressure">' + pressure_opts + '</select></div>'
        + '<div class="tmbp-ew-field"><label for="tmbp-temp"><span>Water Temp</span><span id="tmbp-temp-readout">68°F (20.0°C)</span></label>'
        + '<input class="tmbp-ew-slider" id="tmbp-temp" name="tempF" type="range" min="45" max="85" step="1" value="68"></div>'
        + '<div class="tmbp-ew-field"><label for="tmbp-water">Water Type</label><select id="tmbp-water" name="water">' + water_opts + '</select></div>'
        + '</form>'
        + '<div class="tmbp-ew-score" aria-live="polite">'
        + '<div class="tmbp-ew-top">'
        + '<div><span class="tmbp-ew-num" data-tmbp-score>85</span><span class="tmbp-ew-denom">/100</span></div>'
        + '<div class="tmbp-ew-grade" data-tmbp-grade aria-label="Bite grade">A-</div>'
        + '</div>'
        + '<h2 class="tmbp-ew-verdict" data-tmbp-verdict>Dinner Bell Ringing — Tie On Moving Bait</h2>'
        + '<p class="tmbp-ew-quip" data-tmbp-quip>High-percentage strike window along current edges and points.</p>'
        + '<div class="tmbp-ew-bar" aria-hidden="true"><div class="tmbp-ew-fill" data-tmbp-meter style="width:85%"></div></div>'
        + '<div class="tmbp-ew-tip" data-tmbp-embed-tip><strong>Top Play:</strong> Steady moderate sweep · 3.5" Paddle-Tail Swimbait</div>'
        + '</div>'
        + '</div>'
        + '<div class="tmbp-ew-foot">'
        + '<span>NOAA tides, barometer &amp; metabolism physics</span>'
        + f'<a href="{SHARE_URL}" target="_blank" rel="noopener">Powered by Castward Tide &amp; Moon Bite Predictor ↗</a>'
        + '</div>'
        + f'<script type="application/json" id="tmbp-config">{cfg_json}</script>'
        + '</section>'
    )
    add(
        EMBED_PATH,
        'Embeddable Tide, Moon & Current Bite Widget | Castward',
        'Lightweight embeddable 0–100 Tide, Moon & Current Bite Predictor widget for fishing blogs, tackle shops, marinas, and club websites.',
        embed_body,
        'tool',
        noindex=True,
    )
    pages[EMBED_PATH]['atlasAssets'] = (
        '<script src="' + asset(root, 'tide-moon-bite-predictor.js') + '" defer></script>'
    )
    pages[EMBED_PATH]['modified'] = REVIEWED
