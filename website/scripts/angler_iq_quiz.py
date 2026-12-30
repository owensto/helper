"""Interactive 60-Second Angler IQ Fishing Physics Quiz with 0-100 score and 1200x630 PNG Rank Badge."""
import hashlib
import json
from html import escape as E

PATH = '/tools/angler-iq-quiz/'
REVIEWED = '2026-12-29'
SHARE_URL = 'https://castward.app' + PATH

IGFA_URL = 'https://igfa.org/international-angling-rules/'
NOAA_LIGHT_URL = 'https://oceanexplorer.noaa.gov/facts/light-travel.html'
NOAA_SOUND_URL = 'https://oceanservice.noaa.gov/facts/sound.html'
NIST_URL = 'https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8'
UTAH_KNOTS_URL = 'https://wildlife.utah.gov/fishing/fishing-basics/how-to-tie-fishing-knots.html'
FWC_BASS_URL = 'https://myfwc.com/fishing/freshwater/fishing-tips/'


def asset(root, name):
    return '/assets/' + name + '?v=' + hashlib.sha256((root / 'public/assets' / name).read_bytes()).hexdigest()[:12]


STYLE = '''<style>
.aiq-shell{background:var(--surface,#fff);border:1px solid var(--hairline,#ddd8ca);border-radius:16px;padding:1.35rem;margin:1.25rem 0;box-shadow:0 4px 20px rgba(11,37,58,.06)}
.aiq-hud{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.75rem;padding-bottom:.9rem;border-bottom:1px solid var(--hairline,#ddd8ca);margin-bottom:1rem}
.aiq-hud-meta{display:flex;flex-wrap:wrap;gap:1rem;align-items:center;font-family:var(--font-mono,ui-monospace,monospace);font-size:.88rem;font-weight:700;color:var(--navy,#0b253a);font-variant-numeric:tabular-nums}
.aiq-hud-chip{background:var(--fog,#ece9e0);padding:.3rem .65rem;border-radius:999px;color:var(--navy,#0b253a)}
.aiq-progress{width:100%;height:8px;background:var(--fog,#ece9e0);border-radius:999px;overflow:hidden;margin-bottom:1.15rem}
.aiq-progress-fill{height:100%;background:var(--kelp,#0f766e);border-radius:999px;transition:width .25s ease}
.aiq-q-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.5rem;margin-bottom:.75rem}
.aiq-tag{display:inline-block;background:var(--navy,#0b253a);color:#fffef9;font-family:var(--font-mono,ui-monospace,monospace);font-size:.76rem;font-weight:700;letter-spacing:.04em;padding:.28rem .65rem;border-radius:6px;text-transform:uppercase}
.aiq-meta{font-family:var(--font-mono,ui-monospace,monospace);font-size:.8rem;color:var(--slate,#475569)}
.aiq-prompt{font-family:var(--display,Georgia,serif);font-size:clamp(1.2rem,2.4vw,1.5rem);line-height:1.3;color:var(--navy,#0b253a);margin:0 0 1rem}
.aiq-choices{display:grid;gap:.65rem}
.aiq-choice{display:flex;align-items:center;gap:.85rem;width:100%;min-height:52px;text-align:left;padding:.8rem 1rem;border:1.5px solid var(--hairline,#ddd8ca);border-radius:12px;background:var(--parchment,#f7f5ef);color:var(--navy,#0b253a);font-size:1rem;line-height:1.4;cursor:pointer;transition:border-color .15s ease,background-color .15s ease}
.aiq-choice:hover:not(:disabled){border-color:var(--kelp,#0f766e);background:#fff}
.aiq-choice:focus-visible{outline:3px solid var(--kelp,#0f766e);outline-offset:3px}
.aiq-choice:disabled{cursor:default}
.aiq-letter{flex:0 0 32px;height:32px;border-radius:8px;background:var(--navy,#0b253a);color:#fffef9;display:inline-flex;align-items:center;justify-content:center;font-family:var(--font-mono,ui-monospace,monospace);font-weight:700;font-size:.88rem}
.aiq-choice.is-correct{border-color:#0f766e;background:#e6f4f1;color:#0b253a;font-weight:600}
.aiq-choice.is-correct .aiq-letter{background:#0f766e}
.aiq-choice.is-wrong{border-color:#9a3412;background:#fef2ee;color:#0b253a}
.aiq-choice.is-wrong .aiq-letter{background:#9a3412}
.aiq-choice.is-muted{opacity:.62}
.aiq-feedback{margin-top:1rem;padding:1rem 1.15rem;border-radius:12px;border-left:4px solid var(--kelp,#0f766e);background:#eef6f4}
.aiq-feedback.is-miss{border-left-color:#9a3412;background:#fdf3ef}
.aiq-fb-title{font-weight:700;font-size:1.02rem;color:var(--navy,#0b253a);margin-bottom:.35rem}
.aiq-fb-body{margin:0 0 .85rem;color:var(--navy,#0b253a);line-height:1.55;font-size:.96rem}
.aiq-fb-actions{display:flex;flex-wrap:wrap;align-items:center;gap:.85rem}
.aiq-next-btn{min-height:48px}
.aiq-result-top{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1.35rem;align-items:center}
.aiq-score-num{font-family:var(--font-mono,ui-monospace,monospace);font-size:clamp(3rem,6vw,4.25rem);font-weight:800;line-height:1;color:var(--navy,#0b253a);margin:.35rem 0 .6rem;font-variant-numeric:tabular-nums}
.aiq-score-num span{font-size:.42em;color:var(--slate,#475569);margin-left:.15rem}
.aiq-rank-pill{display:inline-block;padding:.45rem 1rem;border-radius:999px;color:#fffef9;font-weight:700;font-size:.98rem;letter-spacing:.03em;text-transform:uppercase;margin-bottom:.65rem}
.aiq-verdict{margin:.35rem 0;font-size:1rem}
.aiq-verdict.win{color:#0f766e}
.aiq-verdict.close{color:#9a3412}
.aiq-verdict.loss{color:#9a3412}
.aiq-rank-desc{margin:.35rem 0 0;color:var(--slate,#475569);line-height:1.5}
.aiq-canvas-wrap{background:#0b253a;border-radius:14px;padding:6px;border:1px solid var(--hairline,#ddd8ca)}
.aiq-canvas-wrap canvas{display:block;width:100%;height:auto;border-radius:10px}
.aiq-share-bar{display:flex;flex-wrap:wrap;gap:.65rem;margin:1.15rem 0 .75rem}
.aiq-share-bar .btn{min-height:48px}
.aiq-share-preview{margin:0 0 1.25rem;padding:.75rem 1rem;background:var(--fog,#ece9e0);border-radius:10px;font-size:.92rem;color:var(--navy,#0b253a);line-height:1.5}
.aiq-review-wrap{margin-top:1.35rem;padding-top:1.15rem;border-top:1px solid var(--hairline,#ddd8ca)}
.aiq-review-wrap h3{margin:0 0 .9rem;color:var(--navy,#0b253a)}
.aiq-review-grid{display:grid;gap:.85rem}
.aiq-review-card{background:var(--parchment,#f7f5ef);border:1px solid var(--hairline,#ddd8ca);border-left:4px solid #0f766e;border-radius:12px;padding:.95rem 1.05rem}
.aiq-review-card.is-miss{border-left-color:#9a3412}
.aiq-review-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.5rem;margin-bottom:.45rem}
.aiq-review-pill{font-family:var(--font-mono,ui-monospace,monospace);font-size:.78rem;font-weight:700;color:var(--navy,#0b253a)}
.aiq-review-card h4{margin:0 0 .45rem;font-size:1rem;color:var(--navy,#0b253a)}
.aiq-review-ans{margin:0 0 .4rem;font-size:.92rem;color:var(--navy,#0b253a);line-height:1.45}
.aiq-review-why{margin:0;font-size:.9rem;color:var(--slate,#475569);line-height:1.5}
.geo-answer-box{background:#eef3e7;border-left:4px solid #0f766e;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0 1.25rem}
.geo-answer-box p{margin:0;color:#0b253a;line-height:1.55}
@media print{.site-header,.site-footer,.field-local-nav,.aiq-share-bar{display:none!important}}
</style>'''


