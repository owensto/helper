const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const EG = require('../public/assets/game-endgame.js');

test('System 1: 18 Stackable Roguelike Perks, 1-of-3 Draft rolls & 6 Secret Evolved God-Synergies', () => {
  assert.equal(EG.ROGUELIKE_PERKS.length, 18);
  assert.equal(EG.GOD_SYNERGIES.length, 6);
  const perkIds = new Set(EG.ROGUELIKE_PERKS.map(p => p.id));
  for (const syn of EG.GOD_SYNERGIES) {
    assert.equal(syn.pair.length, 2);
    for (const id of syn.pair) assert.ok(perkIds.has(id), `synergy pair member ${id} exists`);
  }

  let runPerks = EG.createRunPerks();
  const draft = EG.rollPerkDraft(runPerks, () => 0.25);
  assert.equal(draft.length, 3);
  assert.equal(new Set(draft.map(p => p.id)).size, 3, '3 distinct perk choices');

  // Maxing both chain-graze + bullet-time triggers Storm Sovereign God-Synergy!
  for (const id of ['chain-graze', 'chain-graze', 'bullet-time']) {
    const r = EG.applyPerkChoice(runPerks, id);
    assert.equal(r.ok, true);
    assert.equal(r.evolvedNow.length, 0);
    runPerks = r.perks;
  }
  const evolve = EG.applyPerkChoice(runPerks, 'bullet-time');
  assert.equal(evolve.evolvedNow.length, 1);
  assert.equal(evolve.evolvedNow[0].id, 'storm-sovereign');
  runPerks = evolve.perks;
  const mod = EG.computePerkModifiers(runPerks);
  assert.ok(mod.chainGrazeDmg >= 100);
  assert.ok(mod.bulletTimeSec >= 3.0);
});

test('System 2: 10-World Campaign Map (30 Mastery Stars), Ascension A1..A10 & Multi-Phase HP-Bar Canvas Bosses', () => {
  assert.equal(EG.CAMPAIGN_WORLDS.length, 10);
  let eg = EG.createInitialEndgame(1000);
  assert.equal(EG.isWorldUnlocked(eg, 1), true);
  assert.equal(EG.isWorldUnlocked(eg, 2), false);
  assert.equal(EG.getMaxUnlockedAscension(eg), 0);

  // Beat Worlds 1..10 with 3 stars each -> 30 Campaign Stars & unlocks Ascension A1!
  for (let w = 1; w <= 10; w++) {
    assert.equal(EG.isWorldUnlocked(eg, w), true, `W${w} unlocked`);
    const cr = EG.recordCampaignResult(eg, w, 0, 'bird', 80, 1);
    assert.equal(cr.earnedStars, 3);
    eg = cr.endgame;
  }
  assert.equal(EG.getTotalCampaignStars(eg), 30);
  assert.equal(EG.getMaxUnlockedAscension(eg), 1);

  // Clearing W10 on A1 unlocks A2..A10 cleanly
  eg = EG.recordCampaignResult(eg, 10, 1, 'doodle', 9500, 1).endgame;
  assert.equal(EG.getMaxUnlockedAscension(eg), 2);
  assert.ok(EG.getAscensionModifiers(10).rewardMult > EG.getAscensionModifiers(1).rewardMult);

  // Multi-Phase HP-Bar Canvas Boss steps through Phase 1 -> 2 -> 3 -> Defeat + Crate drop!
  const boss = EG.spawnCanvasBoss('bird', 1, 5, 2, 760, 430, 0);
  assert.equal(boss.phase, 1);
  assert.ok(boss.maxHp > 300);
  // Step enough time for telegraph + projectile fire
  let fired = false;
  for (let i = 0; i < 80; i++) {
    const evs = EG.stepCanvasBoss(boss, 0.05, 190, 210, 760, 430, 0);
    if (evs.some(e => e.type === 'boss_fire')) fired = true;
  }
  assert.equal(fired, true);
  assert.ok(boss.projectiles.length >= 1);

  // Phase transitions & Boss Relic Crate drop on defeat
  const h1 = EG.damageCanvasBoss(boss, boss.maxHp * 0.4);
  assert.equal(boss.phase, 2);
  assert.equal(h1.phaseChanged, true);
  const h2 = EG.damageCanvasBoss(boss, boss.maxHp * 0.4);
  assert.equal(boss.phase, 3);
  const kill = EG.damageCanvasBoss(boss, boss.maxHp, 0.5, true, () => 0.85);
  assert.equal(kill.defeatedNow, true);
  assert.ok(['epic', 'legendary', 'mythic'].includes(kill.crateRarity));
});

test('System 3: 36-Relic Collection Codex, 6-Set Completion Bonuses, Crate Forge & ★1..★5 Star Upgrades', () => {
  assert.equal(EG.RELIC_SETS.length, 6);
  assert.equal(EG.RELIC_CATALOG.length, 36);
  let eg = EG.createInitialEndgame(1000);

  // Crack starter common crate
  const op = EG.openRelicCrate(eg, 'common', () => 0.4);
  assert.equal(op.ok, true);
  assert.equal(op.isNew, true);
  eg = op.endgame;
  assert.equal(EG.computeRelicBonuses(eg).discovered, 1);

  // Star-up discovered relic ★1 -> ★5
  eg.relicShards = 50;
  for (let s = 2; s <= 5; s++) {
    const up = EG.upgradeRelicStar(eg, op.relic.id);
    assert.equal(up.ok, true);
    assert.equal(up.newStars, s);
    eg = up.endgame;
  }
  assert.equal(EG.upgradeRelicStar(eg, op.relic.id).ok, false, 'caps at ★5');

  // Complete a full 6-piece set & verify set bonus activates
  for (const r of EG.RELIC_CATALOG.filter(x => x.setId === 'abyssal-crown')) {
    eg.relics[r.id] = { stars: 1, copies: 1 };
  }
  const bon = EG.computeRelicBonuses(eg);
  assert.ok(bon.completedSets.includes('abyssal-crown'));
  assert.ok(bon.bossDmg >= 1.5);
  assert.ok(bon.clickMult > 1.2);
});

