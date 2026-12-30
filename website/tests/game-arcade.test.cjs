const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const A = require('../public/assets/game-arcade.js');

test('Arcade 2.0 catalogs: 4 bird biomes, 4 doodle biomes, 4 power-ups, 7 platforms, 10 fleet tiers, 12 prestige nodes, 8 skins, 5 token upgrades', () => {
  assert.equal(A.BIRD_BIOMES.length, 4);
  assert.equal(A.DOODLE_BIOMES.length, 4);
  assert.deepEqual(A.DOODLE_BIOMES.map(b => b.minM), [0, 1500, 4000, 8000]);
  assert.equal(A.BIRD_POWERUPS.length, 4);
  assert.deepEqual(A.BIRD_POWERUPS.map(p => p.id), ['shield', 'magnet', 'dash', 'shrink']);
  assert.equal(A.PLATFORM_TYPES.length, 7);
  assert.deepEqual(A.PLATFORM_TYPES.map(p => p.id), ['solid', 'moving', 'cracking', 'cloud', 'spring', 'propeller', 'jetpack']);
  assert.equal(A.FLEET_TIERS.length, 10);
  assert.equal(A.FLEET_TIERS[0].name, 'Bait Bucket');
  assert.equal(A.FLEET_TIERS[9].name, 'Orbital Reef Hatchery');
  assert.equal(A.PRESTIGE_TREE.length, 12);
  const nodeIds = new Set(A.PRESTIGE_TREE.map(n => n.id));
  for (const n of A.PRESTIGE_TREE) {
    for (const req of n.requires) assert.ok(nodeIds.has(req), `valid prerequisite ${req}`);
  }
  assert.equal(A.HERO_SKINS.length, 8);
  assert.equal(A.TOKEN_UPGRADES.length, 5);
});

test('Bird Flyer (Kingfisher Plunge): flap, hold-glide damping, GRAZE! +3x within 12px, 4 power-ups, 25-gate Boss Zone, and ?rival= ghost', () => {
  const meta = A.createInitialState(1000);
  const run = A.createBirdRun(meta, 760, 430, 3);
  assert.equal(run.status, 'ready');
  A.flapBird(run);
  assert.equal(run.status, 'playing');
  assert.ok(run.player.vy < -300);

  // Hold-glide softens downward fall speed compared to freefall
  const runA = A.createBirdRun(meta, 760, 430, 0);
  const runB = A.createBirdRun(meta, 760, 430, 0);
  runA.status = 'playing'; runB.status = 'playing';
  runA.player.vy = 100; runB.player.vy = 100;
  for (let i = 0; i < 15; i++) {
    A.stepBirdRun(runA, 0.03, false, () => 0.5);
    A.stepBirdRun(runB, 0.03, true, () => 0.5);
  }
  assert.ok(runB.player.vy < runA.player.vy, 'hold-glide reduces terminal fall velocity');

  // Near-Miss GRAZE! +3x triggers when passing within 12px of top edge
  const gRun = A.createBirdRun(meta, 760, 430, 1);
  gRun.status = 'playing';
  gRun.player.x = 190;
  gRun.player.y = 140; // top edge of bird = 140 - 15 = 125
  gRun.player.vy = 0;
  gRun.gates = [{
    num: 1, x: 164, w: 56, baseY: 190, gapY: 190, gapH: 140, // topEdge = 120 -> clearance = 5px (<= 12px!)
    amp: 0, speed: 0, phase: 0, passed: false, grazed: false, smashed: false, boss: false
  }];
  A.stepBirdRun(gRun, 0.04, false, () => 0.5);
  assert.equal(gRun.gatesPassed, 1);
  assert.equal(gRun.grazeCombo, 1);
  assert.equal(gRun.score, 4, '1 gate + 3 graze bonus = 4');
  assert.ok(gRun.events.some(e => e.type === 'graze'));

  // Passing rival ghost gate #1 on gate #2 fires rival_beaten + confetti
  gRun.gates.push({
    num: 2, x: 164, w: 56, baseY: 200, gapY: 200, gapH: 160,
    amp: 0, speed: 0, phase: 0, passed: false, grazed: false, smashed: false, boss: false
  });
  gRun.player.y = 200;
  A.stepBirdRun(gRun, 0.04, false, () => 0.5);
  assert.equal(gRun.rivalBeaten, true);
  assert.equal(gRun.confettiFired, true);

  // Bubble Shield absorbs collision & grants invulnerability
  const sRun = A.createBirdRun(meta, 760, 430, 0);
  sRun.status = 'playing';
  sRun.shields = 1;
  sRun.player.x = 190; sRun.player.y = 40;
  sRun.gates = [{ num: 1, x: 175, w: 56, baseY: 260, gapY: 260, gapH: 120, amp: 0, speed: 0, phase: 0, passed: false, grazed: false, smashed: false, boss: false }];
  A.stepBirdRun(sRun, 0.02, false, () => 0.5);
  assert.equal(sRun.status, 'playing', 'shield prevented crash');
  assert.equal(sRun.shields, 0);
  assert.ok(sRun.player.invuln > 0.5);

  // Gale-Dash smashes straight through gates invincibly
  const dRun = A.createBirdRun(meta, 760, 430, 0);
  dRun.status = 'playing';
  dRun.dashGates = 5;
  dRun.player.x = 190; dRun.player.y = 40;
  dRun.gates = [{ num: 1, x: 175, w: 56, baseY: 260, gapY: 260, gapH: 120, amp: 0, speed: 0, phase: 0, passed: false, grazed: false, smashed: false, boss: false }];
  A.stepBirdRun(dRun, 0.02, false, () => 0.5);
  assert.equal(dRun.status, 'playing');
  assert.equal(dRun.gates[0].smashed, true);

  // Boss Zone triggers at gate 25 and pays +3 tokens & +25 score on gate 27 clear
  const bRun = A.createBirdRun(meta, 760, 430, 0);
  bRun.status = 'playing';
  bRun.nextGateNum = 25;
  A.spawnBirdGate(bRun, 500, () => 0.5);
  assert.equal(bRun.gates[0].boss, true);
  assert.equal(bRun.gates[0].isBossTrigger, true);
  bRun.gates = [{ num: 27, x: 162, w: 64, baseY: 210, gapY: 210, gapH: 150, amp: 0, speed: 0, phase: 0, passed: false, grazed: false, smashed: false, boss: true }];
  bRun.player.x = 195; bRun.player.y = 210; bRun.player.vy = 0;
  A.stepBirdRun(bRun, 0.04, false, () => 0.5);
  assert.equal(bRun.bossZonesCleared, 1);
  assert.equal(bRun.bonusTokens, 3);
  assert.ok(bRun.score >= 26);
});