QUESTIONS = [
    {
        'code': 'Q1',
        'topic': 'REEL DRAG PHYSICS',
        'shortTopic': '12-lb Drag',
        'stat': 'IGFA 25–30% rule',
        'prompt': 'You hook a 10-lb largemouth bass on 12-lb fluorocarbon line. Where should your reel strike drag be set before the fight?',
        'choices': [
            '3.0–3.6 lb (25–30% of line rating)',
            '8.0–10.0 lb so the fish cannot peel an inch of line',
            'Locked completely tight (12+ lb) for maximum hook-setting power',
            '0.5–1.0 lb so the spool spins freely on every headshake',
        ],
        'answer': 0,
        'headline': 'Set strike drag to 25%–30% of your weakest link (3.0–3.6 lb on 12-lb line).',
        'explanation': 'Under the IGFA and tournament baseline, strike drag belongs at 25%–30% (up to 33% in heavy cover) of your weakest line or leader rating. Locking drag tight removes shock absorption and leaves zero margin for knot efficiency loss or drag spikes during a run.',
        'calcUrl': '/tools/fishing-drag-calculator/',
        'calcLabel': 'Open Reel Drag Calculator',
        'myth': 'Crank drag down tight so a big bass cannot pull line',
        'rule': '25%–30% strike drag (3.0–3.6 lb on 12-lb line)',
        'source': 'IGFA Angling Rules',
    },
    {
        'code': 'Q2',
        'topic': 'ROD MECHANICS',
        'shortTopic': 'High-Sticking',
        'stat': '45°–60° load curve',
        'prompt': 'That 10-lb bass surges straight under the boat. You lift your rod past 90° straight up ("high-sticking") to keep pressure on. What happens to the blank?',
        'choices': [
            'It absorbs maximum shock because the full blank bends evenly',
            'Bending load concentrates into the thin upper tip section, sharply raising snap risk',
            'Effective drag drops to zero so the line slides freely through the guides',
            'The thick butt section takes 100% of the force while the tip stays straight',
        ],
        'answer': 1,
        'headline': 'High-sticking past 90° overloads the thinnest section of the rod tip.',
        'explanation': 'Fishing rods are tapered beams engineered to transfer fighting load down into the thick backbone at a 45°–60° angle. Lifting past 90° creates an acute fold at the thin graphite tip section, concentrating bending stress until the blank snaps. Drop the rod tip low or sweep sideways when a fish dives under the boat.',
        'calcUrl': '/tools/fishing-rod-power-action-chart/',
        'calcLabel': 'Open Rod Power & Action Chart',
        'myth': 'Lift the rod straight overhead to keep a trophy bass pinned',
        'rule': 'Keep rod angle at 45°–60°; >90° concentrates stress into the thin tip',
        'source': 'Tapered Beam / Rod Blank Mechanics',
    },
    {
        'code': 'Q3',
        'topic': 'UNDERWATER OPTICS',
        'shortTopic': 'Red Lure Depth',
        'stat': '620–750 nm attenuation',
        'prompt': 'You cast a bright crimson-red crankbait into clear lake water and dive it to 15–20 feet. How does that red lure actually appear underwater at that depth?',
        'choices': [
            'Brighter neon red because water magnifies warm pigments',
            'Electric orange-yellow due to sunlight refraction',
            'Muted dark gray or black because long red light wavelengths absorb first',
            'Completely transparent and invisible like fluorocarbon line',
        ],
        'answer': 2,
        'headline': 'Red wavelengths (~620–750 nm) disappear first—looking dark gray/black by 15–20 ft.',
        'explanation': 'Water selectively absorbs sunlight by wavelength (NOAA Ocean Exploration). Long red wavelengths lose energy fastest in the top 10–15 feet, so by 15–20 feet almost no red light reaches the lure to reflect back. A red crankbait still catches deep bass as a crisp dark silhouette against overhead light—just not as bright red.',
        'calcUrl': '/tools/fish-water-temperature-chart/',
        'calcLabel': 'Open Fish Depth & Water Temp Chart',
        'myth': 'Bright red lures stay glowing crimson down at 20 feet',
        'rule': 'Red light absorbs in top 10–15 ft; shifts to dark gray/black by 15–20 ft',
        'source': 'NOAA Ocean Exploration',
    },
    {
        'code': 'Q4',
        'topic': 'FIGHT DYNAMICS',
        'shortTopic': 'Bass Jump',
        'stat': 'Airborne pendulum physics',
        'prompt': 'Your 10-lb bass explodes 2 feet out of the water, violently shaking its head with gills flared. What is the smartest immediate move with your rod?',
        'choices': [
            'Pull upward even harder and reel faster to yank it back down',
            'Drop the rod tip low ("bow to the fish") or sweep low sideways to keep the head down and avoid a slack-line throw',
            'Open the reel bail completely so the line goes totally dead',
            'Crank the drag star all the way tight in mid-air',
        ],
        'answer': 1,
        'headline': 'Bow to the fish—pulling harder helps a jumping bass catapult the lure out.',
        'explanation': 'In air, water resistance disappears and a heavy crankbait or jig acts like a pendulum on stretched line. Pulling up lifts the fish higher and loads spring tension into the line; one headshake releases that tension and slings the hooks free. Dropping the tip low or sweeping sideways keeps the bass down and reduces catastrophic slack.',
        'calcUrl': '/tools/fishing-hook-size-chart/',
        'calcLabel': 'Open Hook Size & Rig Guide',
        'myth': 'Pull harder upward while a bass jumps to keep the line tight',
        'rule': 'Drop the rod tip low ("bow to the fish") to prevent catapult lure throws',
        'source': 'Florida FWC / Bass Fight Mechanics',
    },
    {
        'code': 'Q5',
        'topic': 'KNOT STRENGTH',
        'shortTopic': 'Braid-to-Fluoro',
        'stat': '~90–95%+ retention',
        'prompt': 'You are joining slick 30-lb braided mainline to a 12-lb fluorocarbon leader. Which knot retains the highest straight-line breaking strength (~90–95%+) and slim guide profile?',
        'choices': [
            'A simple dry overhand granny knot',
            'A 4-turn Improved Clinch tied directly with the braid tag',
            'The FG Knot (friction wraps gripping an unbent fluorocarbon leader)',
            'Clipping a bulky snap swivel directly between braid and leader',
        ],
        'answer': 2,
        'headline': 'The FG Knot grips an unbent leader via friction, retaining ~90–95%+ strength.',
        'explanation': 'Slick polyethylene braid slips out of basic clinch/overhand knots and slices into bent fluorocarbon under load. The FG Knot wraps tight braided coils around a straight, un-kinked fluorocarbon core—tightening like a Chinese finger trap under load while sliding smoothly through micro rod guides. (A wet Double Uni is the fastest bank-side backup.)',
        'calcUrl': '/tools/fishing-knots/',
        'calcLabel': 'Open 3D Fishing Knots Guide',
        'myth': 'A quick overhand or basic clinch holds slick braid-to-fluoro',
        'rule': 'FG Knot retains ~90–95%+ straight-line strength; Double Uni is top backup',
        'source': 'Utah DWR / Knot Break Testing',
    },
    {
        'code': 'Q6',
        'topic': 'UNDERWATER ACOUSTICS',
        'shortTopic': 'Bank Footsteps',
        'stat': '1,480 m/s vs 343 m/s',
        'prompt': 'Walking up to a calm pond bank, you stomp heavily along the shoreline before casting. Why do shallow bass spook before they ever see you?',
        'choices': [
            'Sound travels slower in water, trapping an echo right at the shore',
            'Sound travels ~4.3× faster in water (~1,480 m/s) than in air (~343 m/s), sending bank vibrations straight to the fish’s inner ear and lateral line',
            'Bass only react to loud voices in the air, never ground footsteps',
            'Freshwater blocks low-frequency footsteps completely beyond 3 feet',
        ],
        'answer': 1,
        'headline': 'Sound moves ~4.3× faster in water (~1,480 m/s) than air (~343 m/s).',
        'explanation': 'Water is roughly 800× denser than air, so acoustic pressure waves travel at ~1,480 m/s in freshwater versus ~343 m/s in 20°C air (NOAA). Heavy footsteps, slammed boat hatches, or dropped tackle boxes couple low-frequency vibrations straight into the water column, alerting bass via their inner ear (otoliths) and lateral line long before your first cast.',
        'calcUrl': '/tools/barometric-pressure-fishing-chart/',
        'calcLabel': 'Open Barometric & Conditions Chart',
        'myth': 'Only talking loudly spooks fish; bank footsteps do not carry into water',
        'rule': 'Underwater sound travels ~1,480 m/s (~4.3× air speed) with low attenuation',
        'source': 'NOAA National Ocean Service',
    },
    {
        'code': 'Q7',
        'topic': 'SPOOL TORQUE PHYSICS',
        'shortTopic': 'Half-Spool Drag',
        'stat': 'Torque = Force × Radius',
        'prompt': 'A big fish strips half the line radius off your reel spool on a scorching run. You have NOT touched the drag knob. What just happened to the effective drag force pulling on your line?',
        'choices': [
            'Effective drag dropped in half because less line is on the spool',
            'Effective drag stayed identical because the drag knob never moved',
            'Effective drag DOUBLED (~2×) because halving the spool radius doubles linear line tension at fixed washer torque',
            'Effective drag only changes on baitcasters, never on spinning reels',
        ],
        'answer': 2,
        'headline': 'Halving spool radius DOUBLES effective reel drag force (τ = F × r).',
        'explanation': 'Reel drag washers resist a fixed rotational torque (torque = force × spool radius). When a fish peels off half your line radius (0.5 R), the lever arm shrinks by half—forcing the line to pull with 2× the linear tension (F = τ / r) just to turn the spool. A safe 3.0-lb drag (25% of 12-lb line) climbs to 6.0 lb (50%), while an over-tight 6-lb drag hits 12 lb and snaps!',
        'calcUrl': '/tools/fishing-line-spool-calculator/',
        'calcLabel': 'Open Line Spool & Backing Calculator',
        'myth': 'Reel drag stays constant for the entire fight unless you turn the knob',
        'rule': 'At 50% spool radius, effective drag doubles (2×) due to τ = F × r',
        'source': 'IGFA / Rotational Torque Physics',
    },
]

