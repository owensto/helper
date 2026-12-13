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
    body = '''<section class="cc wrap" data-cast-game data-fish-art="/media/game/fish/" data-plates='__PLATES__'>
<header class="cc-head"><h1>Cast &amp; Catch</h1><p>Tap the water. Watch the float. Land the fish — then challenge a friend to beat your trophy or 90-second Daily Derby bag. Free on phone or computer.</p></header>
<noscript><p class="note">Cast &amp; Catch needs JavaScript. You can still <a href="/environments/">explore real fishing waters</a>.</p></noscript>
<div class="cc-stage" id="cc-stage">
<canvas id="cc-canvas" tabindex="0" role="application" aria-label="Fishing water. Tap the water to cast. Tap when the float goes under. Hold to reel and let go when the line is too tight. With a keyboard: arrow keys aim, Space does each step.">Your browser cannot show the game.</canvas>
<div class="cc-top"><button type="button" id="cc-water-btn" class="cc-chip" aria-haspopup="dialog"><span id="cc-water-name">River</span> <span aria-hidden="true">▾</span></button><span class="cc-stats"><b id="cc-level">LV 1</b><i class="cc-xp" aria-hidden="true"><u id="cc-xp"></u></i><span><b id="cc-coins">300</b> coins</span></span></div>
<div class="cc-rival" id="cc-rival" hidden><span id="cc-rival-text"></span><button type="button" id="cc-rival-go" hidden>Start 90s Derby</button><button type="button" id="cc-rival-close" aria-label="Dismiss challenge">×</button></div>
<p class="cc-streak" id="cc-streak" hidden></p>
<p class="cc-session" id="cc-session" hidden></p>
<div class="cc-side"><button type="button" class="cc-quest" id="cc-quest" aria-haspopup="dialog"><span>Quest · <b id="cc-quest-pay"></b></span><b id="cc-quest-text"></b><i aria-hidden="true"><u id="cc-quest-bar"></u></i><em id="cc-quest-n"></em></button><p class="cc-goal" id="cc-goal"></p></div>
<div class="cc-toast" id="cc-toast" hidden></div>
<div class="cc-fight" id="cc-fight" hidden><div class="cc-tension" role="img" aria-label="Line tension. The green band is safe. Let go in the red."><i class="cc-zone"></i><b id="cc-tension-fill"></b></div><span id="cc-dist"></span><span class="cc-wear" aria-hidden="true">Line <i><u id="cc-wear-fill"></u></i></span></div>
<div class="cc-hint" id="cc-hint" role="status" aria-live="polite"></div>
<div class="cc-rig" id="cc-rig" hidden><p id="cc-rig-hint"></p><div class="cc-rig-row"><div class="cc-depths" role="group" aria-label="Hook depth"><button type="button" data-depth="0" aria-pressed="false">Shallow</button><button type="button" data-depth="1" aria-pressed="true">Mid</button><button type="button" data-depth="2" aria-pressed="false">Deep</button></div><button type="button" id="cc-lure" hidden></button></div></div>
<nav class="cc-tools" aria-label="Game menu"><button type="button" id="cc-derby-btn" class="cc-derby-btn">🏆 Daily Derby</button><button type="button" id="cc-log-btn">Fish Log <span id="cc-log-count">0/34</span></button><button type="button" id="cc-tackle-btn">Tackle</button><button type="button" id="cc-sound" aria-pressed="false">Sound off</button><button type="button" id="cc-full" aria-pressed="false">Full view</button></nav>
<div class="cc-card" id="cc-card" hidden role="group" aria-labelledby="cc-card-name"><div class="cc-card-panel"><div class="cc-card-art"><img id="cc-card-img" alt="" hidden><canvas id="cc-card-art" aria-hidden="true"></canvas></div><div class="cc-card-text"><p class="cc-card-crown" id="cc-card-crown" hidden></p><span class="cc-card-rarity" id="cc-card-rarity"></span><h2 id="cc-card-name"></h2><p class="cc-card-size" id="cc-card-size"></p><div class="cc-card-range" id="cc-card-range"></div><ul class="cc-card-tags" id="cc-card-tags"></ul><p class="cc-card-extra" id="cc-card-extra" hidden></p><p class="cc-card-fact" id="cc-card-fact"></p><p class="cc-card-reward" id="cc-card-reward"></p><div class="cc-card-actions"><button type="button" class="cc-primary" id="cc-again">Cast again</button><button type="button" class="cc-challenge" id="cc-challenge">⚔️ Challenge a buddy</button></div><div class="cc-card-links"><button type="button" id="cc-share">Save trophy card (PNG)</button><button type="button" id="cc-card-log">Open the Fish Log</button><a id="cc-card-real" href="/environments/"></a></div><p class="cc-small">A game catch. Every fish swims away.</p></div></div></div>
</div>
<div class="cc-below">
<section class="cc-how"><h2>How to play</h2><ol><li><b>Cast.</b> Tap the water. Aim for a fish shadow. A big shadow is a big fish.</li><li><b>Hook.</b> Small dips are nibbles. Tap when the float goes under.</li><li><b>Reel.</b> Hold to reel. Keep the bar in the green band: the reel speeds up while you stay there. Let go when it turns red, when the fish runs, or when it jumps.</li></ol><p><b>Quests and streaks.</b> One quest shows on the water with its progress and its coins. Each fish you land in a row adds 10% coins to the next one, up to 50%. A lost fish ends the streak. Rare, legendary and trophy-size fish pay more. Tap the quest for your rank, today’s three quests, the stars of each water and the 3-minute session.</p><p><b>Hook depth.</b> After your third fish you choose a shallow, mid or deep hook before each cast. Each fish in this game bites most at one depth. The bar on the water names the fish you know at that depth. A lure that fits the depth brings more rare fish.</p><p><b>The fight.</b> Some fish run, some jump, some dig down and some shake their head. Let go for a run or a jump. Keep reeling through a head shake. Time in the red wears the line, and a worn line breaks. A trophy or legendary fish needs the net: tap when the ring is on the gold band.</p><p><b>Gold shadow.</b> A gold shadow is a trophy fish: one from the top of the size range of its species in this game. It fights harder and it leaves after a short time.</p><p>The light changes as you fish: daylight, dusk, night, dawn. Walleye, burbot and brown trout feed more in low light, so more of them bite then. A fast tap on the strike sets the hook well and makes the fight shorter.</p><p class="cc-small">Keyboard: arrow keys aim. Space casts, hooks and reels.</p></section>
<section class="cc-daily" id="cc-daily"><h2>Today’s quests &amp; Daily Derby</h2><p id="cc-daily-text"></p><p class="cc-daily-count"><b id="cc-daily-count">0 of 3</b> quests done today</p><div class="cc-daily-bar" role="progressbar" aria-label="Daily quests progress" aria-valuemin="0" aria-valuemax="3" aria-valuenow="0" id="cc-daily-bar"><span id="cc-daily-fill"></span></div><div class="cc-daily-btns"><button type="button" class="cc-secondary" id="cc-daily-go">Fish today’s water</button><button type="button" class="cc-secondary cc-derby-sec" id="cc-daily-derby">🏆 Play 90s Daily Derby</button></div><p class="cc-small">Heaviest fish: <span id="cc-best">No fish yet</span>. Progress stays in this browser.</p></section>
</div>
<section class="cc-log-section" id="fish-log"><div class="cc-log-head"><h2>The Fish Log</h2><p><b data-log-count>0 of 34</b> species caught. Six waters. Common, rare and legendary fish. Each tile keeps your best size and your count.</p></div><div data-fish-log></div></section>
<section class="cc-real"><h2>Fish these waters for real</h2><p>Each game water matches a kind of real water. The guides show where to go, when to go and what to bring.</p><ul>__GUIDES__<li><a href="/atlas/">The trip atlas ↗</a></li><li><a href="/fishing-licenses/">Fishing licences by place ↗</a></li></ul></section>
<dialog class="cc-sheet" id="cc-waters-sheet" aria-labelledby="cc-waters-title"><header><h2 id="cc-waters-title">Choose your water</h2><button type="button" data-close aria-label="Close">×</button></header><div class="cc-waters" id="cc-waters-list"></div><h3>Real places</h3><p class="cc-small">Each place has its own fish and three goals. New places open as your level goes up.</p><ul class="cc-places" id="cc-places-list"></ul></dialog>
<dialog class="cc-sheet" id="cc-tackle-sheet" aria-labelledby="cc-tackle-title"><header><h2 id="cc-tackle-title">Tackle</h2><button type="button" data-close aria-label="Close">×</button></header><p class="cc-small">You have <b id="cc-tackle-coins"></b>. Coins come from fish you land. No real money.</p><ul class="cc-tackle" id="cc-tackle-list"></ul><div id="cc-shop-more"></div></dialog>
<dialog class="cc-sheet" id="cc-goals-sheet" aria-labelledby="cc-goals-title"><header><h2 id="cc-goals-title">Goals</h2><button type="button" data-close aria-label="Close">×</button></header><div id="cc-goals-body"></div></dialog>
<dialog class="cc-sheet" id="cc-log-sheet" aria-labelledby="cc-log-title"><header><h2 id="cc-log-title">Fish Log · <span data-log-count></span></h2><button type="button" data-close aria-label="Close">×</button></header><div data-fish-log></div></dialog>
</section>'''
    body = body.replace('__PLATES__', json.dumps(plates, separators=(',', ':'))).replace('__GUIDES__', guides)
    body += '<script id="career-data" type="application/json">'+json.dumps({'version': 2, 'places': [{k: p[k] for k in ('id', 'name', 'water', 'licence', 'level', 'canonicalPath', 'country', 'speciesIds')} for p in career_data()['places']]}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')+'</script>'
    add('/play/', 'Cast & Catch: A Free Fishing Game | Castward',
        'Tap the water, watch the float and land the fish. A free fishing game with 34 real species on six waters. It runs in your browser, on a phone or a computer.',
        body, 'game')
    pages['/play/']['atlasAssets'] = '<link rel="stylesheet" href="'+asset('game.css')+'">'+''.join(
        '<script src="'+asset(name)+'" defer></script>' for name in ['game-engine.js', 'game-career.js', 'game-play.js'])