test('Doodle Climber (Salmon Ladder Leap): horizontal wrap-around, 7 platform mechanics, upward camera ratchet, shots/stomps & rival altitude flag', () => {
  const meta = A.createInitialState(1000);
  const run = A.createDoodleRun(meta, 460, 520, 40);

  // Screen-edge horizontal wrap-around
  run.player.x = -12;
  run.player.vx = -300;
  A.stepDoodleRun(run, 0.05, -1, () => 0.5);
  assert.ok(run.player.x > 400, 'wrapped smoothly from left edge to right edge');

  // Cracking trap breaks into falling debris with NO bounce!
  const crackRun = A.createDoodleRun(meta, 460, 520, 0);
  crackRun.platforms = [{ id: 1, type: 'cracking', x: 180, y: 100, w: 80, h: 14, vx: 0, broken: false, used: false }];
  crackRun.player.x = 220; crackRun.player.y = 128; crackRun.player.vy = -120;
  A.stepDoodleRun(crackRun, 0.04, 0, () => 0.5);
  assert.equal(crackRun.platforms[0].broken, true);
  assert.equal(crackRun.debris.length, 2);
  assert.ok(crackRun.player.vy < 0, 'cracking trap gives zero upward bounce');

  // 1-Bounce Vanishing Cloud bounces once then marks used
  const cloudRun = A.createDoodleRun(meta, 460, 520, 0);
  cloudRun.platforms = [{ id: 1, type: 'cloud', x: 180, y: 100, w: 80, h: 14, vx: 0, broken: false, used: false }];
  cloudRun.player.x = 220; cloudRun.player.y = 128; cloudRun.player.vy = -120;
  A.stepDoodleRun(cloudRun, 0.04, 0, () => 0.5);
  assert.equal(cloudRun.platforms[0].used, true);
  assert.ok(cloudRun.player.vy > 500);

  // Coil Spring launches at 2.6x leap velocity
  const sprRun = A.createDoodleRun(meta, 460, 520, 0);
  sprRun.platforms = [{ id: 1, type: 'spring', x: 180, y: 100, w: 80, h: 14, vx: 0, broken: false, used: false }];
  sprRun.player.x = 220; sprRun.player.y = 128; sprRun.player.vy = -120;
  A.stepDoodleRun(sprRun, 0.04, 0, () => 0.5);
  assert.ok(sprRun.player.vy >= 590 * 2.5, 'spring launches at 2.6x');

  // Propeller (+800m) & Hydro-Jetpack (+2,200m) boost targets
  const propRun = A.createDoodleRun(meta, 460, 520, 500);
  propRun.platforms = [{ id: 1, type: 'propeller', x: 180, y: 100, w: 80, h: 14, vx: 0, broken: false, used: false }];
  propRun.player.x = 220; propRun.player.y = 128; propRun.player.vy = -120;
  A.stepDoodleRun(propRun, 0.04, 0, () => 0.5);
  assert.equal(propRun.player.boostType, 'propeller');
  for (let i = 0; i < 60; i++) A.stepDoodleRun(propRun, 0.05, 0, () => 0.5);
  assert.ok(propRun.heightM >= 750, 'propeller climbs ~800m');
  assert.equal(propRun.rivalBeaten, true, 'crossing 500m rival altitude flag triggers victory');
  assert.equal(propRun.confettiFired, true);

  const jetRun = A.createDoodleRun(meta, 460, 520, 0);
  jetRun.platforms = [{ id: 1, type: 'jetpack', x: 180, y: 100, w: 80, h: 14, vx: 0, broken: false, used: false }];
  jetRun.player.x = 220; jetRun.player.y = 128; jetRun.player.vy = -120;
  A.stepDoodleRun(jetRun, 0.04, 0, () => 0.5);
  assert.equal(jetRun.player.boostType, 'jetpack');
  for (let i = 0; i < 90; i++) A.stepDoodleRun(jetRun, 0.05, 0, () => 0.5);
  assert.ok(jetRun.heightM >= 2100, 'jetpack blasts ~2,200m upward');

  // Upward shot destroys hovering hazard
  const shRun = A.createDoodleRun(meta, 460, 520, 0);
  shRun.hazards = [{ x: shRun.player.x, y: shRun.player.y + 42, vx: 0, r: 17, alive: true, kind: 'osprey' }];
  assert.equal(A.fireDoodleShot(shRun), true);
  A.stepDoodleRun(shRun, 0.04, 0, () => 0.5);
  assert.equal(shRun.hazards.length, 0, 'shot destroyed hovering hazard');
  assert.ok(shRun.score >= 120);

  // Altitude biomes scale cleanly across 0 -> 1500 -> 4000 -> 8000+
  assert.equal(A.doodleBiomeFor(0).id, 'falls');
  assert.equal(A.doodleBiomeFor(1500).id, 'canyon');
  assert.equal(A.doodleBiomeFor(4000).id, 'glacier');
  assert.equal(A.doodleBiomeFor(8200).id, 'apex');
});