RANKS = [
    {
        'min': 0,
        'max': 29,
        'name': 'Bank Beginner',
        'badgeBg': '#475569',
        'summary': 'Fun day on the bank—nailing drag settings, rod angles, and underwater sound will immediately save you lost trophy fish.',
    },
    {
        'min': 30,
        'max': 56,
        'name': 'Weekend Caster',
        'badgeBg': '#9A3412',
        'summary': 'Solid fundamentals, but 10-lb bass exploit high-sticking, red-light depth loss, and half-spool drag spikes.',
    },
    {
        'min': 57,
        'max': 70,
        'name': 'Structure Hunter',
        'badgeBg': '#B45309',
        'summary': 'Strong angling instincts! Close one or two physics blind spots and you will turn heartbreakers into net jobs.',
    },
    {
        'min': 71,
        'max': 86,
        'name': 'Lake Captain',
        'badgeBg': '#0F766E',
        'summary': 'Sharp water-tested physics! Most weekend anglers miss Q3 or Q7—you are ready to boat a double-digit bass.',
    },
    {
        'min': 87,
        'max': 100,
        'name': 'Tournament Pro',
        'badgeBg': '#0B253A',
        'summary': '100/100 Physics Mastery. From 25% strike drag to 2× half-spool torque and FG knots, that 10-lb trophy is in the net.',
    },
]

