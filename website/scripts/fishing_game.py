"""Cast & Catch: an original one-thumb fishing game with a collectible Fish Log."""
from pathlib import Path
import hashlib
import json
from game_career import career_data

ROOT = Path(__file__).resolve().parents[1]
# Horizon height in each scene image (fraction from the top) and the colour of a fish under that water.
SCENES = {
    'river': (.385, '#0b1d12'), 'lake': (.40, '#131d29'), 'ice': (.405, '#9db4c8'),
    'flats': (.39, '#10403c'), 'offshore': (.382, '#a9c6de'), 'reef': (.375, '#0d3b46'),
}
WATER_GUIDES = [
    ('rivers-streams', 'Rivers and streams'), ('lakes-reservoirs', 'Lakes and reservoirs'), ('ice-fishing', 'Ice fishing'),
    ('saltwater-flats', 'Saltwater flats'), ('offshore', 'Offshore'), ('reef-bottom', 'Reef and bottom'),
]


def asset(name):
    digest = hashlib.sha256((ROOT/'public/assets'/name).read_bytes()).hexdigest()[:12]
    return '/assets/'+name+'?v='+digest


def install(pages, add):
    plates = {w: {'hz': hz, 'shadow': shadow, 'light': w in ('ice', 'offshore'), 'thumb': f'/media/game/{w}-400.webp',
                  'sizes': {str(s): f'/media/game/{w}-{s}.webp' for s in (768, 1152, 1536)}}
              for w, (hz, shadow) in SCENES.items()}
    guides = ''.join(f'<li><a href="/environments/{slug}/">{name} ↗</a></li>' for slug, name in WATER_GUIDES)
    faq_v5 = [
        ('Can I play Cast & Catch 5.0 free fishing game online with no download?',
         'Yes. Cast & Catch 5.0 is a 100% free browser fishing simulator with no download, login, or install required. It runs natively on mobile and desktop browsers using HTML5 Canvas across 6 waters and 34 real fish species.'),
        ('How does the Live Sonar fishing game scope work?',
         'Tap the Sonar button on the game HUD to toggle the Live Sonar depth and bottom-contour scope. Starter mode shows water depth, thermocline or flow line, drop-offs, and your live lure depth trace; equipping the Drift Kayak or Sounder Skiff unlocks the Forward-Facing Target Cone with rarity-colored fish echoes and Boss Leviathan alerts.'),
        ('How do tide, moon, and barometric fronts affect the bite?',
         'Coastal waters (Flats, Reef, Offshore) simulate Spring Incoming Flood, Peak High Slack, Falling Rip Current, and Neap Low tide stages, while freshwater waters (River, Lake, Ice) model Warm Surface Turn, Mid-Depth Thermocline, Deep Structure Hold, and Post-Front Cold Lock. A Falling Pre-Front barometer (29.74 inHg) boosts aggressive strikes (+25%) and pulls feeding fish shallower.'),
        ('How do I win the 3-Stage Angler Cup fishing tournament game?',
         'Launch the Angler Cup from the menu to compete against 4 pro rivals across three 5-cast rounds: River Qualifier (top 3 advance), Flats Semi-Final (top 2 advance), and Offshore Championship (1st wins the Gold Angler Cup and +550 coin purse).'),
        ('What arcade games are included in Castward Fishing Arcade 2.0?',
         'Switch tabs above the canvas to play four connected browser modes: Cast & Catch 5.0 (live sonar fishing simulator), Kingfisher Plunge (60fps bird flyer with GRAZE! +3x near-misses, 4 power-ups, wind tunnels & 25-gate Boss Zones), Salmon Ladder Leap (60fps wrap-around doodle jump waterfall climber with 7 platform types & Sturgeon Hydro-Jetpacks), and Harbor Charter Clicker 2.0 with a 12-node Captain Prestige Skill Tree and 8 skins.'),
        ('How do Golden Arcade Tokens and ?rival= Ghost Markers work?',
         'Every 5 gates cleared in Kingfisher Plunge and every 500m climbed in Salmon Ladder Leap awards shared Golden Arcade Tokens and triggers a live 2x–5x Arcade Rush multiplier in Harbor Charter Clicker. Spend tokens on Starting Shields, Magnet Radius, Hydro-Jet Boost, Geyser Springs, Graze Mastery, and 8 skins, then share a 1-click ?rival= link so friends see your live ghost gate and altitude flag in mid-air.'),
    ]
    schema_v5 = {
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'VideoGame',
                'name': 'Castward Fishing Arcade 2.0 — Cast & Catch 5.0, Bird Flyer, Salmon Doodle Jump & Harbor Clicker',
                'alternateName': ['Cast & Catch', 'Castward Fishing Arcade Games', 'Kingfisher Plunge Bird Flyer', 'Salmon Ladder Leap Doodle Jump'],
                'url': 'https://castward.app/play/',
                'genre': ['Simulation', 'Arcade', 'Sports', 'Fishing Game', 'Incremental Game'],
                'gamePlatform': ['Web Browser', 'Desktop Browser', 'Mobile Web'],
                'playMode': 'SinglePlayer',
                'applicationCategory': 'Game',
                'operatingSystem': 'Any',
                'isAccessibleForFree': True,
                'keywords': 'free fishing game online, fishing arcade games, bird flyer game, salmon doodle jump game, fishing clicker idle game, browser fishing simulator no download, live sonar fishing game',
                'description': '4-in-1 free browser fishing arcade: Cast & Catch 5.0 live sonar fishing simulator (34 species & 7 Boss Leviathans), Kingfisher Plunge 60fps bird flyer with GRAZE! +3x & Boss Zones, Salmon Ladder Leap wrap-around doodle jump climber with 7 platforms, and Harbor Charter Clicker 2.0 with 12-node Prestige Skill Tree, 8 skins & ?rival= ghost racing.',
                'numberOfPlayers': {'@type': 'QuantitativeValue', 'minValue': 1, 'maxValue': 1},
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
                'publisher': {'@type': 'Organization', 'name': 'Castward', 'url': 'https://castward.app/'},
            },
            {
                '@type': 'WebApplication',
                'name': 'Castward 4-in-1 Browser Fishing Arcade & Simulator',
                'url': 'https://castward.app/play/',
                'applicationCategory': 'GameApplication',
                'operatingSystem': 'Any',
                'browserRequirements': 'Requires HTML5 Canvas and JavaScript',
                'isAccessibleForFree': True,
                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                'featureList': [
                    'Cast & Catch 5.0 live sonar fishing simulator with 34 real fish species, 7 Boss Leviathans & 3-Stage Angler Cup',
                    'Kingfisher Plunge 60fps physics bird flyer with GRAZE! +3x near-misses, 4 power-ups, wind tunnels & 25-gate Boss Zones',
                    'Salmon Ladder Leap 60fps wrap-around doodle jump vertical climber with 7 platform types & Sturgeon Hydro-Jetpacks',
                    'Harbor Charter Clicker 2.0 with 10 fleet tiers, Barnacle Parasites, 12-Node Captain Prestige Skill Tree, 8 Hero Skins & shared Golden Arcade Tokens',
                    '1-click ?rival= Ghost Gate & Altitude Flag racing across all arcade modes',
                ],
            },
            {
                '@type': 'FAQPage',
                'mainEntity': [
                    {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                    for q, a in faq_v5
                ],
            },
        ],
    }
    body = '''<section class="cc wrap" data-cast-game data-v5="5.0" data-fish-art="/media/game/fish/" data-plates='__PLATES__'>
<header class="cc-head"><h1>Cast &amp; Catch Arcade 2.0</h1><p>4-in-1 free browser fishing arcade: Cast &amp; Catch 5.0 live sonar simulator (34 real species), Kingfisher Plunge 60fps bird flyer, Salmon Ladder Leap doodle climber &amp; Harbor Charter Clicker 2.0 with shared Golden Tokens &amp; ?rival= ghosts.</p></header>
<noscript><p class="note">Cast &amp; Catch needs JavaScript. You can still <a href="/environments/">explore real fishing waters</a>.</p></noscript>
<div class="cc-ghost-banner" id="cc-ghost-banner" hidden role="status" aria-live="polite"></div>
<nav class="cc-mode-bar" id="cc-mode-bar" aria-label="Arcade mode switcher">
<div class="cc-mode-tabs">
<button type="button" class="active" data-arcade-mode="fishing" aria-pressed="true">🎣 Cast &amp; Catch 5.0</button>
<button type="button" data-arcade-mode="bird" aria-pressed="false">🐦 Kingfisher Plunge</button>
<button type="button" data-arcade-mode="doodle" aria-pressed="false">🚀 Salmon Ladder Leap</button>
<button type="button" data-arcade-mode="clicker" aria-pressed="false">🦀 Harbor Clicker &amp; Shop</button>
</div>
<div class="cc-mode-meta">
<span class="cc-token-pill" title="Earned every 5 Bird Gates &amp; 500m Doodle Climb">🪙 <b id="ca-wallet-tokens">0</b> Tokens</span>
<span class="cc-rush-pill" id="ca-rush-pill" hidden></span>
<button type="button" class="cc-share-pill" data-share-arcade>⚔️ Share Rival Card</button>
</div>
</nav>
<div class="cc-stage" id="cc-stage">
<canvas id="cc-canvas" tabindex="0" role="application" aria-label="Fishing water. Tap the water to cast. Tap when the float goes under. Hold to reel and let go when the line is too tight. With a keyboard: arrow keys aim, Space does each step.">Your browser cannot show the game.</canvas>
<div class="cc-top"><button type="button" id="cc-water-btn" class="cc-chip" aria-haspopup="dialog"><span id="cc-water-name">River</span> <span aria-hidden="true">▾</span></button><span class="cc-stats"><b id="cc-level">LV 1</b><i class="cc-xp" aria-hidden="true"><u id="cc-xp"></u></i><span><b id="cc-coins">300</b> coins</span></span></div>
<button type="button" class="cc-cond-pill" id="cc-cond-pill" title="Live water conditions. Tap to shift weather front."></button>
<div class="cc-sonar" id="cc-sonar-panel" hidden><canvas id="cc-sonar-cv" width="224" height="122" aria-label="Live sonar depth and fish echo scope"></canvas></div>
<button type="button" class="cc-cup-hud" id="cc-cup-hud" hidden aria-haspopup="dialog"></button>
<div class="cc-rival" id="cc-rival" hidden><span id="cc-rival-text"></span><button type="button" id="cc-rival-go" hidden>Start 90s Derby</button><button type="button" id="cc-rival-close" aria-label="Dismiss challenge">×</button></div>
<p class="cc-streak" id="cc-streak" hidden></p>
<p class="cc-session" id="cc-session" hidden></p>
<div class="cc-side"><button type="button" class="cc-quest" id="cc-quest" aria-haspopup="dialog"><span>Quest · <b id="cc-quest-pay"></b></span><b id="cc-quest-text"></b><i aria-hidden="true"><u id="cc-quest-bar"></u></i><em id="cc-quest-n"></em></button><p class="cc-goal" id="cc-goal"></p></div>
<div class="cc-toast" id="cc-toast" hidden></div>
<div class="cc-fight" id="cc-fight" hidden><div class="cc-tension" role="img" aria-label="Line tension. The green band is safe. Let go in the red."><i class="cc-zone"></i><b id="cc-tension-fill"></b></div><span id="cc-dist"></span><span class="cc-wear" aria-hidden="true">Line <i><u id="cc-wear-fill"></u></i></span></div>
<div class="cc-cadence" id="cc-cadence" hidden><span data-cad-name>Twitch-Pause Dead-Stop</span><i aria-hidden="true"><b class="cc-cad-zone"></b><u data-cad-needle></u></i><em data-cad-hits>Tap on gold band</em><button type="button" id="cc-cad-btn">Pulse</button></div>
<div class="cc-hint" id="cc-hint" role="status" aria-live="polite"></div>
<div class="cc-rig" id="cc-rig" hidden><p id="cc-rig-hint"></p><div class="cc-rig-row"><div class="cc-depths" role="group" aria-label="Hook depth"><button type="button" data-depth="0" aria-pressed="false">Shallow</button><button type="button" data-depth="1" aria-pressed="true">Mid</button><button type="button" data-depth="2" aria-pressed="false">Deep</button></div><button type="button" id="cc-lure" hidden></button></div><div class="cc-rig-v5" id="cc-rig-v5"></div></div>
<nav class="cc-tools" aria-label="Game menu"><button type="button" id="cc-cup-btn" class="cc-cup-btn">🏅 Angler Cup</button><button type="button" id="cc-derby-btn" class="cc-derby-btn">🏆 Daily Derby</button><button type="button" id="cc-sonar-btn" aria-pressed="false">📡 Sonar</button><button type="button" id="cc-log-btn">Fish Log <span id="cc-log-count">0/34</span></button><button type="button" id="cc-tackle-btn">Tackle</button><button type="button" id="cc-sound" aria-pressed="false">Sound off</button><button type="button" id="cc-full" aria-pressed="false">Full view</button></nav>
<div class="cc-card" id="cc-card" hidden role="group" aria-labelledby="cc-card-name"><div class="cc-card-panel"><div class="cc-card-art"><img id="cc-card-img" alt="" hidden><canvas id="cc-card-art" aria-hidden="true"></canvas></div><div class="cc-card-text"><p class="cc-card-crown" id="cc-card-crown" hidden></p><span class="cc-card-rarity" id="cc-card-rarity"></span><h2 id="cc-card-name"></h2><p class="cc-card-size" id="cc-card-size"></p><div class="cc-card-range" id="cc-card-range"></div><ul class="cc-card-tags" id="cc-card-tags"></ul><p class="cc-card-extra" id="cc-card-extra" hidden></p><p class="cc-card-fact" id="cc-card-fact"></p><p class="cc-card-reward" id="cc-card-reward"></p><div class="cc-card-actions"><button type="button" class="cc-primary" id="cc-again">Cast again</button><button type="button" class="cc-challenge" id="cc-challenge">⚔️ Challenge a buddy</button></div><div class="cc-card-links"><button type="button" id="cc-share">Save trophy card (PNG)</button><button type="button" id="cc-card-log">Open the Fish Log</button><a id="cc-card-real" href="/environments/"></a></div><p class="cc-small">A game catch. Every fish swims away.</p></div></div></div>
</div>
<div id="cc-arcade-root" class="ca-root" hidden></div>
<div class="cc-below">
<section class="cc-how"><h2>How to play Cast &amp; Catch 5.0</h2><ol><li><b>Read Conditions &amp; Sonar.</b> Check the live <b>Tide/Thermocline &amp; Barometer Pill</b> (tap to cycle weather fronts) and toggle <b>Live Sonar</b> for depth contours—equip Drift Kayak or Sounder Skiff to unlock the Forward-Facing Target Cone.</li><li><b>Cast &amp; Work Cadence.</b> Tap the water to cast on a fish shadow. Before the strike, tap on the gold beat to execute <b>Twitch-Pause Dead-Stop</b>, <b>Jig Lift-Drop</b>, or <b>Surface Strip</b> cadences for boosted reaction strikes and trophy odds.</li><li><b>Hook, Rig &amp; Reel.</b> Tap when the float goes under. Match <b>Knot</b> (Palomar 95%, FG Slim Leader, Non-Slip Loop) and <b>Drag</b> (Safe 22% vs Strike 30%) in Tackle or the rig bar, keep tension in the green band, and land multi-phase <b>Named Boss Leviathans</b>.</li></ol><p><b>Quests, Streaks &amp; 3-Stage Angler Cup.</b> Chain catches for up to +50% streak coins, race the <b>90s Daily Derby</b>, or enter the <b>5-Cast Angler Cup Tournament</b> (River Qualifier → Flats Semi-Final → Offshore Championship) against 4 pro rivals for medals and coin purses.</p><p class="cc-small">Keyboard: arrow keys aim. Space casts, pulses retrieve cadence, hooks and reels. Keys 1–3 set hook depth.</p></section>
<section class="cc-daily" id="cc-daily"><h2>Today’s Quests, Derby &amp; Angler Cup</h2><p id="cc-daily-text"></p><p class="cc-daily-count"><b id="cc-daily-count">0 of 3</b> quests done today</p><div class="cc-daily-bar" role="progressbar" aria-label="Daily quests progress" aria-valuemin="0" aria-valuemax="3" aria-valuenow="0" id="cc-daily-bar"><span id="cc-daily-fill"></span></div><div class="cc-daily-btns"><button type="button" class="cc-secondary" id="cc-daily-go">Fish today’s water</button><button type="button" class="cc-secondary cc-derby-sec" id="cc-daily-derby">🏆 Play 90s Daily Derby</button><button type="button" class="cc-secondary" id="cc-daily-cup">🏅 Start Angler Cup</button></div><p class="cc-small">Heaviest fish: <span id="cc-best">No fish yet</span>. Progress stays in this browser.</p></section>
</div>
<section class="cc-log-section" id="fish-log"><div class="cc-log-head"><h2>The Fish Log &amp; Boss Leviathans</h2><p><b data-log-count>0 of 34</b> species caught across six waters, plus 7 Named Boss Leviathan Crowns. Each tile keeps your best size and count.</p></div><div data-fish-log></div></section>
<section class="cc-real"><h2>Fish these waters for real</h2><p>Each game water matches a kind of real water. Pair your practice with Castward’s <a href="/tools/tide-moon-bite-predictor/">Tide &amp; Moon Bite Predictor</a>, <a href="/tools/fishing-calendar/">2026–2027 Fishing Calendar</a>, and <a href="/tools/angler-iq-quiz/">Angler IQ Physics Quiz</a>.</p><ul>__GUIDES__<li><a href="/atlas/">The trip atlas ↗</a></li><li><a href="/fishing-licenses/">Fishing licences by place ↗</a></li><li><a href="/tools/">All free fishing tools ↗</a></li></ul></section>
<dialog class="cc-sheet" id="cc-waters-sheet" aria-labelledby="cc-waters-title"><header><h2 id="cc-waters-title">Choose your water</h2><button type="button" data-close aria-label="Close">×</button></header><div class="cc-waters" id="cc-waters-list"></div><h3>Real places</h3><p class="cc-small">Each place has its own fish and three goals. New places open as your level goes up.</p><ul class="cc-places" id="cc-places-list"></ul></dialog>
<dialog class="cc-sheet" id="cc-tackle-sheet" aria-labelledby="cc-tackle-title"><header><h2 id="cc-tackle-title">Tackle &amp; Rigging</h2><button type="button" data-close aria-label="Close">×</button></header><p class="cc-small">You have <b id="cc-tackle-coins"></b>. Coins come from fish you land. No real money.</p><ul class="cc-tackle" id="cc-tackle-list"></ul><div id="cc-shop-more"></div></dialog>
<dialog class="cc-sheet" id="cc-goals-sheet" aria-labelledby="cc-goals-title"><header><h2 id="cc-goals-title">Goals</h2><button type="button" data-close aria-label="Close">×</button></header><div id="cc-goals-body"></div></dialog>
<dialog class="cc-sheet" id="cc-cup-sheet" aria-labelledby="cc-cup-title"><header><h2 id="cc-cup-title">Angler Cup Tournament</h2><button type="button" data-close aria-label="Close">×</button></header><div id="cc-cup-body"></div></dialog>
<dialog class="cc-sheet" id="cc-log-sheet" aria-labelledby="cc-log-title"><header><h2 id="cc-log-title">Fish Log · <span data-log-count></span></h2><button type="button" data-close aria-label="Close">×</button></header><div data-fish-log></div></dialog>
</section>'''
    body = body.replace('__PLATES__', json.dumps(plates, separators=(',', ':'))).replace('__GUIDES__', guides)
    body += '<script id="career-data" type="application/json">'+json.dumps({'version': 2, 'places': [{k: p[k] for k in ('id', 'name', 'water', 'licence', 'level', 'canonicalPath', 'country', 'speciesIds')} for p in career_data()['places']]}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')+'</script>'
    body += '<script type="application/ld+json">'+json.dumps(schema_v5, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')+'</script>'
    add('/play/', 'Castward Fishing Arcade 2.0: Fishing Sim, Bird Flyer, Salmon Doodle Jump & Clicker',
        'Play 4 free browser fishing arcade games online with no download: Cast & Catch 5.0 live sonar simulator, Kingfisher Plunge 60fps bird flyer, Salmon Ladder Leap doodle jump climber & Harbor Charter Clicker 2.0.',
        body, 'game')
    pages['/play/']['atlasAssets'] = '<link rel="stylesheet" href="'+asset('game.css')+'">'+''.join(
        '<script src="'+asset(name)+'" defer></script>' for name in ['game-engine.js', 'game-career.js', 'game-v5.js', 'game-play.js', 'game-endgame.js', 'game-arcade.js'])
    pages['/play/']['modified'] = '2026-12-30'