test('Harbor Charter Clicker 2.0, 12-Node Prestige Tree, 8 Skins, Cross-Game Golden Tokens, Arcade Rush, Offline Cap & ?rival= codec', () => {
  let s = A.createInitialState(1000);

  // Bird & Doodle runs award Golden Tokens (1 per 5 gates / 500m) + live 2x-5x Arcade Rush
  const aw1 = A.awardArcadeRun(s, 'bird', 15, 0, 42, { maxGraze: 3 });
  assert.equal(aw1.tokensAwarded, 3);
  assert.equal(aw1.rushMult, 4);
  assert.equal(aw1.rushSec, 60);
  s = aw1.state;

  const aw2 = A.awardArcadeRun(s, 'doodle', 2000, 0, 2200);
  assert.equal(aw2.tokensAwarded, 4);
  assert.equal(s.goldenTokens + 4, aw2.state.goldenTokens);
  s = aw2.state;
  assert.equal(s.goldenTokens, 7);

  // Spend Golden Tokens on Upgrade & Unlock Skin
  const up1 = A.buyTokenUpgrade(s, 'shieldHearts');
  assert.equal(up1.ok, true);
  s = up1.state;
  assert.equal(A.computeTokenBonuses(s).startingShields, 1);

  s.goldenTokens = 20;
  const sk = A.unlockOrEquipSkin(s, 'sockeye');
  assert.equal(sk.ok, true);
  assert.equal(sk.state.equippedSkin, 'sockeye');
  s = sk.state;

  // Buy fleet tier & verify Arcade Rush multiplies live CPS
  s.coins = 500;
  const buy = A.buyFleetTier(s, 'bucket', 10);
  assert.equal(buy.bought, 10);
  s = buy.state;
  const rushCps = A.getGrossCps(s);
  s.arcadeRush = { mult: 1, remainingSec: 0 };
  const baseCps = A.getGrossCps(s);
  assert.ok(Math.abs(rushCps - baseCps * 4) < 1e-6);

  // Barnacle parasites drain 5% each and return 1.15x on pop
  s = A.spawnBarnacle(s, () => 0.3);
  for (let i = 0; i < 4; i++) s = A.tickClicker(s, 1, () => 0.99);
  assert.equal(s.barnacles[0].latched, true);
  assert.ok(Math.abs(A.getBarnacleDrain(s.barnacles) - 0.05) < 1e-9);
  s = A.tickClicker(s, 5, () => 0.99);
  const stored = s.barnacles[0].storedCoins;
  assert.ok(stored > 0);
  let pop = A.tapBarnacle(s, s.barnacles[0].id);
  pop = A.tapBarnacle(pop.state, pop.state.barnacles[0].id);
  pop = A.tapBarnacle(pop.state, pop.state.barnacles[0].id);
  assert.equal(pop.popped, true);
  assert.ok(pop.reclaimed >= stored * 1.15);
  s = pop.state;

  // Ascension & 12-Node Branching Prestige Skill Tree prerequisites
  s.lifetimeCoins = 10_000_000; // sqrt(100) = 10 Captain Pearls
  const asc = A.ascendHarbor(s, 2000);
  assert.equal(asc.pearlsEarned, 10);
  s = asc.state;
  // Cannot buy child node before parent
  assert.equal(A.canBuyPrestigeNode(s, 'harbor-crits'), false);
  assert.equal(A.canBuyPrestigeNode(s, 'brass-latch'), true);
  s = A.buyPrestigeNode(s, 'brass-latch').state;
  assert.equal(A.canBuyPrestigeNode(s, 'harbor-crits'), true);
  s = A.buyPrestigeNode(s, 'harbor-crits').state;
  s = A.buyPrestigeNode(s, 'diesel-turbines').state;
  s = A.buyPrestigeNode(s, 'night-watch').state;
  assert.equal(A.computePrestigeBonuses(s).offlineCapHours, 24);

  // Offline earnings respect 24h upgraded cap
  s.tiers['crab-trap'] = 10;
  const off = A.calculateOfflineEarnings(s, 40 * 3600 * 1000);
  assert.equal(off.cappedSec, 24 * 3600);
  assert.ok(off.coinsEarned > 0);

  // Base64 Save Export / Import round-trip
  const b64 = A.encodeSave(s);
  const decSave = A.decodeSave(b64);
  assert.equal(decSave.ok, true);
  assert.equal(decSave.state.equippedSkin, 'sockeye');
  assert.equal(decSave.state.prestigeNodes.length, 4);
  assert.equal(A.decodeSave('not-valid-base64!!!').ok, false);

  // Viral Share Card + ?rival= base64url round-trip & XSS stripping
  const card = A.buildShareCard(s, 'https://castward.app');
  assert.match(card.summary, /🐦 15 Gates \| 🚀 2000m \| 🍪/);
  assert.match(card.url, /^https:\/\/castward\.app\/play\/\?rival=[A-Za-z0-9_-]+$/);
  const decodedRival = A.decodeArcadeRival(card.token);
  assert.equal(decodedRival.gates, 15);
  assert.equal(decodedRival.heightM, 2000);
  const xssTok = A.encodeArcadeRival({ name: '<script>x</script>', gates: 9, heightM: 700, coins: 5000, date: '2026-12-30' });
  assert.ok(!A.decodeArcadeRival(xssTok).name.includes('<'));
  assert.equal(A.decodeArcadeRival('invalid!tok'), null);

  // Hard Castward byte budget guard on game-play.js (< 104,000 bytes)
  const gpSize = fs.statSync(path.join(__dirname, '../public/assets/game-play.js')).size;
  assert.ok(gpSize < 104000, `game-play.js must stay < 104,000 bytes (got ${gpSize})`);
});