FAQS = [
    (
        'How is the Castward Angler IQ score (0–100) calculated?',
        'Each of the 7 real-world fishing physics scenarios carries equal weight, scaled cleanly to a 0–100 Angler IQ score (for example, 5/7 = 71/100, 6/7 = 86/100, and 7/7 = 100/100). Your score unlocks one of five ranks—Bank Beginner, Weekend Caster, Structure Hunter, Lake Captain, or Tournament Pro—plus a downloadable 1200×630 PNG Rank Badge.'
    ),
    (
        'What is the right reel drag setting for 12-lb line when fighting a 10-lb bass?',
        'Set your strike drag to 25%–30% of your weakest line or leader breaking strength—3.0 to 3.6 lb on 12-lb line (up to 4.0 lb / 33% in heavy cover). Measure with a spring or digital scale pulled through every rod guide at a 45° angle so guide friction is included.'
    ),
    (
        'Why does a red fishing lure turn dark gray or black at 15–20 feet deep?',
        'Water filters sunlight selectively by wavelength. Red light has the longest visible wavelength (~620–750 nm) and absorbs first in the top 10–15 feet of water. Past 15–20 feet, virtually no red light remains to reflect off the lure, shifting its visual appearance to dark gray or black while still casting a strong dark silhouette.'
    ),
    (
        'Why does effective fishing reel drag double when a fish empties half your spool?',
        'Drag washers inside a fishing reel apply a fixed rotational torque (torque = force × spool radius). As a long fish run strips line off the spool and cuts the remaining line radius in half, the shorter lever arm doubles the linear pulling force required to turn the spool—turning a 3-lb drag into 6 lb without touching the knob.'
    ),
    (
        'Why is the FG Knot stronger than a clinch or overhand knot for braid-to-fluorocarbon?',
        'Braided line is thin, slick, and low-stretch, so it slips out of simple overhand knots or bites through bent fluorocarbon under load. The FG Knot wraps tight braided coils around a straight, un-kinked fluorocarbon leader, gripping by friction to preserve ~90–95%+ of straight-line strength while passing smoothly through rod guides.'
    ),
    (
        'Does the downloadable PNG Rank Badge work offline without creating an account?',
        'Yes. The quiz and the 1200×630 PNG Rank Badge generator run 100% inside your browser using native HTML5 Canvas with zero login, zero account wall, and zero server uploads. Click "Download PNG Rank Badge" or "Copy Challenge Link" right on your results screen.'
    ),
]


