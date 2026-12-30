/* Castward Arcade 3.0 Endgame Systems:
 * 1. 18 Stackable Roguelike Perks + 6 Secret Evolved God-Synergies (Mid-Run 1-of-3 Draft + 1-Token Reroll)
 * 2. 10-World Campaign Map (30 Mastery Stars) + Ascension A1..A10 + Active Multi-Phase HP-Bar Canvas Boss Engine
 * 3. 36-Relic Collection Codex & Crate Forge (6 Sets x 6 Relics, ★1..★5 Star Upgrades)
 * 4. 4-Era Clicker Endgame: Live 6-Asset Commodity Market + 3-Slot Timed Expeditions + 25/50/100 Cross-Building Synergies
 * 5. Infinite Rolling 3-Quest Mission Board + 50-Tier Free Mastery Pass (Lv. 1 -> Lv. 50)
 * Zero external deps. 100% deterministic for Node tests & browser runtime.
 */
(function (scope) {
  'use strict';

  const ENDGAME_STORAGE_KEY = 'castward-endgame-v3';
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  /* ============================================================================
   * 1. 18 STACKABLE ROGUELIKE PERKS + 6 SECRET EVOLVED GOD-SYNERGIES
   * ========================================================================== */

  const ROGUELIKE_PERKS = [
    { id: 'featherweight', name: 'Featherweight Gravity', icon: '🪶', maxLv: 2, desc: '-14% gravity & silky air control per rank.' },
    { id: 'double-flap', name: 'Mid-Air Double Impulse', icon: '🪽', maxLv: 2, desc: '+1 emergency mid-air boost & stronger flap/bounce.' },
    { id: 'triple-shot', name: 'Triple Homing Bolts', icon: '🔱', maxLv: 2, desc: 'Fire 3 spread homing bolts in Doodle & auto-bolts in Bird.' },
    { id: 'wide-beam', name: 'Wide Platform Beam +35%', icon: '🌉', maxLv: 2, desc: '+35% wider ledges in Doodle & +18px wider gates in Bird.' },
    { id: 'chain-graze', name: 'Chain-Graze Lightning', icon: '⚡', maxLv: 2, desc: 'Near-miss grazes arc lightning onto Bosses & hazards.' },
    { id: 'bullet-time', name: 'Bullet-Time Slow-Mo', icon: '⏳', maxLv: 2, desc: 'Close dodges trigger 0.55x tactical slow-mo for 1.6s.' },
    { id: 'phoenix-revive', name: 'Phoenix Second-Wind', icon: '🔥', maxLv: 2, desc: 'Auto-revive on fatal crash/fall with shockwave blast!' },
    { id: 'golden-greed', name: 'Golden Greed 2.5x', icon: '💰', maxLv: 2, desc: 'Multiplies run score, coins & token drops up to 2.5x.' },
    { id: 'spring-overdrive', name: 'Spring Overdrive 3.4x', icon: '🌊', maxLv: 2, desc: 'Geyser springs surge to 3.4x leap; boosts Bird upward lift.' },
    { id: 'jetpack-fuel', name: 'Jetpack Fuel +50%', icon: '🚀', maxLv: 2, desc: '+50% Hydro-Jet, Bubble Lift & Gale-Dash power/duration.' },
    { id: 'safety-trampoline', name: 'Safety Floor Trampoline', icon: '🛟', maxLv: 2, desc: 'Rechargeable bottom net bounces you back from falls!' },
    { id: 'boss-slayer', name: 'Boss-Slayer +50% DMG', icon: '⚔️', maxLv: 2, desc: '+50% weapon & stomp damage to Multi-Phase Bosses.' },
    { id: 'shield-regen', name: 'Shield Auto-Regen', icon: '🫧', maxLv: 2, desc: 'Regenerates a Bubble Shield every 14s (10s at Lv 2).' },
    { id: 'crit-rapid', name: 'Crit Rapid-Fire', icon: '🎯', maxLv: 2, desc: 'Auto-fires rapid critical harpoons at Bosses & hazards.' },
    { id: 'magnet-vortex', name: 'Magnet Vortex', icon: '🧲', maxLv: 2, desc: '+75% vacuum pull radius on all orbs & power-ups.' },
    { id: 'relic-hunter', name: 'Relic Drop +40%', icon: '🏛️', maxLv: 2, desc: '+40% Relic Crate bonus drops & upgraded crate rarity.' },
    { id: 'combo-lock', name: 'Score Combo Lock', icon: '🔒', maxLv: 2, desc: 'Protects Graze & Boss combos from resetting.' },
    { id: 'speed-burst', name: 'Speed Burst Tempo', icon: '💨', maxLv: 2, desc: '+20% scoring tempo & free Gale-Dash / Boost surges.' }
  ];

  const GOD_SYNERGIES = [
    { id: 'storm-sovereign', name: 'Storm Sovereign', icon: '🌩️', pair: ['chain-graze', 'bullet-time'], color: '#7ef0b8', desc: 'Time-freeze dodges unleash chain lightning shredding Bosses & hazards!' },
    { id: 'immortal-aurora', name: 'Immortal Aurora', icon: '🌌', pair: ['phoenix-revive', 'shield-regen'], color: '#a78bfa', desc: 'Recharging Phoenix + plasma shield aura; traps shatter on contact!' },
    { id: 'orbital-railgun', name: 'Orbital Railgun', icon: '☄️', pair: ['triple-shot', 'crit-rapid'], color: '#38bdf8', desc: '5-beam continuous homing railgun barrage melts Boss HP bars!' },
    { id: 'sky-architect', name: 'Sky Architect', icon: '✨', pair: ['wide-beam', 'safety-trampoline'], color: '#f3cf7a', desc: 'Colossal platforms/gaps + permanent auto-recharging safety net!' },
    { id: 'supersonic-comet', name: 'Supersonic Comet', icon: '🔥', pair: ['spring-overdrive', 'jetpack-fuel'], color: '#ff8a4c', desc: '4x Geyser springs, blazing comet trail & +100% Jetpack/Dash overdrive!' },
    { id: 'midas-singularity', name: 'Midas Singularity', icon: '👑', pair: ['golden-greed', 'relic-hunter'], color: '#ffd678', desc: '4x score/tokens & guaranteed Epic+ Boss Relic Crates!' }
  ];

  function createRunPerks() {
    return { ranks: {}, evolved: [], draftsTaken: 0, phoenixCharges: 0, trampolineReady: false, trampolineCooldown: 0, shieldRegenTimer: 0, slowMoSec: 0 };
  }

  function rollPerkDraft(runPerks, rng = Math.random) {
    const ranks = (runPerks && runPerks.ranks) || {};
    const eligible = ROGUELIKE_PERKS.filter(p => (ranks[p.id] || 0) < p.maxLv);
    const pool = eligible.length >= 3 ? eligible.slice() : ROGUELIKE_PERKS.slice();
    const picks = [];
    while (picks.length < 3 && pool.length > 0) {
      const idx = Math.floor(rng() * pool.length);
      picks.push(pool.splice(idx, 1)[0]);
    }
    return picks;
  }

  function applyPerkChoice(runPerks, perkId) {
    const def = ROGUELIKE_PERKS.find(p => p.id === perkId);
    if (!def) return { ok: false, evolvedNow: [], perks: runPerks };
    const prevLv = runPerks.ranks[perkId] || 0;
    const nextLv = Math.min(def.maxLv, prevLv + 1);
    const nextRanks = { ...runPerks.ranks, [perkId]: nextLv };
    const nextEvolved = runPerks.evolved.slice();
    const evolvedNow = [];
    for (const syn of GOD_SYNERGIES) {
      if (nextEvolved.includes(syn.id)) continue;
      const [a, b] = syn.pair;
      const defA = ROGUELIKE_PERKS.find(x => x.id === a);
      const defB = ROGUELIKE_PERKS.find(x => x.id === b);
      if ((nextRanks[a] || 0) >= defA.maxLv && (nextRanks[b] || 0) >= defB.maxLv) {
        nextEvolved.push(syn.id);
        evolvedNow.push(syn);
      }
    }
    return {
      ok: true,
      evolvedNow,
      perks: {
        ...runPerks,
        ranks: nextRanks,
        evolved: nextEvolved,
        draftsTaken: runPerks.draftsTaken + 1,
        phoenixCharges: runPerks.phoenixCharges + (perkId === 'phoenix-revive' ? 1 : 0) + (evolvedNow.some(s => s.id === 'immortal-aurora') ? 1 : 0),
        trampolineReady: runPerks.trampolineReady || perkId === 'safety-trampoline' || evolvedNow.some(s => s.id === 'sky-architect')
      }
    };
  }

  function computePerkModifiers(runPerks) {
    const r = (runPerks && runPerks.ranks) || {};
    const ev = new Set((runPerks && runPerks.evolved) || []);
    return {
      gravityMult: Math.max(0.62, 1 - (r.featherweight || 0) * 0.14),
      doubleImpulse: (r['double-flap'] || 0),
      shotCount: ev.has('orbital-railgun') ? 5 : (r['triple-shot'] || 0) >= 2 ? 3 : (r['triple-shot'] || 0) === 1 ? 2 : 1,
      homingShots: (r['triple-shot'] || 0) > 0 || ev.has('orbital-railgun'),
      wideMult: 1 + (r['wide-beam'] || 0) * 0.35 + (ev.has('sky-architect') ? 0.3 : 0),
      gapBonusPx: (r['wide-beam'] || 0) * 18 + (ev.has('sky-architect') ? 16 : 0),
      chainGrazeDmg: (r['chain-graze'] || 0) * 28 + (ev.has('storm-sovereign') ? 55 : 0),
      bulletTimeSec: (r['bullet-time'] || 0) * 1.1 + (ev.has('storm-sovereign') ? 1.0 : 0),
      scoreMult: (1 + (r['golden-greed'] || 0) * 0.75) * (ev.has('midas-singularity') ? 1.6 : 1),
      springMult: (1 + (r['spring-overdrive'] || 0) * 0.16) * (ev.has('supersonic-comet') ? 1.25 : 1),
      jetpackMult: (1 + (r['jetpack-fuel'] || 0) * 0.5) * (ev.has('supersonic-comet') ? 1.35 : 1),
      bossDmgMult: (1 + (r['boss-slayer'] || 0) * 0.5) * (ev.has('orbital-railgun') ? 1.5 : 1),
      shieldRegenPeriod: (r['shield-regen'] || 0) === 0 ? 0 : ev.has('immortal-aurora') ? 7 : r['shield-regen'] >= 2 ? 10 : 14,
      rapidFireInterval: ev.has('orbital-railgun') ? 0.24 : (r['crit-rapid'] || 0) >= 2 ? 0.35 : (r['crit-rapid'] || 0) === 1 ? 0.5 : 0.72,
      magnetMult: 1 + (r['magnet-vortex'] || 0) * 0.75,
      relicBonusChance: (r['relic-hunter'] || 0) * 0.4 + (ev.has('midas-singularity') ? 0.6 : 0),
      comboLock: (r['combo-lock'] || 0) > 0,
      speedScoreBonus: (r['speed-burst'] || 0) * 0.2,
      guaranteedEpicCrate: ev.has('midas-singularity')
    };
  }

  /* ============================================================================
   * 2. 10-WORLD CAMPAIGN MAP (30 STARS) + ASCENSION A1..A10 + ACTIVE BOSS ENGINE
   * ========================================================================== */

  const CAMPAIGN_WORLDS = [
    { id: 1, name: 'W1 · Cedar Harbor Docks', biomeSky: ['#173642', '#e9b77c'], accent: '#f3cf7a', mod: 'Calm Harbor Breeze', speedMult: 1.0, gravMult: 1.0, hazardMult: 1.0, rewardMult: 1.0, bossName: 'Captain Ironhook', birdStars: [10, 20, 32], doodleStars: [600, 1400, 2400] },
    { id: 2, name: 'W2 · Foghorn Reef Shoals', biomeSky: ['#132c3d', '#5c939e'], accent: '#7ef0b8', mod: 'Swaying Buoy Gates', speedMult: 1.05, gravMult: 1.0, hazardMult: 1.1, rewardMult: 1.15, bossName: 'Reef Kraken', birdStars: [12, 24, 36], doodleStars: [800, 1700, 2800] },
    { id: 3, name: 'W3 · Chinook Falls Gorge', biomeSky: ['#173936', '#4a7f76'], accent: '#9be7ff', mod: 'Fast Waterfall Drafts', speedMult: 1.1, gravMult: 1.04, hazardMult: 1.15, rewardMult: 1.3, bossName: 'King Grizzly', birdStars: [14, 26, 40], doodleStars: [1000, 2000, 3200] },
    { id: 4, name: 'W4 · Kelp Forest Trench', biomeSky: ['#0d2b2b', '#226b5c'], accent: '#a8ff78', mod: 'Dense Pearl Currents', speedMult: 1.14, gravMult: 0.96, hazardMult: 1.2, rewardMult: 1.45, bossName: 'Moray Sovereign', birdStars: [16, 28, 44], doodleStars: [1200, 2400, 3800] },
    { id: 5, name: 'W5 · Hurricane Breakwater', biomeSky: ['#1b1e3b', '#c66a4d'], accent: '#ff9266', mod: 'Gale Crosswinds', speedMult: 1.18, gravMult: 1.06, hazardMult: 1.28, rewardMult: 1.65, bossName: 'Tempest Albatross', birdStars: [18, 30, 48], doodleStars: [1400, 2800, 4400] },
    { id: 6, name: 'W6 · Glacial Fjord Spillway', biomeSky: ['#1c2d4a', '#a8d0e6'], accent: '#6cd8ff', mod: 'Sub-Zero Cracking Ice', speedMult: 1.22, gravMult: 1.02, hazardMult: 1.35, rewardMult: 1.85, bossName: 'Icebreaker Orca', birdStars: [20, 34, 52], doodleStars: [1600, 3200, 5000] },
    { id: 7, name: 'W7 · Bioluminescent Abyss', biomeSky: ['#081024', '#17375e'], accent: '#80ffdb', mod: 'High-Voltage Graze +40%', speedMult: 1.26, gravMult: 0.94, hazardMult: 1.45, rewardMult: 2.1, bossName: 'Lantern Leviathan', birdStars: [22, 38, 56], doodleStars: [1800, 3600, 5800] },
    { id: 8, name: 'W8 · Volcano Atoll Caldera', biomeSky: ['#2b0f14', '#b84220'], accent: '#ffb84a', mod: 'Thermal Updraft Plumes', speedMult: 1.3, gravMult: 1.08, hazardMult: 1.55, rewardMult: 2.4, bossName: 'Magma Marlin', birdStars: [25, 42, 62], doodleStars: [2000, 4200, 6800] },
    { id: 9, name: 'W9 · Leviathan Graveyard', biomeSky: ['#120e24', '#392859'], accent: '#c4b5fd', mod: 'Armored Bosses +60% Relics', speedMult: 1.34, gravMult: 1.05, hazardMult: 1.65, rewardMult: 2.8, bossName: 'Bone Dreadnought', birdStars: [28, 46, 68], doodleStars: [2400, 4800, 7600] },
    { id: 10, name: 'W10 · Pelagic Singularity', biomeSky: ['#040612', '#193b5c'], accent: '#ffd678', mod: 'Cosmic Tide · 3.5x Loot', speedMult: 1.38, gravMult: 1.0, hazardMult: 1.8, rewardMult: 3.5, bossName: 'Abyssal World-Eater', birdStars: [30, 50, 75], doodleStars: [2800, 5600, 9000] }
  ];

  function getWorldDef(worldId) {
    return CAMPAIGN_WORLDS.find(w => w.id === worldId) || CAMPAIGN_WORLDS[0];
  }

  function evaluateWorldStars(worldId, mode, metric) {
    const w = getWorldDef(worldId);
    const thresholds = mode === 'bird' ? w.birdStars : w.doodleStars;
    let stars = 0;
    for (const th of thresholds) if (metric >= th) stars++;
    return stars;
  }

  function getTotalCampaignStars(endgame) {
    const map = (endgame && endgame.worldStars) || {};
    let total = 0;
    for (const w of CAMPAIGN_WORLDS) total += clamp(map[w.id] || 0, 0, 3);
    return total;
  }

  function isWorldUnlocked(endgame, worldId) {
    if (worldId <= 1) return true;
    const prevStars = (endgame && endgame.worldStars && endgame.worldStars[worldId - 1]) || 0;
    return prevStars >= 1;
  }

  function getMaxUnlockedAscension(endgame) {
    const w10 = (endgame && endgame.worldStars && endgame.worldStars[10]) || 0;
    if (w10 < 1) return 0;
    return clamp(1 + (endgame.highestAscensionCleared || 0), 1, 10);
  }

  function getAscensionModifiers(ascensionLv) {
    const a = clamp(Math.floor(ascensionLv || 0), 0, 10);
    return {
      level: a,
      bossHpMult: 1 + a * 0.22,
      speedMult: 1 + a * 0.05,
      rewardMult: 1 + a * 0.25
    };
  }

  // Active Multi-Phase HP-Bar Canvas Boss Engine (works in BOTH Bird Flyer & Doodle Climber!)
  function spawnCanvasBoss(mode, tierIndex, worldId, ascensionLv, canvasW, canvasH, baseWorldY = 0) {
    const w = getWorldDef(worldId);
    const asc = getAscensionModifiers(ascensionLv);
    const maxHp = Math.round((180 + tierIndex * 95 + worldId * 38) * asc.bossHpMult);
    return {
      id: 'boss-' + mode + '-' + tierIndex,
      mode,
      tierIndex,
      name: w.bossName + (tierIndex > 1 ? ' Mk.' + tierIndex : ''),
      hp: maxHp,
      maxHp,
      phase: 1, // 1 (>66%) -> 2 (33%..66% Enraged) -> 3 (<=33% Overdrive)
      x: mode === 'bird' ? canvasW - 110 : canvasW * 0.5,
      y: mode === 'bird' ? canvasH * 0.45 : baseWorldY + 230,
      r: 34,
      vx: mode === 'bird' ? 0 : 120,
      vy: mode === 'bird' ? 90 : 0,
      attackTimer: 2.2,
      telegraphSec: 0,
      telegraphTargetY: canvasH * 0.5,
      projectiles: [],
      hitFlash: 0,
      defeated: false,
      crateDropped: null
    };
  }

  function damageCanvasBoss(boss, amount, relicRarityBonus = 0, guaranteedEpic = false, rng = Math.random) {
    if (!boss || boss.defeated) return { defeatedNow: false, phaseChanged: false, crateRarity: null };
    const prevPhase = boss.phase;
    boss.hp = Math.max(0, boss.hp - Math.max(1, amount));
    boss.hitFlash = 0.16;
    const ratio = boss.hp / boss.maxHp;
    boss.phase = ratio <= 0.33 ? 3 : ratio <= 0.66 ? 2 : 1;
    const phaseChanged = boss.phase !== prevPhase;
    if (boss.hp <= 0) {
      boss.defeated = true;
      const roll = rng() + relicRarityBonus * 0.25 + boss.tierIndex * 0.08;
      let crateRarity = 'rare';
      if (roll > 1.05) crateRarity = 'mythic';
      else if (roll > 0.78) crateRarity = 'legendary';
      else if (roll > 0.42 || guaranteedEpic) crateRarity = 'epic';
      boss.crateDropped = crateRarity;
      return { defeatedNow: true, phaseChanged, crateRarity };
    }
    return { defeatedNow: false, phaseChanged, crateRarity: null };
  }

  function stepCanvasBoss(boss, dt, playerX, playerY, canvasW, canvasH, cameraY = 0) {
    if (!boss || boss.defeated) return [];
    const s = clamp(dt, 0, 0.05);
    const events = [];
    if (boss.hitFlash > 0) boss.hitFlash = Math.max(0, boss.hitFlash - s);

    const speedScale = boss.phase === 3 ? 1.55 : boss.phase === 2 ? 1.25 : 1.0;
    if (boss.mode === 'bird') {
      boss.x = canvasW - 96;
      boss.y += boss.vy * speedScale * s;
      if (boss.y < 76) { boss.y = 76; boss.vy = Math.abs(boss.vy); }
      if (boss.y > canvasH - 84) { boss.y = canvasH - 84; boss.vy = -Math.abs(boss.vy); }
    } else {
      boss.y = cameraY + canvasH - 108;
      boss.x += boss.vx * speedScale * s;
      if (boss.x < 56) { boss.x = 56; boss.vx = Math.abs(boss.vx); }
      if (boss.x > canvasW - 56) { boss.x = canvasW - 56; boss.vx = -Math.abs(boss.vx); }
    }

    // Telegraphed attacks!
    if (boss.telegraphSec > 0) {
      boss.telegraphSec -= s;
      if (boss.telegraphSec <= 0) {
        const count = boss.phase === 3 ? 3 : boss.phase === 2 ? 2 : 1;
        for (let i = 0; i < count; i++) {
          const spread = (i - (count - 1) * 0.5) * 0.24;
          if (boss.mode === 'bird') {
            const ang = Math.atan2(boss.telegraphTargetY - boss.y, playerX - boss.x) + spread;
            boss.projectiles.push({ x: boss.x - 24, y: boss.y, vx: Math.cos(ang) * 290, vy: Math.sin(ang) * 290, r: 8, alive: true });
          } else {
            boss.projectiles.push({ x: boss.x + spread * 120, y: boss.y - 26, vx: spread * 140, vy: -260, r: 8, alive: true });
          }
        }
        events.push({ type: 'boss_fire' });
        boss.attackTimer = boss.phase === 3 ? 1.55 : boss.phase === 2 ? 2.0 : 2.55;
      }
    } else {
      boss.attackTimer -= s;
      if (boss.attackTimer <= 0) {
        boss.telegraphSec = 0.65;
        boss.telegraphTargetY = playerY;
        events.push({ type: 'boss_telegraph' });
      }
    }

    for (const pr of boss.projectiles) {
      pr.x += pr.vx * s;
      pr.y += pr.vy * s;
      if (boss.mode === 'bird' && (pr.x < -30 || pr.y < -30 || pr.y > canvasH + 30)) pr.alive = false;
      if (boss.mode === 'doodle' && (pr.y < cameraY - 50 || pr.x < -30 || pr.x > canvasW + 30)) pr.alive = false;
    }
    boss.projectiles = boss.projectiles.filter(p => p.alive);
    return events;
  }

  /* ============================================================================
   * 3. 36-RELIC COLLECTION CODEX & CRATE FORGE (6 SETS x 6 RELICS, ★1..★5)
   * ========================================================================== */

  const RELIC_SETS = [
    { id: 'harbor-brass', name: 'Harbor Brass', stat: 'clickMult', bonus: 0.45, icon: '⚓', desc: 'Complete 6/6: +45% Clicker Tap Power' },
    { id: 'pelagic-sonar', name: 'Pelagic Sonar', stat: 'cpsMult', bonus: 0.50, icon: '📡', desc: 'Complete 6/6: +50% Passive Fleet CPS' },
    { id: 'kingfisher-aero', name: 'Kingfisher Aero', stat: 'birdBonus', bonus: 0.40, icon: '🐦', desc: 'Complete 6/6: +40% Bird Flyer Score & Graze' },
    { id: 'salmon-hydro', name: 'Salmon Hydro', stat: 'doodleBonus', bonus: 0.40, icon: '🚀', desc: 'Complete 6/6: +40% Doodle Climb & Spring Lift' },
    { id: 'tidal-alchemy', name: 'Tidal Alchemy', stat: 'marketBonus', bonus: 0.35, icon: '📈', desc: 'Complete 6/6: +35% Market Profit & Token Yield' },
    { id: 'abyssal-crown', name: 'Abyssal Crown', stat: 'bossDmg', bonus: 0.50, icon: '👑', desc: 'Complete 6/6: +50% Boss Damage & +25% All-Mode Output' }
  ];

  const RELIC_RARITIES = ['common', 'rare', 'epic', 'legendary', 'mythic'];
  const STAR_MULT = [0, 1.0, 1.5, 2.2, 3.1, 4.5];
  const STAR_SHARD_COST = [0, 0, 2, 4, 7, 12];

  const RELIC_NAMES = {
    'harbor-brass': ['Salt-Tarnished Cleat', 'Copper Bell Clapper', 'Admiral Compass Rose', 'Gilded Gaff Hook', 'Sextant of the Reach', 'Crown Anchor Medallion'],
    'pelagic-sonar': ['Quartz Depth Transducer', 'Thermocline Prism', 'Tide Table Astrolabe', 'Acoustic Echo Core', 'Deep-Trench Hydrophone', 'Abyssal Beacon Array'],
    'kingfisher-aero': ['Azure Crest Feather', 'Pier Wind-Vane', 'Beacon Lens Shard', 'Slipstream Pinion', 'Storm-Eye Winglet', 'Aurora Talon'],
    'salmon-hydro': ['Cedar Drift Carving', 'River Quartz Pebble', 'Geyser Mist Vial', 'Glacier Fin Crest', 'Sturgeon Scute Plate', 'Sky-River Crown Scale'],
    'tidal-alchemy': ['Silver Baitfish Coin', 'Diesel Ledger Seal', 'Fluoro Polymer Bead', 'Harbor Exchange Stamp', 'Ice-Hold Manifest', 'Golden Charter Signet'],
    'abyssal-crown': ['Old Ironsides Scute', 'Midnight Bill Tip', 'Coral Crusher Tooth', 'Mangrove Ghost Scale', 'Copperback Chrome Fin', 'Singularity Pearl']
  };

  const RELIC_CATALOG = [];
  for (const set of RELIC_SETS) {
    const names = RELIC_NAMES[set.id];
    for (let i = 0; i < 6; i++) {
      const rarity = i < 2 ? 'common' : i === 2 ? 'rare' : i === 3 ? 'epic' : i === 4 ? 'legendary' : 'mythic';
      RELIC_CATALOG.push({
        id: `${set.id}-${i + 1}`,
        setId: set.id,
        setName: set.name,
        name: names[i],
        icon: set.icon,
        rarity,
        stat: set.stat,
        baseValue: Number((0.04 + i * 0.025).toFixed(3))
      });
    }
  }

  function openRelicCrate(endgame, rarity = 'common', rng = Math.random) {
    const count = (endgame.crates && endgame.crates[rarity]) || 0;
    if (count <= 0) return { ok: false, endgame };

    // Weight relic pool toward crate rarity & above
    const rIdx = Math.max(0, RELIC_RARITIES.indexOf(rarity));
    const roll = rng();
    const targetIdx = clamp(rIdx + (roll > 0.86 ? 1 : roll < 0.25 && rIdx > 0 ? -1 : 0), 0, 4);
    const targetRarity = RELIC_RARITIES[targetIdx];
    const candidates = RELIC_CATALOG.filter(r => r.rarity === targetRarity);
    const picked = candidates[Math.floor(rng() * candidates.length)] || RELIC_CATALOG[0];

    const existing = endgame.relics[picked.id];
    const isNew = !existing;
    const shardGain = isNew ? 1 : (targetIdx + 1) * 2;
    const nextRelics = {
      ...endgame.relics,
      [picked.id]: existing ? { ...existing, copies: existing.copies + 1 } : { stars: 1, copies: 1 }
    };
    const nextEndgame = {
      ...endgame,
      crates: { ...endgame.crates, [rarity]: count - 1 },
      relics: nextRelics,
      relicShards: (endgame.relicShards || 0) + shardGain,
      cratesOpened: (endgame.cratesOpened || 0) + 1
    };
    return { ok: true, relic: picked, isNew, shardGain, endgame: nextEndgame };
  }

  function upgradeRelicStar(endgame, relicId) {
    const entry = endgame.relics && endgame.relics[relicId];
    if (!entry || entry.stars >= 5) return { ok: false, endgame };
    const nextStar = entry.stars + 1;
    const cost = STAR_SHARD_COST[nextStar];
    if ((endgame.relicShards || 0) < cost) return { ok: false, endgame };
    return {
      ok: true,
      newStars: nextStar,
      cost,
      endgame: {
        ...endgame,
        relicShards: endgame.relicShards - cost,
        relics: { ...endgame.relics, [relicId]: { ...entry, stars: nextStar } }
      }
    };
  }

  function computeRelicBonuses(endgame) {
    const out = { clickMult: 1, cpsMult: 1, birdBonus: 1, doodleBonus: 1, marketBonus: 1, bossDmg: 1, discovered: 0, completedSets: [] };
    const relics = (endgame && endgame.relics) || {};
    const setCounts = {};
    for (const def of RELIC_CATALOG) {
      const owned = relics[def.id];
      if (!owned || owned.stars < 1) continue;
      out.discovered++;
      setCounts[def.setId] = (setCounts[def.setId] || 0) + 1;
      const val = def.baseValue * (STAR_MULT[clamp(owned.stars, 1, 5)] || 1);
      out[def.stat] += val;
    }
    for (const set of RELIC_SETS) {
      if ((setCounts[set.id] || 0) >= 6) {
        out.completedSets.push(set.id);
        out[set.stat] += set.bonus;
        if (set.id === 'abyssal-crown') {
          out.clickMult += 0.25;
          out.cpsMult += 0.25;
          out.birdBonus += 0.25;
          out.doodleBonus += 0.25;
        }
      }
    }
    return out;
  }

  /* ============================================================================
   * 4. 4-ERA CLICKER ENDGAME: 6-ASSET MARKET + 3-SLOT EXPEDITIONS + SYNERGIES
   * ========================================================================== */

  const MARKET_ASSETS = [
    { id: 'BAIT', name: 'Baitfish', basePrice: 25, vol: 0.14, color: '#7ef0b8' },
    { id: 'DIES', name: 'Marine Diesel', basePrice: 65, vol: 0.11, color: '#ff9266' },
    { id: 'FLUO', name: 'Fluoro Resin', basePrice: 140, vol: 0.12, color: '#6cd8ff' },
    { id: 'SONR', name: 'Sonar Silicon', basePrice: 320, vol: 0.15, color: '#a78bfa' },
    { id: 'ICE', name: 'Offshore Ice', basePrice: 680, vol: 0.13, color: '#9be7ff' },
    { id: 'CHRT', name: 'Trophy Charter', basePrice: 1500, vol: 0.17, color: '#f3cf7a' }
  ];

  const EXPEDITION_TIERS = [
    { id: 'scout', name: 'Harbor Scout (1m)', durationSec: 60, crateRarity: 'common', tokens: 2, shards: 1 },
    { id: 'survey', name: 'Reef Deep Survey (5m)', durationSec: 300, crateRarity: 'rare', tokens: 5, shards: 2 },
    { id: 'apex', name: 'Abyssal Voyage (15m)', durationSec: 900, crateRarity: 'epic', tokens: 12, shards: 5 }
  ];

  const EMPIRE_ERAS = [
    { id: 1, name: 'Era I · Dockside Pier', minLifetime: 0, minBuildings: 0, mult: 1.0, badge: '⚓' },
    { id: 2, name: 'Era II · Industrial Fleet', minLifetime: 50000, minBuildings: 40, mult: 1.5, badge: '🚢' },
    { id: 3, name: 'Era III · Pelagic Network', minLifetime: 2000000, minBuildings: 120, mult: 2.5, badge: '🌐' },
    { id: 4, name: 'Era IV · Oceanic Singularity', minLifetime: 100000000, minBuildings: 260, mult: 5.0, badge: '🌌' }
  ];

  function createInitialMarket() {
    const assets = {};
    for (const a of MARKET_ASSETS) {
      const hist = [];
      let p = a.basePrice;
      for (let i = 0; i < 20; i++) {
        p = Math.max(a.basePrice * 0.35, Number((p * (0.97 + ((i * 7) % 10) * 0.007)).toFixed(2)));
        hist.push(p);
      }
      assets[a.id] = { price: hist[hist.length - 1], owned: 0, avgCost: 0, regime: 'steady', history: hist };
    }
    return { assets, totalProfit: 0, tradesDone: 0 };
  }

  function tickMarket(market, rng = Math.random) {
    const nextAssets = {};
    for (const def of MARKET_ASSETS) {
      const cur = market.assets[def.id] || { price: def.basePrice, owned: 0, avgCost: 0, regime: 'steady', history: [def.basePrice] };
      let regime = cur.regime;
      if (rng() < 0.14) {
        const regimes = ['bull', 'dip', 'surge', 'crash', 'steady'];
        regime = regimes[Math.floor(rng() * regimes.length)];
      }
      const drift = regime === 'surge' ? 0.075 : regime === 'bull' ? 0.032 : regime === 'crash' ? -0.07 : regime === 'dip' ? -0.03 : 0;
      const meanPull = ((def.basePrice - cur.price) / def.basePrice) * 0.08;
      const shock = (rng() - 0.5) * def.vol * 1.4;
      const nextPrice = clamp(Number((cur.price * (1 + drift + meanPull + shock)).toFixed(2)), def.basePrice * 0.28, def.basePrice * 3.4);
      const history = [...cur.history.slice(-23), nextPrice];
      nextAssets[def.id] = { ...cur, price: nextPrice, regime, history };
    }
    return { ...market, assets: nextAssets };
  }

  function buyMarketAsset(market, assetId, qty, bankCoins) {
    const item = market.assets[assetId];
    if (!item || qty <= 0) return { ok: false, spent: 0, market };
    const cost = Math.ceil(item.price * qty);
    if (bankCoins < cost) return { ok: false, spent: 0, market };
    const newOwned = item.owned + qty;
    const avgCost = Number(((item.avgCost * item.owned + cost) / newOwned).toFixed(2));
    return {
      ok: true,
      spent: cost,
      market: {
        ...market,
        tradesDone: market.tradesDone + 1,
        assets: { ...market.assets, [assetId]: { ...item, owned: newOwned, avgCost } }
      }
    };
  }

  function sellMarketAsset(market, assetId, qty, profitBonusMult = 1) {
    const item = market.assets[assetId];
    if (!item || item.owned <= 0) return { ok: false, proceeds: 0, profit: 0, bonusTokens: 0, market };
    const sellQty = qty === 'all' ? item.owned : Math.min(item.owned, Math.floor(qty));
    if (sellQty <= 0) return { ok: false, proceeds: 0, profit: 0, bonusTokens: 0, market };
    const rawProceeds = Math.floor(item.price * sellQty);
    const basis = item.avgCost * sellQty;
    const rawProfit = rawProceeds - basis;
    const profit = rawProfit > 0 ? Math.floor(rawProfit * profitBonusMult) : Math.floor(rawProfit);
    const proceeds = Math.max(1, Math.floor(basis + profit));
    const bonusTokens = profit >= 250 ? Math.min(5, Math.floor(profit / 250)) : 0;
    const rem = item.owned - sellQty;
    return {
      ok: true,
      proceeds,
      profit,
      bonusTokens,
      market: {
        ...market,
        totalProfit: market.totalProfit + Math.max(0, profit),
        tradesDone: market.tradesDone + 1,
        assets: { ...market.assets, [assetId]: { ...item, owned: rem, avgCost: rem > 0 ? item.avgCost : 0 } }
      }
    };
  }

  function startExpedition(endgame, slotIndex, tierId, now = Date.now()) {
    if (slotIndex < 0 || slotIndex > 2) return { ok: false, endgame };
    const tier = EXPEDITION_TIERS.find(t => t.id === tierId);
    if (!tier) return { ok: false, endgame };
    const slots = (endgame.expeditions || [null, null, null]).slice(0, 3);
    if (slots[slotIndex]) return { ok: false, endgame };
    slots[slotIndex] = { tierId: tier.id, name: tier.name, startedAt: now, endsAt: now + tier.durationSec * 1000, crateRarity: tier.crateRarity, tokens: tier.tokens, shards: tier.shards };
    return { ok: true, endgame: { ...endgame, expeditions: slots } };
  }

  function claimExpedition(endgame, slotIndex, now = Date.now(), rng = Math.random) {
    const slots = (endgame.expeditions || [null, null, null]).slice(0, 3);
    const exp = slots[slotIndex];
    if (!exp || now < exp.endsAt) return { ok: false, endgame };
    slots[slotIndex] = null;
    // Chance to upgrade crate rarity by +1 tier on 15m apex voyages!
    let crateRarity = exp.crateRarity;
    if (exp.tierId === 'apex' && rng() < 0.35) crateRarity = rng() < 0.25 ? 'mythic' : 'legendary';
    const nextEndgame = {
      ...endgame,
      expeditions: slots,
      crates: { ...endgame.crates, [crateRarity]: (endgame.crates[crateRarity] || 0) + 1 },
      relicShards: (endgame.relicShards || 0) + exp.shards,
      expeditionsClaimed: (endgame.expeditionsClaimed || 0) + 1
    };
    return { ok: true, crateRarity, tokens: exp.tokens, shards: exp.shards, endgame: nextEndgame };
  }

  function computeEraAndSynergies(tiersMap, lifetimeCoins) {
    const counts = Object.values(tiersMap || {});
    const totalBuildings = counts.reduce((a, b) => a + (Number(b) || 0), 0);
    let era = EMPIRE_ERAS[0];
    for (const e of EMPIRE_ERAS) {
      if (lifetimeCoins >= e.minLifetime || totalBuildings >= e.minBuildings) era = e;
    }
    let milestone25 = 0, milestone50 = 0, milestone100 = 0;
    for (const c of counts) {
      if (c >= 25) milestone25++;
      if (c >= 50) milestone50++;
      if (c >= 100) milestone100++;
    }
    const synergyMult = Number((1 + milestone25 * 0.25 + milestone50 * 0.6 + milestone100 * 1.5).toFixed(2));
    return { era, totalBuildings, milestone25, milestone50, milestone100, synergyMult, totalMult: Number((era.mult * synergyMult).toFixed(2)) };
  }

  /* ============================================================================
   * 5. INFINITE ROLLING 3-QUEST MISSION BOARD + 50-TIER FREE MASTERY PASS
   * ========================================================================== */

  const QUEST_TEMPLATES = [
    { kind: 'bird_gates', label: n => `Clear ${n} Bird Flyer gates`, base: 8, step: 4, xp: 60, tokens: 2, crate: 'common' },
    { kind: 'graze_hits', label: n => `Land ${n} Near-Miss GRAZE! dodges`, base: 3, step: 2, xp: 75, tokens: 3, crate: 'rare' },
    { kind: 'doodle_m', label: n => `Climb ${n}m in Salmon Ladder Leap`, base: 600, step: 400, xp: 65, tokens: 2, crate: 'common' },
    { kind: 'boss_kill', label: n => `Defeat ${n} Active Canvas Boss${n > 1 ? 'es' : ''}`, base: 1, step: 1, xp: 120, tokens: 4, crate: 'epic' },
    { kind: 'chest_taps', label: n => `Tap Golden Tackle Chest ${n} times`, base: 35, step: 25, xp: 50, tokens: 2, crate: 'common' },
    { kind: 'market_profit', label: n => `Earn ${n} Market Profit coins`, base: 200, step: 150, xp: 85, tokens: 3, crate: 'rare' },
    { kind: 'open_crates', label: n => `Crack ${n} Relic Crate${n > 1 ? 's' : ''} in Forge`, base: 1, step: 1, xp: 70, tokens: 2, crate: 'common' },
    { kind: 'expeditions', label: n => `Claim ${n} Companion Expedition${n > 1 ? 's' : ''}`, base: 1, step: 1, xp: 90, tokens: 3, crate: 'rare' }
  ];

  const PASS_TITLES = [
    { tier: 1, title: 'Harbor Deckhand', trail: 'Seafoam Sparks' },
    { tier: 10, title: 'Kingfisher Ace', trail: 'Gilded Wake' },
    { tier: 20, title: 'Relic Curator', trail: 'Emerald Sonar' },
    { tier: 30, title: 'Leviathan Slayer', trail: 'Crimson Breaker' },
    { tier: 40, title: 'Pelagic Baron', trail: 'Aurora Ribbon' },
    { tier: 50, title: 'Singularity Captain', trail: 'Prismatic Singularity' }
  ];

  const MASTERY_PASS_TIERS = Array.from({ length: 50 }, (_, idx) => {
    const tier = idx + 1;
    const xpRequired = tier * 100 + Math.floor(tier * tier * 8);
    const titleUnlock = PASS_TITLES.find(t => t.tier === tier) || null;
    const crate = tier === 50 ? 'mythic' : tier % 10 === 0 ? 'legendary' : tier % 5 === 0 ? 'epic' : tier % 2 === 0 ? 'rare' : 'common';
    return {
      tier,
      xpRequired,
      tokens: 2 + Math.floor(tier / 5),
      crate,
      permBonusPct: 4, // +4% permanent global output per tier (up to +200% at Lv. 50!)
      title: titleUnlock ? titleUnlock.title : null,
      trail: titleUnlock ? titleUnlock.trail : null
    };
  });

  function dealQuest(seq, existingKinds = [], rng = Math.random) {
    const pool = QUEST_TEMPLATES.filter(t => !existingKinds.includes(t.kind));
    const tpl = (pool.length ? pool : QUEST_TEMPLATES)[Math.floor(rng() * (pool.length || QUEST_TEMPLATES.length))];
    const scale = Math.floor(seq / 4);
    const target = tpl.base + tpl.step * scale;
    return {
      id: 'q-' + seq + '-' + tpl.kind,
      kind: tpl.kind,
      title: tpl.label(target),
      target,
      progress: 0,
      xp: tpl.xp + scale * 15,
      tokens: tpl.tokens + Math.floor(scale / 2),
      crate: scale >= 4 && tpl.crate === 'common' ? 'rare' : tpl.crate
    };
  }

  function createInitialEndgame(now = Date.now()) {
    const quests = [];
    for (let i = 0; i < 3; i++) quests.push(dealQuest(i + 1, quests.map(q => q.kind), () => (i * 0.27 + 0.1) % 1));
    return {
      v: 3,
      selectedWorld: 1,
      selectedAscension: 0,
      worldStars: { 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 9: 0, 10: 0 },
      highestAscensionCleared: 0,
      bossesDefeated: 0,
      crates: { common: 2, rare: 1, epic: 0, legendary: 0, mythic: 0 }, // starter welcome crates!
      relics: {},
      relicShards: 0,
      cratesOpened: 0,
      market: createInitialMarket(),
      expeditions: [null, null, null],
      expeditionsClaimed: 0,
      quests,
      questSeq: 4,
      questsCompleted: 0,
      passXp: 0,
      passLevel: 1,
      claimedPassTiers: [],
      lastUpdatedAt: now
    };
  }

  function restoreEndgame(raw, now = Date.now()) {
    const base = createInitialEndgame(now);
    if (!raw || typeof raw !== 'object') return base;
    const int = (v, fb = 0, max = 1e9) => (typeof v === 'number' && Number.isFinite(v) && v >= 0 ? Math.min(max, Math.floor(v)) : fb);
    const worldStars = { ...base.worldStars };
    if (raw.worldStars && typeof raw.worldStars === 'object') {
      for (const w of CAMPAIGN_WORLDS) worldStars[w.id] = clamp(int(raw.worldStars[w.id], 0, 3), 0, 3);
    }
    const crates = { ...base.crates };
    if (raw.crates && typeof raw.crates === 'object') {
      for (const r of RELIC_RARITIES) crates[r] = int(raw.crates[r], 0, 9999);
    }
    const relics = {};
    if (raw.relics && typeof raw.relics === 'object') {
      for (const def of RELIC_CATALOG) {
        const e = raw.relics[def.id];
        if (e && typeof e === 'object' && int(e.stars, 0, 5) >= 1) {
          relics[def.id] = { stars: clamp(int(e.stars, 1, 5), 1, 5), copies: Math.max(1, int(e.copies, 1, 9999)) };
        }
      }
    }
    const market = createInitialMarket();
    if (raw.market && typeof raw.market === 'object' && raw.market.assets) {
      market.totalProfit = int(raw.market.totalProfit, 0, 1e15);
      market.tradesDone = int(raw.market.tradesDone, 0);
      for (const a of MARKET_ASSETS) {
        const s = raw.market.assets[a.id];
        if (s && typeof s.price === 'number' && Number.isFinite(s.price) && s.price > 0) {
          market.assets[a.id] = {
            price: clamp(s.price, a.basePrice * 0.25, a.basePrice * 4),
            owned: int(s.owned, 0, 1e9),
            avgCost: typeof s.avgCost === 'number' && Number.isFinite(s.avgCost) && s.avgCost >= 0 ? s.avgCost : 0,
            regime: typeof s.regime === 'string' ? s.regime : 'steady',
            history: Array.isArray(s.history) && s.history.length ? s.history.slice(-24).map(Number).filter(Number.isFinite) : market.assets[a.id].history
          };
        }
      }
    }
    const expeditions = Array.isArray(raw.expeditions)
      ? [0, 1, 2].map(i => (raw.expeditions[i] && typeof raw.expeditions[i].endsAt === 'number' ? raw.expeditions[i] : null))
      : [null, null, null];
    const quests = Array.isArray(raw.quests) && raw.quests.length === 3 ? raw.quests : base.quests;
    const passXp = int(raw.passXp, 0, 1e9);
    let passLevel = 1;
    for (const t of MASTERY_PASS_TIERS) if (passXp >= t.xpRequired) passLevel = t.tier;
    const claimedPassTiers = Array.isArray(raw.claimedPassTiers)
      ? [...new Set(raw.claimedPassTiers.filter(n => Number.isInteger(n) && n >= 1 && n <= 50))]
      : [];

    return {
      ...base,
      selectedWorld: clamp(int(raw.selectedWorld, 1, 10), 1, 10),
      selectedAscension: clamp(int(raw.selectedAscension, 0, 10), 0, 10),
      worldStars,
      highestAscensionCleared: clamp(int(raw.highestAscensionCleared, 0, 10), 0, 10),
      bossesDefeated: int(raw.bossesDefeated, 0),
      crates,
      relics,
      relicShards: int(raw.relicShards, 0),
      cratesOpened: int(raw.cratesOpened, 0),
      market,
      expeditions,
      expeditionsClaimed: int(raw.expeditionsClaimed, 0),
      quests,
      questSeq: Math.max(4, int(raw.questSeq, 4)),
      questsCompleted: int(raw.questsCompleted, 0),
      passXp,
      passLevel,
      claimedPassTiers,
      lastUpdatedAt: now
    };
  }

  function recordQuestProgress(endgame, kind, delta) {
    if (!delta || delta <= 0) return endgame;
    let changed = false;
    const quests = (endgame.quests || []).map(q => {
      if (q.kind !== kind || q.progress >= q.target) return q;
      changed = true;
      return { ...q, progress: Math.min(q.target, q.progress + delta) };
    });
    return changed ? { ...endgame, quests } : endgame;
  }

  function computePassLevel(xp) {
    let lv = 1;
    for (const t of MASTERY_PASS_TIERS) if (xp >= t.xpRequired) lv = t.tier;
    return lv;
  }

  function claimQuest(endgame, questId, rng = Math.random) {
    const idx = (endgame.quests || []).findIndex(q => q.id === questId);
    if (idx < 0) return { ok: false, endgame };
    const q = endgame.quests[idx];
    if (q.progress < q.target) return { ok: false, endgame };

    const nextXp = (endgame.passXp || 0) + q.xp;
    const nextLv = computePassLevel(nextXp);
    const otherKinds = endgame.quests.filter((_, i) => i !== idx).map(x => x.kind);
    const replacement = dealQuest(endgame.questSeq, otherKinds, rng);
    const nextQuests = endgame.quests.slice();
    nextQuests[idx] = replacement;

    return {
      ok: true,
      reward: { xp: q.xp, tokens: q.tokens, crate: q.crate },
      endgame: {
        ...endgame,
        quests: nextQuests,
        questSeq: endgame.questSeq + 1,
        questsCompleted: (endgame.questsCompleted || 0) + 1,
        passXp: nextXp,
        passLevel: nextLv,
        crates: { ...endgame.crates, [q.crate]: ((endgame.crates && endgame.crates[q.crate]) || 0) + 1 }
      }
    };
  }

  function claimPassTier(endgame, tierNum) {
    const def = MASTERY_PASS_TIERS.find(t => t.tier === tierNum);
    if (!def) return { ok: false, endgame };
    if (endgame.passLevel < tierNum || endgame.claimedPassTiers.includes(tierNum)) return { ok: false, endgame };
    return {
      ok: true,
      reward: def,
      endgame: {
        ...endgame,
        claimedPassTiers: [...endgame.claimedPassTiers, tierNum],
        crates: { ...endgame.crates, [def.crate]: ((endgame.crates && endgame.crates[def.crate]) || 0) + 1 }
      }
    };
  }

  function computePassBonuses(endgame) {
    const claimed = (endgame && endgame.claimedPassTiers) || [];
    const globalMult = Number((1 + claimed.length * 0.04).toFixed(2));
    let title = PASS_TITLES[0].title, trail = PASS_TITLES[0].trail;
    for (const p of PASS_TITLES) if ((endgame && endgame.passLevel >= p.tier)) { title = p.title; trail = p.trail; }
    return { globalMult, title, trail, claimedCount: claimed.length };
  }

  function recordCampaignResult(endgame, worldId, ascensionLv, mode, metric, bossKills = 0) {
    const earnedStars = evaluateWorldStars(worldId, mode, metric);
    const prevStars = (endgame.worldStars && endgame.worldStars[worldId]) || 0;
    const nextWorldStars = { ...endgame.worldStars, [worldId]: Math.max(prevStars, earnedStars) };
    let highestAsc = endgame.highestAscensionCleared || 0;
    if (worldId === 10 && ascensionLv > 0 && earnedStars >= 1) highestAsc = Math.max(highestAsc, ascensionLv);
    const passXpGain = Math.floor(earnedStars * 30 + bossKills * 55 + (mode === 'bird' ? metric * 2 : metric * 0.03));
    const nextXp = (endgame.passXp || 0) + passXpGain;
    return {
      earnedStars,
      newStars: Math.max(0, earnedStars - prevStars),
      passXpGain,
      endgame: {
        ...endgame,
        worldStars: nextWorldStars,
        highestAscensionCleared: highestAsc,
        bossesDefeated: (endgame.bossesDefeated || 0) + bossKills,
        passXp: nextXp,
        passLevel: computePassLevel(nextXp)
      }
    };
  }

  function buildSparklineSvg(history, strokeColor = '#7ef0b8') {
    const pts = Array.isArray(history) && history.length > 1 ? history : [1, 1];
    const min = Math.min(...pts), max = Math.max(...pts), span = Math.max(0.01, max - min);
    const poly = pts.map((v, i) => `${((i / (pts.length - 1)) * 116 + 2).toFixed(1)},${(28 - ((v - min) / span) * 24).toFixed(1)}`).join(' ');
    return `<svg viewBox="0 0 120 32" width="120" height="32" aria-hidden="true"><polyline fill="none" stroke="${strokeColor}" stroke-width="2" points="${poly}"/></svg>`;
  }

  /* ============================================================================
   * 6. CANVAS BOSS RENDERER & ENDGAME 3.0 HTML PANEL RENDERERS
   * ========================================================================== */

  const escH = x => String(x).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  function drawCanvasBoss(g, boss, w, h, cameraY = 0) {
    if (!boss || boss.defeated) return;
    const bx = boss.x;
    const by = boss.mode === 'doodle' ? h - (boss.y - cameraY) : boss.y;
    // Telegraphed attack beam
    if (boss.telegraphSec > 0) {
      g.save();
      g.strokeStyle = `rgba(239,68,68,${0.45 + 0.4 * Math.sin(boss.telegraphSec * 24)})`;
      g.lineWidth = 4;
      g.setLineDash([8, 6]);
      g.beginPath();
      g.moveTo(bx, by);
      if (boss.mode === 'bird') g.lineTo(0, boss.telegraphTargetY);
      else g.lineTo(bx, h);
      g.stroke();
      g.restore();
    }
    // Boss projectiles
    for (const pr of boss.projectiles || []) {
      const py = boss.mode === 'doodle' ? h - (pr.y - cameraY) : pr.y;
      g.fillStyle = '#ef4444';
      g.strokeStyle = '#fde047';
      g.lineWidth = 2;
      g.beginPath();
      g.arc(pr.x, py, pr.r, 0, Math.PI * 2);
      g.fill();
      g.stroke();
    }
    // Boss body + phase halo + weak point core
    g.save();
    g.translate(bx, by);
    const col = boss.hitFlash > 0 ? '#ffffff' : boss.phase === 3 ? '#dc2626' : boss.phase === 2 ? '#ea580c' : '#7c3aed';
    g.fillStyle = col;
    g.strokeStyle = '#ffd678';
    g.lineWidth = 3;
    g.beginPath();
    g.arc(0, 0, boss.r, 0, Math.PI * 2);
    g.fill();
    g.stroke();
    g.fillStyle = '#fef08a';
    g.beginPath();
    g.arc(-8, 0, 9, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = '#1b1406';
    g.font = '800 18px sans-serif';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText('👹', 2, 1);
    g.restore();

    // Multi-Phase Boss HP Bar at top of canvas
    const barW = Math.min(340, w - 40), barX = (w - barW) * 0.5, barY = 48;
    const pct = Math.max(0, boss.hp / Math.max(1, boss.maxHp));
    g.fillStyle = 'rgba(10,16,24,0.88)';
    g.fillRect(barX - 4, barY - 4, barW + 8, 28);
    g.strokeStyle = '#ef4444';
    g.lineWidth = 1.5;
    g.strokeRect(barX - 4, barY - 4, barW + 8, 28);
    g.fillStyle = boss.phase === 3 ? '#ef4444' : boss.phase === 2 ? '#f97316' : '#a855f7';
    g.fillRect(barX, barY + 10, barW * pct, 10);
    g.fillStyle = '#fef08a';
    g.font = '800 10.5px monospace';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    const phTxt = boss.phase === 3 ? 'P3 OVERDRIVE' : boss.phase === 2 ? 'P2 ENRAGED' : 'P1 GUARDIAN';
    g.fillText(`👹 ${boss.name} · ${phTxt} · ${Math.ceil(boss.hp)}/${boss.maxHp} HP`, w * 0.5, barY + 4);
  }

  function renderPinnedQuestStrip(endgame, expanded = false) {
    const passBon = computePassBonuses(endgame);
    const totalStars = getTotalCampaignStars(endgame);
    const world = getWorldDef(endgame.selectedWorld);
    const unclaimedTiers = MASTERY_PASS_TIERS.filter(t => endgame.passLevel >= t.tier && !endgame.claimedPassTiers.includes(t.tier)).length;
    const readyQuests = (endgame.quests || []).filter(q => q.progress >= q.target).length;
    const totalCrates = Object.values(endgame.crates || {}).reduce((a, b) => a + b, 0);
    const qHtml = (endgame.quests || []).map(q => {
      const done = q.progress >= q.target;
      const pct = Math.min(100, Math.round((q.progress / Math.max(1, q.target)) * 100));
      return `<div class="ca-qcard ${done ? 'done' : ''}">
        <div class="ca-qtop"><b>${escH(q.title)}</b><span>${q.progress}/${q.target}</span></div>
        <div class="ca-qbar"><u style="width:${pct}%"></u></div>
        <div class="ca-qfoot"><span>+${q.xp}XP · +${q.tokens}🪙 · ${q.crate} crate</span>${done ? `<button type="button" class="ca-qclaim" data-eg-claim-quest="${escH(q.id)}">Claim ✓</button>` : ''}</div>
      </div>`;
    }).join('');
    return `<div class="ca-eg-pinned ${expanded ? 'open' : ''}">
      <div class="ca-eg-meta">
        <button type="button" class="ca-mini-btn ca-qtoggle" data-eg-toggle-quests aria-expanded="${expanded}">🎯 Quests${readyQuests ? ` (${readyQuests}✓)` : ''} · Lv.${endgame.passLevel}/50 ${expanded ? '▴' : '▾'}</button>
        <div class="ca-eg-jumps">
          <button type="button" class="ca-mini-btn" data-eg-open="worlds">🗺️ W${world.id} ★${totalStars}</button>
          <button type="button" class="ca-mini-btn" data-eg-open="relics">🏛️ ${Object.keys(endgame.relics || {}).length}/36 (${totalCrates})</button>
          <button type="button" class="ca-mini-btn" data-eg-open="market">📈 Market</button>
          <button type="button" class="ca-mini-btn" data-eg-open="pass">🎯 Pass${unclaimedTiers ? ` (${unclaimedTiers}!)` : ''}</button>
          <button type="button" class="ca-mini-btn" data-ca-full>⛶ Full</button>
        </div>
      </div>
      <div class="ca-qdrawer" ${expanded ? '' : 'hidden'}>
        <div class="ca-qsub">🎖️ <b>${escH(passBon.title)}</b> (+${Math.round((passBon.globalMult - 1) * 100)}%) · 🗺️ ${escH(world.name)}${endgame.selectedAscension > 0 ? ` · 🔥 A${endgame.selectedAscension}` : ''}</div>
        <div class="ca-qgrid">${qHtml}</div>
      </div>
    </div>`;
  }

  function renderDraftOverlay(draft, runPerks, goldenTokens) {
    if (!draft) return '';
    const cards = draft.choices.map((p, i) => {
      const cur = (runPerks.ranks && runPerks.ranks[p.id]) || 0;
      const syn = GOD_SYNERGIES.find(s => s.pair.includes(p.id));
      const partnerId = syn ? syn.pair.find(x => x !== p.id) : null;
      const partnerMax = partnerId && (runPerks.ranks[partnerId] || 0) >= 2 && cur + 1 >= p.maxLv;
      return `<button type="button" class="ca-draft-card ${partnerMax ? 'evolve' : ''}" data-eg-pick-perk="${escH(p.id)}">
        <span class="ca-draft-key">[${i + 1}]</span>
        <div class="ca-draft-ico">${p.icon}</div>
        <b>${escH(p.name)}</b>
        <em>Rank ${cur} → ${cur + 1}/${p.maxLv}</em>
        <p>${escH(p.desc)}</p>
        ${partnerMax && syn ? `<span class="ca-draft-ev">⚡ EVOLVES ${escH(syn.name)}!</span>` : ''}
      </button>`;
    }).join('');
    const evolvedHtml = (runPerks.evolved || []).length
      ? `<p class="ca-draft-syns">Active God-Synergies: ${runPerks.evolved.map(id => { const s = GOD_SYNERGIES.find(x => x.id === id); return s ? s.icon + ' ' + s.name : ''; }).join(' · ')}</p>`
      : '';
    return `<div class="ca-draft-overlay" role="dialog" aria-label="Roguelike Synergy Perk Draft">
      <div class="ca-draft-box">
        <h3>⚡ ROGUELIKE SYNERGY DRAFT — PICK 1 OF 3</h3>
        <p>Milestone reached! Stack 18 Perks &amp; max paired perks to evolve 6 Secret God-Synergies.</p>
        ${evolvedHtml}
        <div class="ca-draft-grid">${cards}</div>
        <div class="ca-draft-foot">
          <button type="button" class="ca-mini-btn" data-eg-reroll-draft ${goldenTokens < 1 ? 'disabled' : ''}>🎲 Reroll Draft (1 🪙 Token · Have ${goldenTokens})</button>
        </div>
      </div>
    </div>`;
  }

  function renderWorldMapPanel(endgame) {
    const totalStars = getTotalCampaignStars(endgame);
    const maxAsc = getMaxUnlockedAscension(endgame);
    const worldsHtml = CAMPAIGN_WORLDS.map(w => {
      const unlocked = isWorldUnlocked(endgame, w.id);
      const stars = (endgame.worldStars && endgame.worldStars[w.id]) || 0;
      const sel = endgame.selectedWorld === w.id;
      return `<div class="ca-world-card ${sel ? 'sel' : ''} ${unlocked ? '' : 'locked'}">
        <div class="ca-world-head" style="background:linear-gradient(135deg,${w.biomeSky[0]},${w.biomeSky[1]})">
          <b>${escH(w.name)}</b>
          <span>${'★'.repeat(stars)}${'☆'.repeat(3 - stars)}</span>
        </div>
        <p class="ca-world-mod">${escH(w.mod)} · 👹 ${escH(w.bossName)}</p>
        <small>Bird ★: ${w.birdStars.join('/')}g · Doodle ★: ${w.doodleStars.join('/')}m · ${w.rewardMult}x Loot</small>
        <button type="button" data-eg-world="${w.id}" ${unlocked && !sel ? '' : 'disabled'}>${sel ? 'Active World ✓' : unlocked ? 'Select World' : 'Clear Prev World 1★'}</button>
      </div>`;
    }).join('');
    const ascBtns = Array.from({ length: 11 }, (_, a) => {
      const open = a === 0 || a <= maxAsc;
      return `<button type="button" class="ca-mini-btn ${endgame.selectedAscension === a ? 'active' : ''}" data-eg-asc="${a}" ${open ? '' : 'disabled'}>${a === 0 ? 'Normal' : 'A' + a}</button>`;
    }).join('');
    return `<div class="ca-sub-header"><div><h3>🗺️ 10-World Campaign Map (★ ${totalStars}/30 Mastery Stars)</h3><p>Active Multi-Phase Bosses spawn every 25 Bird Gates &amp; 2,000m Doodle Climb! Defeated: <b>${endgame.bossesDefeated}</b>.</p></div></div>
      <div class="ca-asc-bar"><span>🔥 Nightmare Ascension (unlocks after W10 1★):</span><div class="ca-asc-btns">${ascBtns}</div></div>
      <div class="ca-world-grid">${worldsHtml}</div>`;
  }

  function renderRelicCodexPanel(endgame) {
    const bon = computeRelicBonuses(endgame);
    const crateBtns = RELIC_RARITIES.map(r => {
      const n = (endgame.crates && endgame.crates[r]) || 0;
      return `<button type="button" class="ca-crate-btn ca-r-${r}" data-eg-open-crate="${r}" ${n > 0 ? '' : 'disabled'}>📦 Crack ${r.toUpperCase()} (${n})</button>`;
    }).join('');
    const setsHtml = RELIC_SETS.map(set => {
      const items = RELIC_CATALOG.filter(r => r.setId === set.id);
      const ownedCount = items.filter(r => endgame.relics && endgame.relics[r.id]).length;
      const done = ownedCount >= 6;
      const cards = items.map(r => {
        const owned = endgame.relics && endgame.relics[r.id];
        const nextCost = owned && owned.stars < 5 ? STAR_SHARD_COST[owned.stars + 1] : 0;
        const canUp = owned && owned.stars < 5 && (endgame.relicShards || 0) >= nextCost;
        return `<div class="ca-relic ${owned ? 'got' : ''} ca-r-${r.rarity}">
          <span>${owned ? r.icon : '🔒'} <b>${escH(r.name)}</b></span>
          <small>${r.rarity.toUpperCase()} · ${owned ? '★'.repeat(owned.stars) + '☆'.repeat(5 - owned.stars) : 'Undiscovered'}</small>
          ${owned ? (owned.stars >= 5 ? '<em>MAX ★5</em>' : `<button type="button" data-eg-star="${escH(r.id)}" ${canUp ? '' : 'disabled'}>★ Up (${nextCost} shards)</button>`) : ''}
        </div>`;
      }).join('');
      return `<div class="ca-set-block ${done ? 'done' : ''}"><h4>${set.icon} ${escH(set.name)} (${ownedCount}/6) — <span>${escH(set.desc)}</span></h4><div class="ca-relic-grid">${cards}</div></div>`;
    }).join('');
    return `<div class="ca-sub-header"><div><h3>🏛️ 36-Relic Museum Codex (${bon.discovered}/36) &amp; Crate Forge</h3><p>Relic Shards: <b>💎 ${endgame.relicShards}</b> · Completed 6-Piece Sets: <b>${bon.completedSets.length}/6</b> · Boss DMG <b>${Math.round(bon.bossDmg * 100)}%</b> · Click <b>${Math.round(bon.clickMult * 100)}%</b> · CPS <b>${Math.round(bon.cpsMult * 100)}%</b></p></div></div>
      <div class="ca-crate-bar">${crateBtns}</div>
      ${setsHtml}`;
  }

  function renderMarketExpeditionsPanel(endgame, bankCoins, tiersMap, lifetimeCoins, now = Date.now()) {
    const eraInfo = computeEraAndSynergies(tiersMap, lifetimeCoins);
    const assetRows = MARKET_ASSETS.map(a => {
      const m = endgame.market.assets[a.id];
      const svg = buildSparklineSvg(m.history, a.color);
      const pnl = m.owned > 0 ? Math.round((m.price - m.avgCost) * m.owned) : 0;
      return `<div class="ca-mkt-card">
        <div class="ca-mkt-top"><b>${a.id} · ${escH(a.name)}</b><span class="ca-regime ca-reg-${m.regime}">${m.regime.toUpperCase()}</span></div>
        <div class="ca-mkt-mid"><strong style="color:${a.color}">${m.price.toFixed(1)}</strong>${svg}</div>
        <small>Held: ${m.owned} · Avg: ${m.avgCost.toFixed(1)} · P&amp;L: ${pnl >= 0 ? '+' : ''}${pnl}</small>
        <div class="ca-mkt-btns">
          <button type="button" data-eg-buy="${a.id}:1" ${bankCoins >= Math.ceil(m.price) ? '' : 'disabled'}>Buy 1</button>
          <button type="button" data-eg-buy="${a.id}:10" ${bankCoins >= Math.ceil(m.price * 10) ? '' : 'disabled'}>Buy 10</button>
          <button type="button" data-eg-sell="${a.id}" ${m.owned > 0 ? '' : 'disabled'}>Sell All</button>
        </div>
      </div>`;
    }).join('');
    const slotsHtml = [0, 1, 2].map(i => {
      const exp = endgame.expeditions[i];
      if (!exp) {
        return `<div class="ca-exp-slot"><b>Slot #${i + 1} · Ready</b><div class="ca-exp-btns">${EXPEDITION_TIERS.map(t => `<button type="button" data-eg-exp-start="${i}:${t.id}">${escH(t.name)}</button>`).join('')}</div></div>`;
      }
      const remSec = Math.max(0, Math.ceil((exp.endsAt - now) / 1000));
      const ready = remSec <= 0;
      return `<div class="ca-exp-slot ${ready ? 'ready' : ''}"><b>Slot #${i + 1} · ${escH(exp.name)}</b><span>${ready ? '🎉 Expedition Returned!' : `⏱️ ${Math.floor(remSec / 60)}m ${remSec % 60}s remaining`}</span>
        <button type="button" data-eg-exp-claim="${i}" ${ready ? '' : 'disabled'}>${ready ? `Claim ${exp.crateRarity.toUpperCase()} Crate + ${exp.tokens}🪙` : 'In Progress...'}</button></div>`;
    }).join('');
    return `<div class="ca-era-banner"><span>${eraInfo.era.badge} <b>${escH(eraInfo.era.name)}</b> (${eraInfo.era.mult}x)</span><span>Cross-Building Synergies (25/50/100): <b>${eraInfo.milestone25}/${eraInfo.milestone50}/${eraInfo.milestone100}</b> (${eraInfo.synergyMult}x) → Total <b>${eraInfo.totalMult}x</b> CPS!</span></div>
      <h3 class="ca-skins-title">📈 Live 6-Asset Harbor Commodity Market (Profit: ${Math.floor(endgame.market.totalProfit)} · +1🪙 Token / 250 Profit)</h3>
      <div class="ca-mkt-grid">${assetRows}</div>
      <h3 class="ca-skins-title">🧭 3-Slot Timed Companion Expeditions (1m / 5m / 15m)</h3>
      <div class="ca-exp-grid">${slotsHtml}</div>`;
  }

  function renderMasteryPassPanel(endgame) {
    const bon = computePassBonuses(endgame);
    const nextTier = MASTERY_PASS_TIERS.find(t => t.tier === endgame.passLevel + 1);
    const rows = MASTERY_PASS_TIERS.map(t => {
      const unlocked = endgame.passLevel >= t.tier;
      const claimed = endgame.claimedPassTiers.includes(t.tier);
      return `<div class="ca-pass-cell ${claimed ? 'claimed' : unlocked ? 'ready' : ''}">
        <b>Lv.${t.tier}</b>
        <small>+${t.tokens}🪙 · ${t.crate}</small>
        ${t.title ? `<em>${escH(t.title)}</em>` : '<small>+4% All-Mode</small>'}
        <button type="button" data-eg-pass="${t.tier}" ${unlocked && !claimed ? '' : 'disabled'}>${claimed ? '✓' : unlocked ? 'Claim' : 'Locked'}</button>
      </div>`;
    }).join('');
    return `<div class="ca-sub-header"><div><h3>🎯 50-Tier Free Mastery Pass (Lv.${endgame.passLevel}/50 · ${endgame.passXp} XP)</h3><p>Title: <b>${escH(bon.title)}</b> · Trail: <b>${escH(bon.trail)}</b> · Permanent All-Mode Bonus: <b>+${Math.round((bon.globalMult - 1) * 100)}%</b>${nextTier ? ` · Next Lv.${nextTier.tier} at ${nextTier.xpRequired} XP` : ' · MAX TIER!'}</p></div></div>
      <div class="ca-pass-grid">${rows}</div>`;
  }

  const api = {
    ENDGAME_STORAGE_KEY,
    ROGUELIKE_PERKS,
    GOD_SYNERGIES,
    CAMPAIGN_WORLDS,
    RELIC_SETS,
    RELIC_RARITIES,
    RELIC_CATALOG,
    STAR_MULT,
    STAR_SHARD_COST,
    MARKET_ASSETS,
    EXPEDITION_TIERS,
    EMPIRE_ERAS,
    QUEST_TEMPLATES,
    MASTERY_PASS_TIERS,
    createRunPerks,
    rollPerkDraft,
    applyPerkChoice,
    computePerkModifiers,
    getWorldDef,
    evaluateWorldStars,
    getTotalCampaignStars,
    isWorldUnlocked,
    getMaxUnlockedAscension,
    getAscensionModifiers,
    spawnCanvasBoss,
    damageCanvasBoss,
    stepCanvasBoss,
    openRelicCrate,
    upgradeRelicStar,
    computeRelicBonuses,
    createInitialMarket,
    tickMarket,
    buyMarketAsset,
    sellMarketAsset,
    startExpedition,
    claimExpedition,
    computeEraAndSynergies,
    dealQuest,
    createInitialEndgame,
    restoreEndgame,
    recordQuestProgress,
    computePassLevel,
    claimQuest,
    claimPassTier,
    computePassBonuses,
    recordCampaignResult,
    buildSparklineSvg,
    drawCanvasBoss,
    renderPinnedQuestStrip,
    renderDraftOverlay,
    renderWorldMapPanel,
    renderRelicCodexPanel,
    renderMarketExpeditionsPanel,
    renderMasteryPassPanel
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else scope.CastwardEndgame = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