test('System 4: 4-Era Clicker Endgame, Live 6-Asset Commodity Market, 3-Slot Expeditions & 25/50/100 Synergies', () => {
  assert.equal(EG.MARKET_ASSETS.length, 6);
  assert.equal(EG.EXPEDITION_TIERS.length, 3);
  assert.equal(EG.EMPIRE_ERAS.length, 4);

  let mkt = EG.createInitialMarket();
  for (let i = 0; i < 8; i++) mkt = EG.tickMarket(mkt, () => (i * 0.17 + 0.3) % 1);
  assert.ok(mkt.assets.BAIT.history.length >= 20);
  const svg = EG.buildSparklineSvg(mkt.assets.BAIT.history);
  assert.match(svg, /^<svg .*<polyline .*\/>/);

  // Buy low, raise price, sell high -> profit + Golden Tokens!
  const buy = EG.buyMarketAsset(mkt, 'CHRT', 10, 50000);
  assert.equal(buy.ok, true);
  mkt = buy.market;
  mkt.assets.CHRT.price = mkt.assets.CHRT.avgCost * 1.5;
  const sell = EG.sellMarketAsset(mkt, 'CHRT', 'all', 1.0);
  assert.equal(sell.ok, true);
  assert.ok(sell.profit > 250);
  assert.ok(sell.bonusTokens >= 1);

  // 3-Slot Timed Companion Expeditions (1m / 5m / 15m)
  let eg = EG.createInitialEndgame(10000);
  eg = EG.startExpedition(eg, 0, 'scout', 10000).endgame;
  eg = EG.startExpedition(eg, 1, 'survey', 10000).endgame;
  eg = EG.startExpedition(eg, 2, 'apex', 10000).endgame;
  assert.equal(EG.claimExpedition(eg, 0, 20000).ok, false, 'cannot claim before 60s ends');
  const cl0 = EG.claimExpedition(eg, 0, 75000);
  assert.equal(cl0.ok, true);
  assert.equal(cl0.tokens, 2);
  const cl2 = EG.claimExpedition(cl0.endgame, 2, 10000 + 900001, () => 0.1);
  assert.equal(cl2.ok, true);
  assert.ok(['epic', 'legendary', 'mythic'].includes(cl2.crateRarity));

  // 4 Empire Eras + 25/50/100 Cross-Building Synergies
  const era4 = EG.computeEraAndSynergies({ bucket: 100, 'crab-trap': 50, skiff: 25 }, 150_000_000);
  assert.equal(era4.era.id, 4);
  assert.equal(era4.milestone25, 3);
  assert.equal(era4.milestone50, 2);
  assert.equal(era4.milestone100, 1);
  assert.ok(era4.totalMult > 15);
});

test('System 5: Infinite Rolling 3-Quest Mission Board, 50-Tier Free Mastery Pass & Castward byte budgets', () => {
  assert.equal(EG.MASTERY_PASS_TIERS.length, 50);
  let eg = EG.createInitialEndgame(1000);
  assert.equal(eg.quests.length, 3);

  const firstQ = eg.quests[0];
  eg = EG.recordQuestProgress(eg, firstQ.kind, firstQ.target);
  const cl = EG.claimQuest(eg, firstQ.id, () => 0.5);
  assert.equal(cl.ok, true);
  eg = cl.endgame;
  assert.equal(eg.quests.length, 3, 'always 3 live quests');
  assert.notEqual(eg.quests[0].id, firstQ.id, 'immediately dealt a brand-new quest');
  assert.equal(eg.questsCompleted, 1);
  assert.ok(eg.passXp >= firstQ.xp);

  // Level up Pass to Tier 50 and claim rewards cleanly
  eg.passXp = EG.MASTERY_PASS_TIERS[49].xpRequired + 100;
  eg.passLevel = EG.computePassLevel(eg.passXp);
  assert.equal(eg.passLevel, 50);
  const claim50 = EG.claimPassTier(eg, 50);
  assert.equal(claim50.ok, true);
  assert.equal(claim50.reward.crate, 'mythic');
  assert.equal(EG.computePassBonuses(claim50.endgame).title, 'Singularity Captain');

  // Corrupt save restoration never throws
  const restored = EG.restoreEndgame({ selectedWorld: 99, passXp: -5, worldStars: { 1: 9 } });
  assert.equal(restored.selectedWorld, 10);
  assert.equal(restored.worldStars[1], 3);
  assert.equal(restored.quests.length, 3);

  // Hard Castward byte budget invariant: game-play.js untouched (< 104,000 bytes)
  const gpBytes = fs.statSync(path.join(__dirname, '../public/assets/game-play.js')).size;
  assert.ok(gpBytes < 104000, `game-play.js must stay < 104,000 bytes (got ${gpBytes})`);
});