def install(pages, root, add):
    quiz_payload = json.dumps(
        {'questions': QUESTIONS, 'ranks': RANKS, 'shareUrl': SHARE_URL},
        ensure_ascii=False,
    ).replace('</', '<\\/')

    bench_rows = ''.join(
        f'<tr>'
        f'<th scope="row">{E(q["code"])}: {E(q["shortTopic"])}</th>'
        f'<td>{E(q["myth"])}</td>'
        f'<td><strong>{E(q["rule"])}</strong></td>'
        f'<td>{E(q["source"])}</td>'
        f'<td><a href="{E(q["calcUrl"], quote=True)}">{E(q["calcLabel"])} ↗</a></td>'
        f'</tr>'
        for q in QUESTIONS
    )

    rank_rows = ''.join(
        f'<tr>'
        f'<th scope="row" class="cw-mono">{r["min"]}–{r["max"]} / 100</th>'
        f'<td><strong>{E(r["name"])}</strong></td>'
        f'<td>{E(r["summary"])}</td>'
        f'</tr>'
        for r in RANKS
    )

    body = (
        STYLE
        + '<div class="tide-page"><section class="tide-hero"><div class="wrap">'
        + '<span class="eyebrow">CASTWARD / 60-SECOND FISHING PHYSICS CHALLENGE</span>'
        + '<h1>Can You Land a 10-Pound Bass? 60-Second Angler IQ Physics Quiz</h1>'
        + '<p class="tide-lead">Test your real on-the-water physics across 7 high-debate scenarios—12-lb strike drag, high-sticking rod stress, red lure depth optics, bass jumps, FG braid-to-fluoro knots, underwater footsteps, and half-spool drag torque. Earn your 0–100 Angler IQ score and download a 1200×630 PNG Rank Badge.</p>'
        + '</div></section>'
        + '<section class="wrap cal-page">'
        + '<nav class="field-local-nav" aria-label="Angler IQ quiz sections">'
        + '<a href="#quiz-app">Take the 60s quiz</a> · '
        + '<a href="#physics-benchmarks">7 physics benchmarks</a> · '
        + '<a href="#rank-tiers">0–100 rank tiers</a> · '
        + '<a href="#related-calculators">Related calculators</a> · '
        + '<a href="#quiz-faq">Questions</a></nav>'
        + '<aside class="geo-answer-box" aria-label="Quick physics summary"><p>'
        + '<strong>Quick physics answer:</strong> Landing a 10-lb bass on 12-lb tackle comes down to 7 measurable laws: '
        + 'set strike drag to <strong>25%–30%</strong> (3.0–3.6 lb), hold rod angle at <strong>45°–60°</strong> (never high-stick past 90°), '
        + 'remember <strong>red lures shift to dark gray/black by 15–20 ft</strong>, <strong>bow the rod tip</strong> when a bass jumps, '
        + 'join braid to fluorocarbon with an <strong>FG Knot (~90–95%+ strength)</strong>, tread softly because <strong>sound travels ~4.3× faster in water (1,480 m/s)</strong>, '
        + 'and expect <strong>effective drag to double (2×)</strong> at half spool radius.'
        + '</p></aside>'
        + '<section id="quiz-app" class="aiq-shell" data-angler-iq-quiz aria-label="Interactive 60-second Angler IQ Fishing Physics Quiz">'
        + '<div class="aiq-hud">'
        + '<div class="aiq-hud-meta"><span data-aiq-progress-text>Question 1 of 7</span><span class="aiq-hud-chip" data-aiq-streak>0/0 correct</span></div>'
        + '<div class="aiq-hud-meta"><span>Elapsed: <strong data-aiq-timer>00:00</strong></span></div>'
        + '</div>'
        + '<div class="aiq-progress" aria-hidden="true"><div class="aiq-progress-fill" data-aiq-progress-fill style="width:14%"></div></div>'
        + '<div data-aiq-stage>'
        + '<noscript><p><strong>JavaScript is off:</strong> You can still review all 7 fishing physics scenarios, real-world benchmarks, and calculators in the complete reference table below.</p></noscript>'
        + '</div>'
        + '</section>'
        + f'<script type="application/json" id="aiq-data">{quiz_payload}</script>'
        + '<section id="physics-benchmarks"><h2>7 Real-World Fishing Physics Benchmarks (Cheat Sheet)</h2>'
        + '<p>Every question in the Angler IQ challenge is grounded in measurable fluid optics, underwater acoustics, rotational torque, beam mechanics, and agency-documented tackle testing—not dock rumors.</p>'
        + '<div class="field-table-scroll" role="region" tabindex="0" aria-label="Seven fishing physics benchmarks comparison table">'
        + '<table class="cal-table"><thead><tr>'
        + '<th scope="col">Scenario</th><th scope="col">Common Myth</th><th scope="col">Real Physics Benchmark</th><th scope="col">Reference Basis</th><th scope="col">Castward Calculator</th>'
        + '</tr></thead><tbody>'
        + bench_rows
        + '</tbody></table></div></section>'
        + '<section id="rank-tiers"><h2>Angler IQ Score &amp; Rank Badge Scale (0–100)</h2>'
        + '<p>Finish all 7 scenarios to unlock your 0–100 Angler IQ score, a 1200×630 PNG social rank card rendered right in your browser, and a custom challenge link to send to your fishing crew.</p>'
        + '<div class="field-table-scroll" role="region" tabindex="0" aria-label="Angler IQ 0 to 100 rank badge tiers">'
        + '<table class="cal-table"><thead><tr><th scope="col">Angler IQ Score</th><th scope="col">Rank Badge</th><th scope="col">What It Means on the Water</th></tr></thead><tbody>'
        + rank_rows
        + '</tbody></table></div></section>'
        + '<section id="related-calculators"><h2>Master the Math Behind Every Question</h2>'
        + '<p>Turn quiz answers into exact boat-side settings with Castward’s free, offline-capable field calculators:</p>'
        + '<ul>'
        + '<li><a href="/play/">Cast &amp; Catch 5.0 Free Browser Fishing Simulator</a> — Put your drag preset (22% vs 30%), FG/Palomar knot choice, jump-bow timing, and live sonar reads to the test in our free online fishing game.</li>'
        + '<li><a href="/tools/fishing-drag-calculator/">Fishing Reel Drag Calculator</a> — Compute exact 20%–33% strike drag in lb, oz, and kg plus half-spool drag doubling (Q1 &amp; Q7).</li>'
        + '<li><a href="/tools/fishing-knots/">3D Step-by-Step Fishing Knots Guide</a> — Tie stronger braid-to-fluorocarbon and terminal hook knots (Q5).</li>'
        + '<li><a href="/tools/fishing-line-spool-calculator/">Fishing Line Spool &amp; Backing Calculator</a> — Size reel spool capacity and braid-to-mono backing so your spool stays full (Q7).</li>'
        + '<li><a href="/tools/barometric-pressure-fishing-chart/">Barometric Pressure &amp; Wind Chart</a> — Track NOAA pressure trends and coastal wind safety thresholds (Q6).</li>'
        + '<li><a href="/tools/fishing-rod-power-action-chart/">Fishing Rod Power &amp; Action Chart</a> — Match rod taper and backbone to target fish without high-sticking (Q2).</li>'
        + '<li><a href="/species/largemouth-bass/">Largemouth Bass Species Guide</a> — Habitat, seasonal structure, and tackle guidance for trophy bass.</li>'
        + '</ul></section>'
        + '<section id="quiz-faq"><h2>Angler IQ &amp; Fishing Physics Questions</h2>'
        + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQS)
        + '</section>'
        + '<details class="cal-sources"><summary>Sources &amp; Physics References (6)</summary><ul class="field-sources">'
        + f'<li><a href="{IGFA_URL}" target="_blank" rel="noopener noreferrer">International Game Fish Association (IGFA): International Angling Rules &amp; Line Classes</a></li>'
        + f'<li><a href="{NOAA_LIGHT_URL}" target="_blank" rel="noopener noreferrer">NOAA Ocean Exploration: How Far Does Light Travel in the Ocean? (Red Wavelength Attenuation)</a></li>'
        + f'<li><a href="{NOAA_SOUND_URL}" target="_blank" rel="noopener noreferrer">NOAA National Ocean Service: How Fast Does Sound Travel in Water?</a></li>'
        + f'<li><a href="{NIST_URL}" target="_blank" rel="noopener noreferrer">NIST SP 811: SI Unit Conversions (lb, oz, kg, m/s)</a></li>'
        + f'<li><a href="{UTAH_KNOTS_URL}" target="_blank" rel="noopener noreferrer">Utah Division of Wildlife Resources: Fishing Knots &amp; Line Join Basics</a></li>'
        + f'<li><a href="{FWC_BASS_URL}" target="_blank" rel="noopener noreferrer">Florida FWC: Freshwater Fishing Tips &amp; Trophy Bass Handling</a></li>'
        + f'</ul><p class="small">Physics benchmarks verified {REVIEWED}. Always match drag and hook selection to your rod’s rated line class and local fishing regulations.</p></details>'
        + '<script type="application/ld+json">'
        + json.dumps({
            '@context': 'https://schema.org',
            '@graph': [
                {
                    '@type': 'WebApplication',
                    'name': 'Castward Angler IQ Fishing Physics Quiz',
                    'url': SHARE_URL,
                    'applicationCategory': 'EducationalApplication',
                    'operatingSystem': 'Any',
                    'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                    'description': 'Interactive 60-second fishing physics challenge testing reel drag, rod high-sticking, underwater lure optics, jumping bass control, FG knot strength, underwater sound speed, and half-spool drag torque with a 0-100 Angler IQ score and 1200x630 PNG Rank Badge.',
                },
                {
                    '@type': 'Article',
                    'headline': 'Can You Land a 10-Pound Bass? 60-Second Fishing Physics & Angler IQ Quiz',
                    'datePublished': REVIEWED,
                    'dateModified': REVIEWED,
                    'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/about/'},
                    'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                    'mainEntityOfPage': SHARE_URL,
                    'citation': [IGFA_URL, NOAA_LIGHT_URL, NOAA_SOUND_URL, NIST_URL, UTAH_KNOTS_URL, FWC_BASS_URL],
                },
                {
                    '@type': 'WebPage',
                    'name': 'Angler IQ Quiz: Can You Land a 10-lb Bass?',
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
        'Angler IQ Quiz: Can You Land a 10-lb Bass? | Castward',
        'Take the 60-second Castward Angler IQ fishing physics quiz (7 real scenarios). Get your 0–100 score, physics breakdown, and 1200×630 PNG Rank Badge.',
        body,
        'tool',
    )
    pages[PATH]['atlasAssets'] = (
        '<link rel="stylesheet" href="/assets/field-reference.css">'
        '<link rel="stylesheet" href="' + asset(root, 'tide-stations.css') + '">'
        '<link rel="stylesheet" href="' + asset(root, 'fishing-calendar.css') + '">'
        '<script src="' + asset(root, 'angler-iq-quiz.js') + '" defer></script>'
    )
    pages[PATH]['modified'] = REVIEWED
