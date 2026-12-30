/* Castward Arcade 2.0: Kingfisher Plunge (Bird Flyer), Salmon Ladder Leap (Doodle Climber), Harbor Charter Clicker 2.0 + 12-Node Prestige Tree, 8 Skins & Cross-Game Meta-Shop. Zero external deps. */
(function (scope) {
  'use strict';

  const STORAGE_KEY = 'castward-arcade-v2';
  const SAVE_VERSION = 2;
  const TAU = Math.PI * 2;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  /* ============================================================================
   * 1. CATALOGS: BIOMES, POWER-UPS, PLATFORMS, FLEET TIERS, 12-NODE TREE, 8 SKINS
   * ========================================================================== */

  const BIRD_BIOMES = [
    { id: 'harbor', name: 'Dawn Harbor Pilings', minGate: 0, sky: ['#173642', '#e9b77c'], sea: '#13424d', pillar: '#6c4d35', accent: '#f3cf7a' },
    { id: 'lighthouse', name: 'Lighthouse Reef Fog', minGate: 10, sky: ['#132c3d', '#5c939e'], sea: '#0e3746', pillar: '#c94c38', accent: '#7ef0b8' },
    { id: 'breakers', name: 'Shark Alley Breakers', minGate: 20, sky: ['#1b1e3b', '#c66a4d'], sea: '#122645', pillar: '#3f5a73', accent: '#ff9266' },
    { id: 'aurora', name: 'Abyssal Aurora Trench', minGate: 30, sky: ['#091124', '#1d4b57'], sea: '#061524', pillar: '#2d6e78', accent: '#80ffdb' }
  ];

  const DOODLE_BIOMES = [
    { id: 'falls', name: 'Cedar Falls Basin', minM: 0, sky: ['#173936', '#4a7f76'], cliff: '#2d4d44', accent: '#7fd08e' },
    { id: 'canyon', name: 'Misty Canyon Rapids', minM: 1500, sky: ['#263147', '#6c8aa3'], cliff: '#43556d', accent: '#9be7ff' },
    { id: 'glacier', name: 'Alpine Glacier Spillway', minM: 4000, sky: ['#1c2d4a', '#a8d0e6'], cliff: '#5b7fa1', accent: '#f3cf7a' },
    { id: 'apex', name: 'Sky-River Stratosphere', minM: 8000, sky: ['#070b1a', '#1b2b59'], cliff: '#324885', accent: '#80ffdb' }
  ];

  const BIRD_POWERUPS = [
    { id: 'shield', name: 'Bubble Shield', icon: '🫧', color: '#6cd8ff', desc: 'Survive 1 crash with invulnerability' },
    { id: 'magnet', name: 'Lure Magnet', icon: '🧲', color: '#f3cf7a', desc: 'Pulls baitfish tokens & powerups' },
    { id: 'dash', name: 'Gale-Dash', icon: '⚡', color: '#ff8a4c', desc: 'Invincible smash through 5 gates' },
    { id: 'shrink', name: 'Mini-Shrink', icon: '✨', color: '#a8ff78', desc: 'Compact hitbox for tight gaps' }
  ];

  const PLATFORM_TYPES = [
    { id: 'solid', name: 'Mossy Rock', bounce: 1, color: '#5fa877' },
    { id: 'moving', name: 'Sliding Drift Log', bounce: 1, color: '#b57b42' },
    { id: 'cracking', name: 'Cracking Rotten Plank', bounce: 0, color: '#8a523c' },
    { id: 'cloud', name: '1-Bounce Mist Cloud', bounce: 1, color: '#e6f2f5' },
    { id: 'spring', name: 'Geyser Spring (2.6x)', bounce: 2.6, color: '#6cd8ff' },
    { id: 'propeller', name: 'Bubble Lift (+800m)', bounce: 1, liftM: 800, color: '#7ef0b8' },
    { id: 'jetpack', name: 'Sturgeon Hydro-Jet (+2,200m)', bounce: 1, liftM: 2200, color: '#ffb84a' }
  ];

  const FEVER_TIERS = [
    { id: 'base', label: 'CALM TIDE x1', mult: 1, minHeat: 0, color: '#5a8f7b' },
    { id: 'x2', label: 'RISING FLOOD x2', mult: 2, minHeat: 18, color: '#3ea89c' },
    { id: 'x5', label: 'BAITBALL x5', mult: 5, minHeat: 44, color: '#e3a63b' },
    { id: 'x15', label: 'BLITZ FEED x15', mult: 15, minHeat: 72, color: '#e86f34' },
    { id: 'x50', label: 'HARBOR FRENZY x50!', mult: 50, minHeat: 94, color: '#ef4444' }
  ];

  const FLEET_TIERS = [
    { id: 'bucket', name: 'Bait Bucket', baseCost: 15, baseCps: 0.5, note: 'Fresh minnows at the pier' },
    { id: 'crab-trap', name: 'Pier Crab Trap', baseCost: 110, baseCps: 2.6, note: 'Tidal pilings crustacean haul' },
    { id: 'skiff', name: 'Cast-Net Skiff', baseCost: 780, baseCps: 13, note: 'Shallow flats silver mullet net' },
    { id: 'drift-boat', name: 'Inshore Drift Boat', baseCost: 4800, baseCps: 56, note: 'Guided river & estuary charter' },
    { id: 'tuna-cruiser', name: 'Tuna Tower Cruiser', baseCost: 28000, baseCps: 240, note: 'Offshore pelagic spread' },
    { id: 'kelp-rig', name: 'Kelp Aquaculture Rig', baseCost: 165000, baseCps: 1050, note: 'Regenerative coastal kelp farm' },
    { id: 'longliner', name: 'Sustainable Longliner', baseCost: 980000, baseCps: 4900, note: 'Smart-sonar bluewater fleet' },
    { id: 'deep-fleet', name: 'Deep-Sea Fleet', baseCost: 5900000, baseCps: 24000, note: 'Multi-vessel canyon expedition' },
    { id: 'tidal-dock', name: 'Tidal Turbine Dockyard', baseCost: 36000000, baseCps: 122000, note: 'Clean hydro-powered marina hub' },
    { id: 'orbital-reef', name: 'Orbital Reef Hatchery', baseCost: 240000000, baseCps: 640000, note: 'Satellite-tracked global reef sanctuary' }
  ];

  // 12-Node Branching Captain Prestige Skill Tree (6 categories x 2 tiers)
  const PRESTIGE_TREE = [
    { id: 'brass-latch', name: 'Brass Chest Latch', branch: 'Click Power', cost: 1, requires: [], desc: '2x Tap Power on Golden Tackle Chest.' },
    { id: 'harbor-crits', name: 'Gaff Hook Crits', branch: 'Click Power', cost: 3, requires: ['brass-latch'], desc: '+12% Crit chance & Crits jump from 3x to 4x.' },
    { id: 'diesel-turbines', name: 'Twin-Screw Fleet', branch: 'Passive Rate', cost: 1, requires: [], desc: '+50% passive Harbor CPS across all 10 tiers.' },
    { id: 'global-charter', name: 'Admiral Charter Net', branch: 'Passive Rate', cost: 4, requires: ['diesel-turbines'], desc: '+100% passive CPS & +2% of CPS added per tap.' },
    { id: 'lucky-buoys', name: 'Golden Buoy Radar', branch: 'Golden Drops', cost: 2, requires: ['brass-latch'], desc: '+45% Golden Buoy spawn rate on canvas.' },
    { id: 'gilded-tide', name: 'Gilded Tide Surge', branch: 'Golden Drops', cost: 4, requires: ['lucky-buoys'], desc: '+50% Golden Buoy buff duration (45s / 20s).' },
    { id: 'barnacle-scraper', name: 'Hull Scraper Crew', branch: 'Parasite Yield', cost: 2, requires: ['diesel-turbines'], desc: 'Barnacles pop in 2 taps & pay 1.30x stored haul.' },
    { id: 'pearl-culture', name: 'Cultured Barnacle Pearls', branch: 'Parasite Yield', cost: 5, requires: ['barnacle-scraper'], desc: 'Barnacles pay 1.45x haul & +1 Golden Token every 5 pops.' },
    { id: 'night-watch', name: 'Harbor Night Watch', branch: 'Offline Cap', cost: 2, requires: ['diesel-turbines'], desc: 'Offline earnings cap rises from 12h to 24h at 80% rate.' },
    { id: 'autopilot-helm', name: 'Autopilot Helm', branch: 'Offline Cap', cost: 5, requires: ['night-watch'], desc: 'Offline earnings cap rises to 48h at 100% full CPS.' },
    { id: 'kingfisher-bonus', name: 'Arcade Token Bounty', branch: 'Cross-Arcade', cost: 2, requires: ['brass-latch'], desc: '+50% Golden Tokens from Bird & Doodle + stronger Rush.' },
    { id: 'arcade-apex', name: 'Tri-Arcade Mastery', branch: 'Cross-Arcade', cost: 6, requires: ['kingfisher-bonus', 'global-charter'], desc: '+3% Clicker CPS per Best Bird Gate & per 100m Doodle Best!' }
  ];

  // 8 Unlockable Hero Skins (applied to Clicker companion, Bird Flyer, and Doodle Climber!)
  const HERO_SKINS = [
    { id: 'kingfisher', name: 'Azure Kingfisher', cost: 0, primary: '#1e9ab0', secondary: '#e87f35', belly: '#f7f2e2', trail: '#6cd8ff', icon: '🐦' },
    { id: 'sockeye', name: 'Crimson Sockeye', cost: 5, primary: '#d9483b', secondary: '#2f6f5e', belly: '#ffd6c4', trail: '#ff7b54', icon: '🐟' },
    { id: 'pelican', name: 'Harbor Pelican', cost: 10, primary: '#f5ead2', secondary: '#dfa030', belly: '#ffffff', trail: '#f3cf7a', icon: '🦢' },
    { id: 'osprey', name: 'Storm Osprey', cost: 18, primary: '#394c5c', secondary: '#f0b84a', belly: '#eef4f7', trail: '#ffd678', icon: '🦅' },
    { id: 'albatross', name: 'Gale Albatross', cost: 28, primary: '#e6eff5', secondary: '#224870', belly: '#ffffff', trail: '#9be7ff', icon: '🕊️' },
    { id: 'marlin', name: 'Neon Marlin', cost: 40, primary: '#0ea5e9', secondary: '#38bdf8', belly: '#e0f2fe', trail: '#38bdf8', icon: '🗡️' },
    { id: 'sturgeon', name: 'Gilded Sturgeon', cost: 55, primary: '#c8962e', secondary: '#1f5e48', belly: '#fff4c2', trail: '#ffd678', icon: '👑' },
    { id: 'leviathan', name: 'Abyssal Aurora', cost: 75, primary: '#7c3aed', secondary: '#2dd4bf', belly: '#ede9fe', trail: '#80ffdb', icon: '✨' }
  ];

  // 5 Shared Golden Arcade Token Upgrades (usable across Bird, Doodle & Clicker!)
  const TOKEN_UPGRADES = [
    { id: 'shieldHearts', name: 'Starting Bubble Shields', icon: '🫧', baseCost: 4, maxLv: 3, desc: 'Start Bird & Doodle runs with +1 Bubble Shield per level.' },
    { id: 'magnetRadius', name: 'Lure Magnet Field', icon: '🧲', baseCost: 3, maxLv: 5, desc: '+35% token & power-up attraction radius in Bird & Doodle.' },
    { id: 'jetpackDuration', name: 'Hydro-Jet & Gale Boost', icon: '🚀', baseCost: 4, maxLv: 5, desc: '+20% Gale-Dash gates & Hydro-Jetpack climb boost per level.' },
    { id: 'springPower', name: 'Geyser Spring Coil', icon: '🌊', baseCost: 3, maxLv: 5, desc: '+12% Geyser Spring leap impulse & jump responsiveness.' },
    { id: 'grazeBonus', name: 'Razor Graze Mastery', icon: '⚡', baseCost: 4, maxLv: 5, desc: '+1x extra GRAZE bonus & +2px sweet-spot margin per level.' }
  ];

  /* ============================================================================
   * 2. STATE, META-PROGRESSION, PRESTIGE TREE, SAVE & ?rival= CODEC
   * ========================================================================== */

  function createInitialState(now = Date.now()) {
    const tiers = {};
    for (const t of FLEET_TIERS) tiers[t.id] = 0;
    const tokenUpgrades = {};
    for (const u of TOKEN_UPGRADES) tokenUpgrades[u.id] = 0;
    return {
      v: SAVE_VERSION,
      coins: 0,
      runCoins: 0,
      lifetimeCoins: 0,
      totalTaps: 0,
      critTaps: 0,
      feverHeat: 0,
      bestFever: 1,
      tiers,
      pearls: 0,
      spentPearls: 0,
      totalPrestiges: 0,
      prestigeNodes: [],
      goldenTokens: 0,
      totalTokensEarned: 0,
      tokenUpgrades,
      unlockedSkins: ['kingfisher'],
      equippedSkin: 'kingfisher',
      arcadeRush: { mult: 1, remainingSec: 0 },
      activeBuffs: [],
      goldenBuoys: [],
      buoysCaught: 0,
      barnacles: [],
      barnaclesPopped: 0,
      bestBirdGates: 0,
      bestBirdScore: 0,
      bestBirdGraze: 0,
      birdRuns: 0,
      bestDoodleHeight: 0,
      bestDoodleScore: 0,
      doodleRuns: 0,
      bestBlitzCoins: 0,
      rivalsBeaten: 0,
      lastSavedAt: Number.isFinite(now) ? now : Date.now()
    };
  }

  function restoreState(raw, now = Date.now()) {
    const base = createInitialState(now);
    if (!raw || typeof raw !== 'object') return base;
    const num = (v, fallback = 0, max = 1e18) => (typeof v === 'number' && Number.isFinite(v) && v >= 0 ? Math.min(max, v) : fallback);
    const int = (v, fallback = 0, max = 1e9) => Math.floor(num(v, fallback, max));

    const tiers = { ...base.tiers };
    if (raw.tiers && typeof raw.tiers === 'object') {
      for (const t of FLEET_TIERS) tiers[t.id] = int(raw.tiers[t.id], 0, 10000);
    }
    const tokenUpgrades = { ...base.tokenUpgrades };
    if (raw.tokenUpgrades && typeof raw.tokenUpgrades === 'object') {
      for (const u of TOKEN_UPGRADES) tokenUpgrades[u.id] = clamp(int(raw.tokenUpgrades[u.id], 0, u.maxLv), 0, u.maxLv);
    }
    const validNodes = new Set(PRESTIGE_TREE.map(n => n.id));
    const prestigeNodes = Array.isArray(raw.prestigeNodes)
      ? [...new Set(raw.prestigeNodes.filter(id => typeof id === 'string' && validNodes.has(id)))]
      : [];
    const validSkins = new Set(HERO_SKINS.map(s => s.id));
    const unlockedSkins = Array.isArray(raw.unlockedSkins)
      ? [...new Set(['kingfisher', ...raw.unlockedSkins.filter(id => typeof id === 'string' && validSkins.has(id))])]
      : ['kingfisher'];
    const equippedSkin = typeof raw.equippedSkin === 'string' && unlockedSkins.includes(raw.equippedSkin) ? raw.equippedSkin : 'kingfisher';
    const rushRaw = raw.arcadeRush && typeof raw.arcadeRush === 'object' ? raw.arcadeRush : {};
    const rushSec = num(rushRaw.remainingSec, 0, 300);
    const rushMult = rushSec > 0 ? clamp(int(rushRaw.mult, 1, 5), 1, 5) : 1;

    return {
      ...base,
      coins: num(raw.coins, 0),
      runCoins: num(raw.runCoins, num(raw.coins, 0)),
      lifetimeCoins: Math.max(num(raw.lifetimeCoins, 0), num(raw.coins, 0)),
      totalTaps: int(raw.totalTaps, 0),
      critTaps: int(raw.critTaps, 0),
      feverHeat: clamp(num(raw.feverHeat, 0, 100), 0, 100),
      bestFever: clamp(int(raw.bestFever, 1, 50), 1, 50),
      tiers,
      pearls: int(raw.pearls, 0),
      spentPearls: int(raw.spentPearls, 0),
      totalPrestiges: int(raw.totalPrestiges, 0),
      prestigeNodes,
      goldenTokens: int(raw.goldenTokens, 0),
      totalTokensEarned: int(raw.totalTokensEarned, 0),
      tokenUpgrades,
      unlockedSkins,
      equippedSkin,
      arcadeRush: { mult: rushMult, remainingSec: rushSec },
      activeBuffs: Array.isArray(raw.activeBuffs)
        ? raw.activeBuffs.filter(b => b && typeof b.remainingSec === 'number' && b.remainingSec > 0).slice(0, 6)
        : [],
      goldenBuoys: [],
      buoysCaught: int(raw.buoysCaught, 0),
      barnacles: Array.isArray(raw.barnacles) ? raw.barnacles.slice(0, 6) : [],
      barnaclesPopped: int(raw.barnaclesPopped, 0),
      bestBirdGates: int(raw.bestBirdGates, 0, 100000),
      bestBirdScore: int(raw.bestBirdScore, 0, 10000000),
      bestBirdGraze: int(raw.bestBirdGraze, 0, 10000),
      birdRuns: int(raw.birdRuns, 0),
      bestDoodleHeight: int(raw.bestDoodleHeight, 0, 1000000),
      bestDoodleScore: int(raw.bestDoodleScore, 0, 10000000),
      doodleRuns: int(raw.doodleRuns, 0),
      bestBlitzCoins: num(raw.bestBlitzCoins, 0),
      rivalsBeaten: int(raw.rivalsBeaten, 0),
      lastSavedAt: typeof raw.lastSavedAt === 'number' && Number.isFinite(raw.lastSavedAt) && raw.lastSavedAt > 0 ? raw.lastSavedAt : now
    };
  }

  function b64Encode(str) {
    if (typeof Buffer !== 'undefined') return Buffer.from(str, 'utf8').toString('base64');
    const bytes = new TextEncoder().encode(str);
    let bin = '';
    for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
    return btoa(bin);
  }

  function b64Decode(b64) {
    if (typeof Buffer !== 'undefined') return Buffer.from(b64, 'base64').toString('utf8');
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return new TextDecoder().decode(bytes);
  }

  function encodeSave(state) {
    return b64Encode(JSON.stringify({ ...state, goldenBuoys: [], lastSavedAt: state.lastSavedAt || Date.now() }));
  }

  function decodeSave(b64) {
    try {
      const clean = String(b64 || '').trim();
      if (!clean) return { ok: false, error: 'Empty save code.' };
      const parsed = JSON.parse(b64Decode(clean));
      if (!parsed || typeof parsed !== 'object' || typeof parsed.coins !== 'number') {
        return { ok: false, error: 'Invalid Castward Arcade save code.' };
      }
      return { ok: true, state: restoreState(parsed) };
    } catch {
      return { ok: false, error: 'Could not decode Base64 save string.' };
    }
  }

  const cleanLabel = (s, max) => String(s || '').replace(/[<>\r\n\t]+/g, ' ').trim().slice(0, max);

  function encodeArcadeRival(payload) {
    const p = payload && typeof payload === 'object' ? payload : {};
    const compact = {
      v: 2,
      m: 'arcade',
      n: cleanLabel(p.name || 'HarborAce', 24) || 'HarborAce',
      g: clamp(Math.floor(Number(p.gates) || 0), 0, 99999),
      h: clamp(Math.floor(Number(p.heightM) || 0), 0, 999999),
      c: clamp(Math.floor(Number(p.coins) || 0), 0, 1e15),
      d: typeof p.date === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(p.date) ? p.date : new Date().toISOString().slice(0, 10)
    };
    return b64Encode(JSON.stringify(compact)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }

  function decodeArcadeRival(tok) {
    if (typeof tok !== 'string' || !tok || tok.length > 420 || !/^[A-Za-z0-9_-]+$/.test(tok)) return null;
    try {
      const pad = (4 - (tok.length % 4)) % 4;
      const parsed = JSON.parse(b64Decode(tok.replace(/-/g, '+').replace(/_/g, '/') + '='.repeat(pad)));
      if (!parsed || typeof parsed !== 'object' || parsed.m !== 'arcade') return null;
      const gates = Number(parsed.g), heightM = Number(parsed.h), coins = Number(parsed.c);
      if (!Number.isFinite(gates) || !Number.isFinite(heightM) || !Number.isFinite(coins)) return null;
      if (gates < 0 || heightM < 0 || coins < 0) return null;
      const name = cleanLabel(parsed.n, 24) || 'HarborAce';
      const date = typeof parsed.d === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(parsed.d) ? parsed.d : '2026-12-30';
      return { name, gates: Math.floor(gates), heightM: Math.floor(heightM), coins: Math.floor(coins), date };
    } catch {
      return null;
    }
  }

  function formatCoins(n) {
    const v = Math.max(0, Number(n) || 0);
    if (v >= 1e12) return (v / 1e12).toFixed(2) + 'T';
    if (v >= 1e9) return (v / 1e9).toFixed(2) + 'B';
    if (v >= 1e6) return (v / 1e6).toFixed(2) + 'M';
    if (v >= 1e3) return (v / 1e3).toFixed(2) + 'K';
    return Math.floor(v).toLocaleString('en-US');
  }

  function buildShareCard(state, origin = 'https://castward.app') {
    const date = new Date().toISOString().slice(0, 10);
    const tok = encodeArcadeRival({
      name: 'CastwardAce',
      gates: Math.max(1, state.bestBirdGates),
      heightM: Math.max(100, state.bestDoodleHeight),
      coins: Math.max(100, Math.floor(state.lifetimeCoins)),
      date
    });
    const url = String(origin || 'https://castward.app').replace(/\/+$/, '') + '/play/?rival=' + tok;
    const summary = `🐦 ${state.bestBirdGates} Gates | 🚀 ${state.bestDoodleHeight}m | 🍪 ${formatCoins(state.lifetimeCoins)} Coins`;
    return {
      url,
      token: tok,
      summary,
      text: `🎣 CASTWARD ARCADE 2.0 #${date}\n${summary}\n🪙 ${state.goldenTokens} Golden Tokens · 🦪 ${state.pearls + state.spentPearls} Captain Pearls\n⚔️ Beat my Ghost & Altitude Flag: ${url}`
    };
  }

  function computeTokenBonuses(state) {
    const u = state.tokenUpgrades || {};
    return {
      startingShields: clamp(u.shieldHearts || 0, 0, 3),
      magnetRadius: 85 * (1 + (u.magnetRadius || 0) * 0.35),
      jetpackMult: 1 + (u.jetpackDuration || 0) * 0.2,
      springMult: 1 + (u.springPower || 0) * 0.12,
      grazeWindowPx: 12 + (u.grazeBonus || 0) * 2,
      grazeBonusMult: 3 + (u.grazeBonus || 0)
    };
  }

  function computePrestigeBonuses(state) {
    const has = id => Array.isArray(state.prestigeNodes) && state.prestigeNodes.includes(id);
    const unspentBoost = 1 + (state.pearls || 0) * 0.1;
    const synergy = has('arcade-apex')
      ? 1 + (state.bestBirdGates || 0) * 0.03 + Math.floor((state.bestDoodleHeight || 0) / 100) * 0.03
      : 1;
    return {
      tapMult: (has('brass-latch') ? 2 : 1) * unspentBoost,
      critChance: 0.08 + (has('harbor-crits') ? 0.12 : 0),
      critMult: has('harbor-crits') ? 4 : 3,
      cpsMult: (has('diesel-turbines') ? 1.5 : 1) * (has('global-charter') ? 2 : 1) * unspentBoost * synergy,
      tapCpsPct: has('global-charter') ? 0.02 : 0.005,
      goldenRateMult: has('lucky-buoys') ? 1.45 : 1,
      goldenDurMult: has('gilded-tide') ? 1.5 : 1,
      parasiteTaps: has('barnacle-scraper') ? 2 : 3,
      parasiteYieldMult: has('pearl-culture') ? 1.45 : has('barnacle-scraper') ? 1.3 : 1.15,
      pearlOnParasite: has('pearl-culture'),
      offlineCapHours: has('autopilot-helm') ? 48 : has('night-watch') ? 24 : 12,
      offlineRate: has('autopilot-helm') ? 1.0 : has('night-watch') ? 0.8 : 0.65,
      tokenEarnMult: has('kingfisher-bonus') ? 1.5 : 1,
      synergyCpsMult: synergy
    };
  }

  function getTokenUpgradeCost(id, level) {
    const def = TOKEN_UPGRADES.find(u => u.id === id);
    if (!def) return Infinity;
    return Math.ceil(def.baseCost * Math.pow(1.65, level));
  }

  function buyTokenUpgrade(state, id) {
    const def = TOKEN_UPGRADES.find(u => u.id === id);
    if (!def) return { ok: false, state };
    const lv = state.tokenUpgrades[id] || 0;
    if (lv >= def.maxLv) return { ok: false, state };
    const cost = getTokenUpgradeCost(id, lv);
    if (state.goldenTokens < cost) return { ok: false, state };
    return {
      ok: true,
      cost,
      state: {
        ...state,
        goldenTokens: state.goldenTokens - cost,
        tokenUpgrades: { ...state.tokenUpgrades, [id]: lv + 1 }
      }
    };
  }

  function unlockOrEquipSkin(state, skinId) {
    const skin = HERO_SKINS.find(s => s.id === skinId);
    if (!skin) return { ok: false, state };
    if (state.unlockedSkins.includes(skinId)) {
      return { ok: true, equipped: true, state: { ...state, equippedSkin: skinId } };
    }
    if (state.goldenTokens < skin.cost) return { ok: false, state };
    return {
      ok: true,
      unlocked: true,
      equipped: true,
      state: {
        ...state,
        goldenTokens: state.goldenTokens - skin.cost,
        unlockedSkins: [...state.unlockedSkins, skinId],
        equippedSkin: skinId
      }
    };
  }

  function canBuyPrestigeNode(state, nodeId) {
    const node = PRESTIGE_TREE.find(n => n.id === nodeId);
    if (!node) return false;
    if (state.prestigeNodes.includes(nodeId)) return false;
    if (state.pearls < node.cost) return false;
    return node.requires.every(req => state.prestigeNodes.includes(req));
  }

  function buyPrestigeNode(state, nodeId) {
    if (!canBuyPrestigeNode(state, nodeId)) return { ok: false, state };
    const node = PRESTIGE_TREE.find(n => n.id === nodeId);
    return {
      ok: true,
      node,
      state: {
        ...state,
        pearls: state.pearls - node.cost,
        spentPearls: state.spentPearls + node.cost,
        prestigeNodes: [...state.prestigeNodes, nodeId]
      }
    };
  }

  function getPotentialPearls(lifetimeCoins) {
    if (!Number.isFinite(lifetimeCoins) || lifetimeCoins < 100000) return 0;
    return Math.floor(Math.sqrt(lifetimeCoins / 100000));
  }

  function getClaimablePearls(state) {
    const totalEarnedAlready = (state.pearls || 0) + (state.spentPearls || 0);
    return Math.max(0, getPotentialPearls(state.lifetimeCoins) - totalEarnedAlready);
  }

  function ascendHarbor(state, now = Date.now()) {
    const claimable = getClaimablePearls(state);
    if (claimable <= 0) return { pearlsEarned: 0, state };
    const resetTiers = {};
    for (const t of FLEET_TIERS) resetTiers[t.id] = 0;
    return {
      pearlsEarned: claimable,
      state: {
        ...state,
        coins: 0,
        runCoins: 0,
        feverHeat: 0,
        tiers: resetTiers,
        activeBuffs: [],
        goldenBuoys: [],
        barnacles: [],
        pearls: state.pearls + claimable,
        totalPrestiges: state.totalPrestiges + 1,
        lastSavedAt: now
      }
    };
  }

  function awardArcadeRun(state, mode, metric, bonusTokens = 0, runScore = 0, extra = {}) {
    const pBon = computePrestigeBonuses(state);
    const rawUnits = mode === 'bird' ? Math.floor(metric / 5) : Math.floor(metric / 500);
    const tokensAwarded = Math.floor((rawUnits + Math.max(0, bonusTokens)) * pBon.tokenEarnMult);
    // Live 2x-5x Arcade Rush Multiplier triggered in Clicker!
    let rushMult = 1;
    if (mode === 'bird') {
      if (metric >= 30) rushMult = 5;
      else if (metric >= 15) rushMult = 4;
      else if (metric >= 5) rushMult = 3;
      else if (metric >= 1) rushMult = 2;
    } else {
      if (metric >= 4000) rushMult = 5;
      else if (metric >= 1500) rushMult = 4;
      else if (metric >= 500) rushMult = 3;
      else if (metric >= 100) rushMult = 2;
    }
    if (pBon.tokenEarnMult > 1 && rushMult > 1) rushMult = Math.min(5, rushMult + 1);
    const rushSec = rushMult > 1 ? 60 : 0;
    const prevRush = state.arcadeRush || { mult: 1, remainingSec: 0 };
    const nextRush = rushMult > 1
      ? { mult: Math.max(prevRush.remainingSec > 0 ? prevRush.mult : 1, rushMult), remainingSec: Math.max(prevRush.remainingSec, rushSec) }
      : prevRush;
    // Also pay immediate clicker coin bonus for playing arcade!
    const coinReward = Math.max(25, Math.floor((getGrossCps(state) * 15 + metric * (mode === 'bird' ? 18 : 0.45))));

    const next = {
      ...state,
      coins: state.coins + coinReward,
      runCoins: state.runCoins + coinReward,
      lifetimeCoins: state.lifetimeCoins + coinReward,
      goldenTokens: state.goldenTokens + tokensAwarded,
      totalTokensEarned: state.totalTokensEarned + tokensAwarded,
      arcadeRush: nextRush
    };
    if (mode === 'bird') {
      next.birdRuns = state.birdRuns + 1;
      next.bestBirdGates = Math.max(state.bestBirdGates, Math.floor(metric));
      next.bestBirdScore = Math.max(state.bestBirdScore, Math.floor(runScore));
      next.bestBirdGraze = Math.max(state.bestBirdGraze, Math.floor(extra.maxGraze || 0));
    } else {
      next.doodleRuns = state.doodleRuns + 1;
      next.bestDoodleHeight = Math.max(state.bestDoodleHeight, Math.floor(metric));
      next.bestDoodleScore = Math.max(state.bestDoodleScore, Math.floor(runScore));
    }
    return { tokensAwarded, rushMult: nextRush.mult, rushSec: nextRush.remainingSec, coinReward, state: next };
  }

  /* ============================================================================
   * 3. HARBOR CHARTER CLICKER 2.0 ENGINE
   * ========================================================================== */

  function getFeverTier(heat) {
    let cur = FEVER_TIERS[0];
    for (const tier of FEVER_TIERS) if (heat >= tier.minHeat) cur = tier;
    return cur;
  }

  function getTierCost(tier, owned) {
    return Math.ceil(tier.baseCost * Math.pow(1.15, owned));
  }

  function getBulkCost(tier, owned, qty) {
    let sum = 0;
    for (let i = 0; i < qty; i++) sum += getTierCost(tier, owned + i);
    return sum;
  }

  function getMaxAffordable(tier, owned, coins) {
    let n = 0, spent = 0;
    while (n < 100) {
      const c = getTierCost(tier, owned + n);
      if (spent + c > coins) break;
      spent += c; n++;
    }
    return n;
  }

  function getGrossCps(state) {
    const pBon = computePrestigeBonuses(state);
    let base = 0;
    for (const t of FLEET_TIERS) base += (state.tiers[t.id] || 0) * t.baseCps;
    let buffMult = 1;
    for (const b of state.activeBuffs || []) {
      if (b.kind === 'tide_7x_cps' && b.remainingSec > 0) buffMult *= b.mult;
    }
    const rushMult = state.arcadeRush && state.arcadeRush.remainingSec > 0 ? state.arcadeRush.mult : 1;
    return base * pBon.cpsMult * buffMult * rushMult;
  }

  function getBarnacleDrain(barnacles) {
    const latched = (barnacles || []).filter(b => b.latched).length;
    return Math.min(0.3, latched * 0.05);
  }

  function getNetCps(state) {
    return getGrossCps(state) * (1 - getBarnacleDrain(state.barnacles));
  }

  function getTapPower(state) {
    const pBon = computePrestigeBonuses(state);
    let buffMult = 1;
    for (const b of state.activeBuffs || []) {
      if (b.kind === 'frenzy_50x_tap' && b.remainingSec > 0) buffMult *= b.mult;
    }
    const rushMult = state.arcadeRush && state.arcadeRush.remainingSec > 0 ? state.arcadeRush.mult : 1;
    return (1 * pBon.tapMult + getGrossCps(state) * pBon.tapCpsPct) * buffMult * rushMult;
  }

  function tapChest(state, rngRoll = Math.random()) {
    const pBon = computePrestigeBonuses(state);
    const nextHeat = clamp(state.feverHeat + 7.5, 0, 100);
    const fever = getFeverTier(nextHeat);
    const isCrit = rngRoll < pBon.critChance;
    const gained = getTapPower(state) * fever.mult * (isCrit ? pBon.critMult : 1);
    return {
      gained,
      isCrit,
      fever,
      state: {
        ...state,
        coins: state.coins + gained,
        runCoins: state.runCoins + gained,
        lifetimeCoins: state.lifetimeCoins + gained,
        totalTaps: state.totalTaps + 1,
        critTaps: state.critTaps + (isCrit ? 1 : 0),
        feverHeat: nextHeat,
        bestFever: Math.max(state.bestFever, fever.mult)
      }
    };
  }

  function buyFleetTier(state, tierId, qty = 1) {
    const tier = FLEET_TIERS.find(t => t.id === tierId);
    if (!tier) return { bought: 0, spent: 0, state };
    const owned = state.tiers[tierId] || 0;
    const count = qty === 'max' ? getMaxAffordable(tier, owned, state.coins) : qty;
    if (count <= 0) return { bought: 0, spent: 0, state };
    const cost = getBulkCost(tier, owned, count);
    if (state.coins < cost) return { bought: 0, spent: 0, state };
    return {
      bought: count,
      spent: cost,
      state: {
        ...state,
        coins: state.coins - cost,
        tiers: { ...state.tiers, [tierId]: owned + count }
      }
    };
  }

  function spawnGoldenBuoy(state, rng = Math.random) {
    if ((state.goldenBuoys || []).length >= 2) return state;
    const kind = rng() < 0.55 ? 'tide_7x_cps' : 'frenzy_50x_tap';
    const orb = {
      id: 'buoy-' + Math.floor(rng() * 1e9),
      kind,
      x: 0.14 + rng() * 0.72,
      y: 0.2 + rng() * 0.55,
      vx: (rng() < 0.5 ? -1 : 1) * (0.04 + rng() * 0.04),
      vy: (rng() - 0.5) * 0.03,
      ttl: 12
    };
    return { ...state, goldenBuoys: [...state.goldenBuoys, orb] };
  }

  function claimGoldenBuoy(state, buoyId) {
    const buoy = (state.goldenBuoys || []).find(b => b.id === buoyId);
    if (!buoy) return { claimed: null, state };
    const pBon = computePrestigeBonuses(state);
    const dur = Math.round((buoy.kind === 'tide_7x_cps' ? 30 : 13) * pBon.goldenDurMult);
    const buff = {
      id: buoy.id,
      kind: buoy.kind,
      label: buoy.kind === 'tide_7x_cps' ? '7x Tide Haul' : '50x Tap Surge',
      mult: buoy.kind === 'tide_7x_cps' ? 7 : 50,
      remainingSec: dur,
      durationSec: dur
    };
    return {
      claimed: buff,
      state: {
        ...state,
        goldenBuoys: state.goldenBuoys.filter(b => b.id !== buoyId),
        buoysCaught: state.buoysCaught + 1,
        activeBuffs: [...state.activeBuffs.filter(b => b.kind !== buff.kind), buff]
      }
    };
  }

  function spawnBarnacle(state, rng = Math.random) {
    if ((state.barnacles || []).length >= 6) return state;
    const pBon = computePrestigeBonuses(state);
    const b = {
      id: 'barn-' + Math.floor(rng() * 1e9),
      angle: rng() * TAU,
      dist: 1,
      latched: false,
      hp: pBon.parasiteTaps,
      maxHp: pBon.parasiteTaps,
      storedCoins: 0
    };
    return { ...state, barnacles: [...state.barnacles, b] };
  }

  function tapBarnacle(state, barnId) {
    const target = (state.barnacles || []).find(b => b.id === barnId);
    if (!target) return { popped: false, reclaimed: 0, bonusToken: 0, state };
    if (target.hp > 1) {
      return {
        popped: false,
        reclaimed: 0,
        bonusToken: 0,
        state: {
          ...state,
          barnacles: state.barnacles.map(b => (b.id === barnId ? { ...b, hp: b.hp - 1 } : b))
        }
      };
    }
    const pBon = computePrestigeBonuses(state);
    const reclaimed = Math.max(15, target.storedCoins * pBon.parasiteYieldMult);
    const nextPopped = state.barnaclesPopped + 1;
    const bonusToken = pBon.pearlOnParasite && nextPopped % 5 === 0 ? 1 : 0;
    return {
      popped: true,
      reclaimed,
      bonusToken,
      state: {
        ...state,
        coins: state.coins + reclaimed,
        runCoins: state.runCoins + reclaimed,
        lifetimeCoins: state.lifetimeCoins + reclaimed,
        barnacles: state.barnacles.filter(b => b.id !== barnId),
        barnaclesPopped: nextPopped,
        goldenTokens: state.goldenTokens + bonusToken,
        totalTokensEarned: state.totalTokensEarned + bonusToken
      }
    };
  }

  function tickClicker(state, dt, rng = Math.random) {
    const s = Math.max(0, Math.min(dt, 5));
    const gross = getGrossCps(state);
    const drainFrac = getBarnacleDrain(state.barnacles);
    const netEarned = gross * (1 - drainFrac) * s;
    const latchedCount = (state.barnacles || []).filter(b => b.latched).length;
    const perBarnacle = latchedCount > 0 ? (gross * drainFrac * s) / latchedCount : 0;

    const barnacles = (state.barnacles || []).map(b => {
      if (b.latched) return { ...b, storedCoins: b.storedCoins + perBarnacle };
      const d = Math.max(0, b.dist - 0.36 * s);
      return { ...b, dist: d, latched: d <= 0.01 };
    });

    const goldenBuoys = (state.goldenBuoys || [])
      .map(o => {
        let nx = o.x + o.vx * s, ny = o.y + o.vy * s, vx = o.vx, vy = o.vy;
        if (nx < 0.1 || nx > 0.9) vx = -vx;
        if (ny < 0.16 || ny > 0.78) vy = -vy;
        return { ...o, x: clamp(nx, 0.1, 0.9), y: clamp(ny, 0.16, 0.78), vx, vy, ttl: o.ttl - s };
      })
      .filter(o => o.ttl > 0);

    const activeBuffs = (state.activeBuffs || [])
      .map(b => ({ ...b, remainingSec: b.remainingSec - s }))
      .filter(b => b.remainingSec > 0);

    const rushRem = Math.max(0, (state.arcadeRush ? state.arcadeRush.remainingSec : 0) - s);
    const arcadeRush = rushRem > 0 ? { mult: state.arcadeRush.mult, remainingSec: rushRem } : { mult: 1, remainingSec: 0 };

    let next = {
      ...state,
      coins: state.coins + netEarned,
      runCoins: state.runCoins + netEarned,
      lifetimeCoins: state.lifetimeCoins + netEarned,
      feverHeat: Math.max(0, state.feverHeat - (state.feverHeat > 60 ? 11 : 7.5) * s),
      barnacles,
      goldenBuoys,
      activeBuffs,
      arcadeRush
    };

    const pBon = computePrestigeBonuses(next);
    if (gross > 0 && rng() < 0.022 * pBon.goldenRateMult * s) next = spawnGoldenBuoy(next, rng);
    if (gross >= 5 && next.barnacles.length < 6 && rng() < 0.03 * s) next = spawnBarnacle(next, rng);
    return next;
  }

  function calculateOfflineEarnings(state, elapsedMs) {
    const pBon = computePrestigeBonuses(state);
    const rawSec = Math.floor(Math.max(0, elapsedMs) / 1000);
    if (rawSec < 10) return { cappedSec: 0, coinsEarned: 0, capHours: pBon.offlineCapHours };
    const maxSec = pBon.offlineCapHours * 3600;
    const cappedSec = Math.min(rawSec, maxSec);
    // Use base passive CPS without temporary buffs
    let base = 0;
    for (const t of FLEET_TIERS) base += (state.tiers[t.id] || 0) * t.baseCps;
    const cps = base * pBon.cpsMult;
    const coinsEarned = Math.floor(cps * cappedSec * pBon.offlineRate);
    return { cappedSec, coinsEarned, capHours: pBon.offlineCapHours };
  }

  function createBlitz() {
    const tiers = {};
    for (const t of FLEET_TIERS) tiers[t.id] = 0;
    return { active: true, finished: false, remainingSec: 60, coins: 0, totalCoins: 0, taps: 0, feverHeat: 0, bestFever: 1, tiers };
  }

  function getBlitzCps(b) {
    let sum = 0;
    for (const t of FLEET_TIERS) sum += (b.tiers[t.id] || 0) * t.baseCps * 8;
    return sum;
  }

  function tapBlitz(b) {
    if (!b.active || b.finished) return { gained: 0, state: b };
    const heat = clamp(b.feverHeat + 9, 0, 100);
    const fever = getFeverTier(heat);
    const gained = (5 + getBlitzCps(b) * 0.08) * fever.mult;
    return {
      gained,
      fever,
      state: { ...b, coins: b.coins + gained, totalCoins: b.totalCoins + gained, taps: b.taps + 1, feverHeat: heat, bestFever: Math.max(b.bestFever, fever.mult) }
    };
  }

  function buyBlitzTier(b, tierId) {
    if (!b.active || b.finished) return b;
    const tier = FLEET_TIERS.find(t => t.id === tierId);
    if (!tier) return b;
    const owned = b.tiers[tierId] || 0;
    const cost = getTierCost(tier, owned);
    if (b.coins < cost) return b;
    return { ...b, coins: b.coins - cost, tiers: { ...b.tiers, [tierId]: owned + 1 } };
  }

  function tickBlitz(b, dt) {
    if (!b.active || b.finished) return b;
    const s = Math.min(dt, b.remainingSec);
    const earned = getBlitzCps(b) * s;
    const rem = Math.max(0, b.remainingSec - s);
    return {
      ...b,
      remainingSec: rem,
      active: rem > 0,
      finished: rem <= 0,
      coins: b.coins + earned,
      totalCoins: b.totalCoins + earned,
      feverHeat: Math.max(0, b.feverHeat - 8 * s)
    };
  }

  /* ============================================================================
   * 4. BIRD FLYER ("KINGFISHER PLUNGE") DETERMINISTIC 60FPS PHYSICS ENGINE
   * ========================================================================== */

  function birdBiomeFor(gates) {
    let cur = BIRD_BIOMES[0];
    for (const b of BIRD_BIOMES) if (gates >= b.minGate) cur = b;
    return cur;
  }

  function createBirdRun(metaState, w = 640, h = 400, rivalGates = 0) {
    const bon = computeTokenBonuses(metaState);
    const run = {
      w, h,
      status: 'ready', // ready | playing | over
      t: 0,
      player: { x: Math.round(w * 0.25), y: Math.round(h * 0.45), vy: 0, r: 15, squashX: 1, squashY: 1, wingPhase: 0, invuln: 0 },
      gates: [],
      tunnels: [],
      powerups: [],
      tokens: [],
      particles: [],
      popups: [],
      nextGateNum: 1,
      gatesPassed: 0,
      score: 0,
      grazeCombo: 0,
      maxGraze: 0,
      bonusTokens: 0,
      shields: bon.startingShields,
      magnetSec: 0,
      dashGates: 0,
      shrinkSec: 0,
      bossZoneActive: false,
      bossZonesCleared: 0,
      scrollDist: 0,
      rivalGates: Math.max(0, Math.floor(rivalGates || 0)),
      rivalBeaten: false,
      confettiFired: false,
      bonuses: bon,
      events: []
    };
    return run;
  }

  function spawnBirdGate(run, xPos, rng = Math.random) {
    const n = run.nextGateNum++;
    const bossBlock = n >= 25 && (n % 25 === 0 || n % 25 === 1 || n % 25 === 2);
    const gapBase = bossBlock ? 126 : clamp(148 - n * 0.75, 112, 148);
    const minY = 74 + gapBase * 0.5;
    const maxY = run.h - 82 - gapBase * 0.5;
    const gapY = minY + rng() * Math.max(20, maxY - minY);
    const moving = n >= 4 || bossBlock;
    const amp = bossBlock ? 46 : moving ? Math.min(36, 12 + n * 0.6) : 0;
    const speed = bossBlock ? 2.4 : moving ? 1.3 + rng() * 0.7 : 0;
    run.gates.push({
      num: n,
      x: xPos,
      w: bossBlock ? 64 : 56,
      baseY: gapY,
      gapY,
      gapH: gapBase,
      amp,
      speed,
      phase: rng() * TAU,
      passed: false,
      grazed: false,
      smashed: false,
      boss: bossBlock,
      isBossTrigger: n % 25 === 0
    });

    // Spawn collectible baitfish token in or near gap
    if (rng() < 0.75) {
      run.tokens.push({
        x: xPos + 14 + (rng() - 0.5) * 30,
        y: gapY + (rng() - 0.5) * (gapBase * 0.45),
        r: 9,
        taken: false
      });
    }

    // Spawn powerup periodically
    if (n % 4 === 2 || (n >= 3 && rng() < 0.24)) {
      const def = BIRD_POWERUPS[Math.floor(rng() * BIRD_POWERUPS.length)];
      run.powerups.push({
        id: def.id,
        icon: def.icon,
        color: def.color,
        x: xPos + 125,
        y: clamp(gapY + (rng() - 0.5) * 80, 70, run.h - 90),
        r: 14,
        taken: false
      });
    }

    // Spawn wind / current tunnel between gates
    if (n >= 3 && n % 5 === 0) {
      run.tunnels.push({
        x: xPos + 90,
        y: clamp(gapY - 30, 60, run.h - 140),
        w: 150,
        h: 72,
        lift: rng() < 0.5 ? -290 : 210
      });
    }
  }

  function flapBird(run) {
    if (run.status === 'over') return false;
    if (run.status === 'ready') {
      run.status = 'playing';
      run.gates = [];
      run.nextGateNum = 1;
      for (let i = 0; i < 4; i++) spawnBirdGate(run, run.w + 110 + i * 240);
    }
    run.player.vy = -345;
    run.player.squashX = 1.24;
    run.player.squashY = 0.78;
    run.player.wingPhase = Math.PI;
    run.events.push({ type: 'flap' });
    return true;
  }

  function stepBirdRun(run, dt, holdGlide = false, rng = Math.random) {
    const s = clamp(dt, 0, 0.05);
    run.events = [];
    run.t += s;

    // Smooth squash & stretch recovery
    run.player.squashX += (1 - run.player.squashX) * Math.min(1, s * 14);
    run.player.squashY += (1 - run.player.squashY) * Math.min(1, s * 14);

    if (run.status === 'ready') {
      run.player.y = run.h * 0.45 + Math.sin(run.t * 4.2) * 9;
      run.player.wingPhase += s * 8;
      return run;
    }
    if (run.status !== 'playing') return run;

    // Timers
    if (run.player.invuln > 0) run.player.invuln = Math.max(0, run.player.invuln - s);
    if (run.magnetSec > 0) run.magnetSec = Math.max(0, run.magnetSec - s);
    if (run.shrinkSec > 0) run.shrinkSec = Math.max(0, run.shrinkSec - s);

    const speedBase = (182 + Math.min(130, run.gatesPassed * 2.4)) * (run.dashGates > 0 ? 2.15 : 1);
    run.scrollDist += speedBase * s;

    // Gravity + optional hold-glide (gentler descent!)
    const grav = holdGlide && run.player.vy > 0 ? 440 : 940;
    run.player.vy = clamp(run.player.vy + grav * s, -480, holdGlide ? 175 : 490);
    if (run.dashGates > 0) {
      // Gale-Dash keeps bird level toward center lane
      run.player.vy = (run.h * 0.46 - run.player.y) * 5;
    }
    run.player.y += run.player.vy * s;
    run.player.wingPhase += s * (run.player.vy < 0 ? 18 : 7);

    // Wind / Current tunnels
    const effR = run.player.r * (run.shrinkSec > 0 ? 0.62 : 1);
    for (const tun of run.tunnels) {
      tun.x -= speedBase * s;
      if (run.player.x > tun.x && run.player.x < tun.x + tun.w && run.player.y > tun.y && run.player.y < tun.y + tun.h) {
        run.player.vy += tun.lift * s;
      }
    }
    run.tunnels = run.tunnels.filter(t => t.x + t.w > -40);

    // Move gates & check collisions / pass / GRAZE! +3x
    let bossNow = false;
    const hitFloorOrRoof = run.player.y - effR < 10 || run.player.y + effR > run.h - 24;
    if (hitFloorOrRoof) {
      if (run.dashGates > 0) {
        run.player.y = clamp(run.player.y, 26, run.h - 40);
      } else if (run.shields > 0 && run.player.invuln <= 0) {
        run.shields--;
        run.player.invuln = 1.25;
        run.player.y = clamp(run.player.y, 50, run.h - 70);
        run.player.vy = -240;
        run.events.push({ type: 'shield_pop' });
        run.popups.push({ x: run.player.x, y: run.player.y - 24, text: '🫧 SHIELD SAVED!', color: '#6cd8ff', life: 0.9 });
      } else if (run.player.invuln <= 0) {
        run.status = 'over';
        run.events.push({ type: 'crash' });
        return run;
      }
    }

    for (const g of run.gates) {
      g.x -= speedBase * s;
      if (g.amp > 0) g.gapY = clamp(g.baseY + Math.sin(run.t * g.speed + g.phase) * g.amp, 74 + g.gapH * 0.5, run.h - 82 - g.gapH * 0.5);
      if (g.boss && g.x > run.player.x - 160 && g.x < run.w + 80) bossNow = true;

      const topEdge = g.gapY - g.gapH * 0.5;
      const botEdge = g.gapY + g.gapH * 0.5;
      const inX = run.player.x + effR > g.x && run.player.x - effR < g.x + g.w;

      if (inX && !g.smashed) {
        const hitPipe = run.player.y - effR < topEdge || run.player.y + effR > botEdge;
        if (hitPipe) {
          if (run.dashGates > 0) {
            g.smashed = true;
            run.events.push({ type: 'smash', gate: g.num });
            run.popups.push({ x: g.x + g.w * 0.5, y: run.player.y - 18, text: '⚡ SMASH!', color: '#ffb84a', life: 0.75 });
          } else if (run.shields > 0 && run.player.invuln <= 0) {
            run.shields--;
            run.player.invuln = 1.25;
            run.player.y = g.gapY;
            run.player.vy = -190;
            run.events.push({ type: 'shield_pop' });
            run.popups.push({ x: run.player.x, y: run.player.y - 24, text: '🫧 SHIELD POP!', color: '#6cd8ff', life: 0.9 });
          } else if (run.player.invuln <= 0) {
            run.status = 'over';
            run.events.push({ type: 'crash' });
            return run;
          }
        }
      }

      // Gate cleared!
      if (!g.passed && g.x + g.w * 0.5 < run.player.x) {
        g.passed = true;
        run.gatesPassed++;
        run.score += 1;
        if (run.dashGates > 0) run.dashGates--;

        // Near-Miss GRAZE! +3x detection (within 12px + graze upgrade margin of top or bottom edge!)
        const topClear = (run.player.y - effR) - topEdge;
        const botClear = botEdge - (run.player.y + effR);
        const minClear = Math.min(topClear, botClear);
        if (!g.smashed && minClear >= 0 && minClear <= run.bonuses.grazeWindowPx) {
          g.grazed = true;
          run.grazeCombo++;
          run.maxGraze = Math.max(run.maxGraze, run.grazeCombo);
          const bonusPts = run.bonuses.grazeBonusMult;
          run.score += bonusPts;
          run.events.push({ type: 'graze', combo: run.grazeCombo, bonus: bonusPts });
          run.popups.push({ x: run.player.x + 12, y: run.player.y - 26, text: `GRAZE! +${bonusPts}x (x${run.grazeCombo})`, color: '#ffd678', life: 1.0 });
        } else {
          run.grazeCombo = 0;
          run.events.push({ type: 'gate', num: g.num });
        }

        // Boss zone clear reward on gate 27, 52, 77... (end of 3-gate boss gauntlet)
        if (g.num >= 27 && g.num % 25 === 2) {
          run.bossZonesCleared++;
          run.bonusTokens += 3;
          run.score += 25;
          run.events.push({ type: 'boss_clear' });
          run.popups.push({ x: run.player.x, y: run.h * 0.28, text: '👑 BOSS ZONE CLEARED! +3 TOKENS', color: '#7ef0b8', life: 1.4 });
        }

        // Live Rival Ghost Gate crossed!
        if (run.rivalGates > 0 && !run.rivalBeaten && run.gatesPassed > run.rivalGates) {
          run.rivalBeaten = true;
          run.confettiFired = true;
          run.events.push({ type: 'rival_beaten' });
          run.popups.push({ x: run.player.x, y: run.h * 0.22, text: '🎉 PASSED RIVAL GHOST!', color: '#ffd678', life: 1.5 });
        }
      }
    }
    run.bossZoneActive = bossNow;

    // Spawn new gates ahead
    const lastGate = run.gates[run.gates.length - 1];
    if (!lastGate || lastGate.x < run.w - 220) {
      spawnBirdGate(run, lastGate ? lastGate.x + 235 : run.w + 80, rng);
    }
    run.gates = run.gates.filter(g => g.x + g.w > -80);

    // Collectibles & Powerups (with Magnet attraction!)
    const magR = run.magnetSec > 0 ? run.bonuses.magnetRadius * 2.1 : run.bonuses.magnetRadius * 0.65;
    for (const tok of run.tokens) {
      tok.x -= speedBase * s;
      const dx = run.player.x - tok.x, dy = run.player.y - tok.y, dist = Math.hypot(dx, dy);
      if (dist < magR && dist > 1) {
        tok.x += (dx / dist) * 320 * s;
        tok.y += (dy / dist) * 320 * s;
      }
      if (!tok.taken && dist < effR + tok.r + 4) {
        tok.taken = true;
        run.score += 2;
        run.events.push({ type: 'token' });
      }
    }
    run.tokens = run.tokens.filter(t => !t.taken && t.x > -30);

    for (const pu of run.powerups) {
      pu.x -= speedBase * s;
      const dx = run.player.x - pu.x, dy = run.player.y - pu.y, dist = Math.hypot(dx, dy);
      if (run.magnetSec > 0 && dist < magR && dist > 1) {
        pu.x += (dx / dist) * 260 * s;
        pu.y += (dy / dist) * 260 * s;
      }
      if (!pu.taken && dist < effR + pu.r + 4) {
        pu.taken = true;
        if (pu.id === 'shield') run.shields = Math.min(3, run.shields + 1);
        else if (pu.id === 'magnet') run.magnetSec = 8 * run.bonuses.jetpackMult;
        else if (pu.id === 'dash') run.dashGates = Math.max(run.dashGates, Math.round(5 * run.bonuses.jetpackMult));
        else if (pu.id === 'shrink') run.shrinkSec = 8;
        run.events.push({ type: 'powerup', id: pu.id });
        run.popups.push({ x: run.player.x, y: run.player.y - 24, text: `${pu.icon} ${pu.id.toUpperCase()}!`, color: pu.color, life: 1.0 });
      }
    }
    run.powerups = run.powerups.filter(p => !p.taken && p.x > -40);

    // Popups decay
    run.popups = run.popups.map(p => ({ ...p, y: p.y - 34 * s, life: p.life - s })).filter(p => p.life > 0);
    return run;
  }

  /* ============================================================================
   * 5. DOODLE CLIMBER ("SALMON LADDER LEAP") DETERMINISTIC 60FPS PHYSICS ENGINE
   * ========================================================================== */

  function doodleBiomeFor(heightM) {
    let cur = DOODLE_BIOMES[0];
    for (const b of DOODLE_BIOMES) if (heightM >= b.minM) cur = b;
    return cur;
  }

  function createDoodleRun(metaState, w = 440, h = 520, rivalHeightM = 0) {
    const bon = computeTokenBonuses(metaState);
    const run = {
      w, h,
      status: 'playing', // playing | over
      t: 0,
      cameraY: 0, // world Y of screen bottom (goes upward positively: heightM = cameraY * 0.4)
      highestY: 0,
      heightM: 0,
      score: 0,
      bonusTokens: 0,
      shields: bon.startingShields,
      player: {
        x: w * 0.5,
        y: 64, // world Y (up is positive!)
        vx: 0,
        vy: 560,
        r: 16,
        facing: 1,
        boostType: null, // null | 'propeller' | 'jetpack'
        boostTargetY: 0,
        invuln: 0
      },
      platforms: [],
      hazards: [],
      shots: [],
      collectibles: [],
      debris: [],
      popups: [],
      nextGenY: 40,
      rivalHeightM: Math.max(0, Math.floor(rivalHeightM || 0)),
      rivalBeaten: false,
      confettiFired: false,
      bonuses: bon,
      events: []
    };
    // Guaranteed safe starter ledge
    run.platforms.push({ id: 0, type: 'solid', x: w * 0.5 - 48, y: 24, w: 96, h: 14, vx: 0, broken: false, used: false });
    populateDoodleWorld(run, h + 320, () => 0.35);
    return run;
  }

  function populateDoodleWorld(run, upToY, rng = Math.random) {
    let pid = run.platforms.length + 1;
    while (run.nextGenY < upToY) {
      const m = run.nextGenY * 0.4;
      const spacing = clamp(54 + m * 0.004, 54, 88);
      run.nextGenY += spacing * (0.78 + rng() * 0.42);
      const y = run.nextGenY;
      const pw = clamp(76 - m * 0.002, 56, 76);
      const x = 14 + rng() * Math.max(20, run.w - pw - 28);

      // Pick from all 7 platform types! (Never allow two cracking traps in a row without a reachable solid)
      const roll = rng();
      let type = 'solid';
      if (roll < 0.04 && m > 120) type = 'jetpack';
      else if (roll < 0.10 && m > 60) type = 'propeller';
      else if (roll < 0.21) type = 'spring';
      else if (roll < 0.35 && m > 80) type = 'cloud';
      else if (roll < 0.54 && m > 40) type = 'moving';
      else type = 'solid';

      const vx = type === 'moving' ? (rng() < 0.5 ? -1 : 1) * (65 + Math.min(95, m * 0.012)) : 0;
      run.platforms.push({ id: pid++, type, x, y, w: pw, h: 14, vx, broken: false, used: false });

      // Add a separate Cracking Rotten Plank trap alongside reachable path!
      if (m > 100 && rng() < 0.32) {
        const tx = clamp((x + run.w * 0.5) % (run.w - pw), 12, run.w - pw - 12);
        run.platforms.push({ id: pid++, type: 'cracking', x: tx, y: y + 22, w: pw, h: 14, vx: 0, broken: false, used: false });
      }

      // Collectibles (bait pearls)
      if (rng() < 0.38) {
        run.collectibles.push({ x: x + pw * 0.5, y: y + 32, r: 9, taken: false });
      }

      // Hovering Hazards (stompable or shootable!)
      if (m > 220 && rng() < 0.16) {
        run.hazards.push({
          x: 40 + rng() * (run.w - 80),
          y: y + 48,
          vx: (rng() < 0.5 ? -1 : 1) * (48 + rng() * 40),
          r: 17,
          alive: true,
          kind: m > 4000 ? 'glacier-drone' : 'osprey'
        });
      }
    }
  }

  function fireDoodleShot(run) {
    if (run.status !== 'playing') return false;
    if (run.shots.length >= 4) return false;
    run.shots.push({ x: run.player.x, y: run.player.y + run.player.r, vy: 760, r: 6, alive: true });
    run.events.push({ type: 'shoot' });
    return true;
  }

  function stepDoodleRun(run, dt, inputX = 0, rng = Math.random) {
    const s = clamp(dt, 0, 0.05);
    run.events = [];
    run.t += s;
    if (run.status !== 'playing') return run;

    const p = run.player;
    if (p.invuln > 0) p.invuln = Math.max(0, p.invuln - s);

    // Horizontal control + authentic screen-edge wrap-around!
    const targetVx = clamp(inputX, -1, 1) * 340;
    p.vx += (targetVx - p.vx) * Math.min(1, s * 14);
    if (Math.abs(p.vx) > 12) p.facing = p.vx >= 0 ? 1 : -1;
    p.x += p.vx * s;
    if (p.x < -p.r) p.x = run.w + p.r;
    else if (p.x > run.w + p.r) p.x = -p.r;

    const prevY = p.y;
    // Active Propeller (+800m) or Supersonic Rocket Jetpack (+2,200m) boost
    if (p.boostType) {
      const climbVel = p.boostType === 'jetpack' ? 1480 : 880;
      p.vy = climbVel;
      p.y += climbVel * s;
      if (p.y >= p.boostTargetY) {
        p.boostType = null;
        p.vy = 480;
        p.invuln = 0.6;
      }
    } else {
      p.vy -= 1180 * s;
      p.y += p.vy * s;
    }

    // Move moving platforms & hazards
    for (const pl of run.platforms) {
      if (pl.type === 'moving' && pl.vx) {
        pl.x += pl.vx * s;
        if (pl.x < 8) { pl.x = 8; pl.vx = Math.abs(pl.vx); }
        if (pl.x + pl.w > run.w - 8) { pl.x = run.w - 8 - pl.w; pl.vx = -Math.abs(pl.vx); }
      }
    }
    for (const hz of run.hazards) {
      if (!hz.alive) continue;
      hz.x += hz.vx * s;
      if (hz.x < 24 || hz.x > run.w - 24) hz.vx = -hz.vx;
    }

    // Platform landing detection (only while falling, vy <= 0, and not boosting)
    const baseJumpVy = 590;
    if (!p.boostType && p.vy <= 0) {
      const footNow = p.y - p.r;
      const footPrev = prevY - p.r;
      for (const pl of run.platforms) {
        if (pl.broken || pl.used) continue;
        const withinX = p.x + p.r * 0.72 >= pl.x && p.x - p.r * 0.72 <= pl.x + pl.w;
        const crossedTop = footPrev >= pl.y - 4 && footNow <= pl.y + pl.h;
        if (withinX && crossedTop) {
          if (pl.type === 'cracking') {
            // Cracking trap breaks in half with falling debris — NO bounce!
            pl.broken = true;
            run.debris.push({ x: pl.x + pl.w * 0.25, y: pl.y, vx: -55, vy: 60, rot: -0.2, life: 0.9 });
            run.debris.push({ x: pl.x + pl.w * 0.75, y: pl.y, vx: 55, vy: 60, rot: 0.2, life: 0.9 });
            run.events.push({ type: 'crack' });
            continue;
          }
          p.y = pl.y + pl.h + p.r;
          if (pl.type === 'cloud') {
            pl.used = true;
            p.vy = baseJumpVy;
            run.events.push({ type: 'cloud_bounce' });
          } else if (pl.type === 'spring') {
            p.vy = baseJumpVy * 2.6 * run.bonuses.springMult;
            run.events.push({ type: 'spring' });
            run.popups.push({ x: p.x, y: p.y + 18, text: '🌊 GEYSER 2.6x!', color: '#6cd8ff', life: 0.85 });
          } else if (pl.type === 'propeller') {
            pl.used = true;
            p.boostType = 'propeller';
            const deltaM = Math.round(800 * run.bonuses.jetpackMult);
            p.boostTargetY = p.y + deltaM / 0.4;
            run.events.push({ type: 'propeller', meters: deltaM });
            run.popups.push({ x: p.x, y: p.y + 24, text: `🫧 BUBBLE LIFT +${deltaM}m!`, color: '#7ef0b8', life: 1.2 });
          } else if (pl.type === 'jetpack') {
            pl.used = true;
            p.boostType = 'jetpack';
            const deltaM = Math.round(2200 * run.bonuses.jetpackMult);
            p.boostTargetY = p.y + deltaM / 0.4;
            run.events.push({ type: 'jetpack', meters: deltaM });
            run.popups.push({ x: p.x, y: p.y + 24, text: `🚀 HYDRO-JET +${deltaM}m!`, color: '#ffb84a', life: 1.4 });
          } else {
            p.vy = baseJumpVy;
            run.events.push({ type: 'bounce' });
          }
          break;
        }
      }
    }

    // Upward projectile shots vs Hazards
    for (const sh of run.shots) {
      sh.y += sh.vy * s;
      if (sh.y > run.cameraY + run.h + 40) sh.alive = false;
      for (const hz of run.hazards) {
        if (hz.alive && sh.alive && Math.hypot(sh.x - hz.x, sh.y - hz.y) < sh.r + hz.r) {
          hz.alive = false;
          sh.alive = false;
          run.score += 120;
          run.events.push({ type: 'hazard_shot' });
          run.popups.push({ x: hz.x, y: hz.y + 12, text: '💥 +120', color: '#ffd678', life: 0.8 });
        }
      }
    }
    run.shots = run.shots.filter(sh => sh.alive);

    // Player vs Hazards (stomp from above OR shield pop OR game over)
    for (const hz of run.hazards) {
      if (!hz.alive) continue;
      if (Math.hypot(p.x - hz.x, p.y - hz.y) < p.r + hz.r - 2) {
        if (p.boostType) {
          hz.alive = false;
          run.score += 150;
          run.events.push({ type: 'hazard_smash' });
        } else if (p.vy < 0 && prevY > hz.y + 4) {
          // Stomped from above!
          hz.alive = false;
          p.vy = baseJumpVy * 1.45;
          run.score += 150;
          run.events.push({ type: 'hazard_stomp' });
          run.popups.push({ x: hz.x, y: hz.y + 18, text: '🥾 STOMP +150!', color: '#7ef0b8', life: 0.9 });
        } else if (run.shields > 0 && p.invuln <= 0) {
          run.shields--;
          hz.alive = false;
          p.invuln = 1.25;
          p.vy = baseJumpVy * 1.15;
          run.events.push({ type: 'shield_pop' });
          run.popups.push({ x: p.x, y: p.y + 20, text: '🫧 SHIELD SAVED!', color: '#6cd8ff', life: 0.9 });
        } else if (p.invuln <= 0) {
          run.status = 'over';
          run.events.push({ type: 'crash' });
          return run;
        }
      }
    }

    // Collectibles with Magnet Radius
    for (const col of run.collectibles) {
      if (col.taken) continue;
      const dx = p.x - col.x, dy = p.y - col.y, dist = Math.hypot(dx, dy);
      if (dist < run.bonuses.magnetRadius && dist > 1) {
        col.x += (dx / dist) * 320 * s;
        col.y += (dy / dist) * 320 * s;
      }
      if (dist < p.r + col.r + 4) {
        col.taken = true;
        run.score += 50;
        run.events.push({ type: 'token' });
      }
    }

    // Authentic upward-ratcheting camera (NEVER moves down!)
    const targetCam = p.y - run.h * 0.44;
    if (targetCam > run.cameraY) run.cameraY = targetCam;
    if (p.y > run.highestY) {
      run.highestY = p.y;
      run.heightM = Math.floor(run.highestY * 0.4);
      run.score = Math.max(run.score, run.heightM);
    }

    // Live Rival Altitude Flag crossed!
    if (run.rivalHeightM > 0 && !run.rivalBeaten && run.heightM > run.rivalHeightM) {
      run.rivalBeaten = true;
      run.confettiFired = true;
      run.events.push({ type: 'rival_beaten' });
      run.popups.push({ x: run.w * 0.5, y: p.y + 34, text: `🚩 PASSED RIVAL (${run.rivalHeightM}m)!`, color: '#ffd678', life: 1.5 });
    }

    // Populate ahead & prune below camera
    populateDoodleWorld(run, run.cameraY + run.h + 420, rng);
    const cutoff = run.cameraY - 80;
    run.platforms = run.platforms.filter(pl => pl.y > cutoff);
    run.hazards = run.hazards.filter(hz => hz.alive && hz.y > cutoff);
    run.collectibles = run.collectibles.filter(c => !c.taken && c.y > cutoff);
    run.debris = run.debris.map(d => ({ ...d, x: d.x + d.vx * s, y: d.y + d.vy * s, vy: d.vy - 680 * s, rot: d.rot + 5 * s, life: d.life - s })).filter(d => d.life > 0);
    run.popups = run.popups.map(po => ({ ...po, y: po.y + 42 * s, life: po.life - s })).filter(po => po.life > 0);

    // Fell below bottom edge -> Game Over!
    if (p.y < run.cameraY - 36) {
      run.status = 'over';
      run.events.push({ type: 'fall' });
    }
    return run;
  }

  /* ============================================================================
   * 6. PUBLIC ENGINE API EXPORT (Node Tests + Browser)
   * ========================================================================== */

  const api = {
    STORAGE_KEY,
    BIRD_BIOMES,
    DOODLE_BIOMES,
    BIRD_POWERUPS,
    PLATFORM_TYPES,
    FEVER_TIERS,
    FLEET_TIERS,
    PRESTIGE_TREE,
    HERO_SKINS,
    TOKEN_UPGRADES,
    createInitialState,
    restoreState,
    encodeSave,
    decodeSave,
    encodeArcadeRival,
    decodeArcadeRival,
    buildShareCard,
    formatCoins,
    computeTokenBonuses,
    computePrestigeBonuses,
    getTokenUpgradeCost,
    buyTokenUpgrade,
    unlockOrEquipSkin,
    canBuyPrestigeNode,
    buyPrestigeNode,
    getPotentialPearls,
    getClaimablePearls,
    ascendHarbor,
    awardArcadeRun,
    getFeverTier,
    getTierCost,
    getBulkCost,
    getMaxAffordable,
    getGrossCps,
    getBarnacleDrain,
    getNetCps,
    getTapPower,
    tapChest,
    buyFleetTier,
    spawnGoldenBuoy,
    claimGoldenBuoy,
    spawnBarnacle,
    tapBarnacle,
    tickClicker,
    calculateOfflineEarnings,
    createBlitz,
    getBlitzCps,
    tapBlitz,
    buyBlitzTier,
    tickBlitz,
    birdBiomeFor,
    createBirdRun,
    spawnBirdGate,
    flapBird,
    stepBirdRun,
    doodleBiomeFor,
    createDoodleRun,
    fireDoodleShot,
    stepDoodleRun
  };

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
    return;
  }
  scope.CastwardArcade = api;

  /* ============================================================================
   * 7. BROWSER UI & 60FPS CANVAS MOUNT (AUTO-MOUNTS ON /play/)
   * ========================================================================== */

  if (typeof document === 'undefined') return;

  function boot() {
    const root = document.querySelector('[data-cast-game]');
    const modeBar = document.getElementById('cc-mode-bar');
    const fishStage = document.getElementById('cc-stage');
    const mount = document.getElementById('cc-arcade-root');
    if (!root || !modeBar || !fishStage || !mount) return;

    const esc = x => String(x).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const EG = scope.CastwardEndgame || null;

    // Load saved arcade state & calculate offline earnings
    let rawSaved = null;
    try { rawSaved = JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null'); } catch {}
    let state = restoreState(rawSaved, Date.now());
    let rawEg = null;
    if (EG) { try { rawEg = JSON.parse(localStorage.getItem(EG.ENDGAME_STORAGE_KEY) || 'null'); } catch {} }
    let endgame = EG ? EG.restoreEndgame(rawEg, Date.now()) : null;
    let offlineNote = rawSaved ? calculateOfflineEarnings(state, Date.now() - state.lastSavedAt) : { cappedSec: 0, coinsEarned: 0, capHours: 12 };
    if (offlineNote.coinsEarned > 0) {
      state.coins += offlineNote.coinsEarned;
      state.runCoins += offlineNote.coinsEarned;
      state.lifetimeCoins += offlineNote.coinsEarned;
    }

    const persist = () => {
      state.lastSavedAt = Date.now();
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify({ ...state, goldenBuoys: [] })); } catch {}
      if (EG && endgame) {
        endgame.lastUpdatedAt = Date.now();
        try { localStorage.setItem(EG.ENDGAME_STORAGE_KEY, JSON.stringify(endgame)); } catch {}
      }
    };

    // Parse ?rival= Arcade Ghost challenge
    let rival = null;
    try {
      const rTok = new URLSearchParams(window.location.search).get('rival');
      const dec = decodeArcadeRival(rTok);
      if (dec) rival = { ...dec, birdBeaten: false, doodleBeaten: false };
    } catch {}

    // Procedural Web Audio Synth
    let audioCtx = null;
    let soundOn = true;
    try { if (localStorage.getItem('castward-arcade-sound') === 'off') soundOn = false; } catch {}
    const playTone = (freq, dur = 0.09, type = 'triangle', vol = 0.09, slideTo = 0) => {
      if (!soundOn) return;
      try {
        audioCtx = audioCtx || new (window.AudioContext || window.webkitAudioContext)();
        if (audioCtx.state === 'suspended') audioCtx.resume();
        const o = audioCtx.createOscillator(), g = audioCtx.createGain(), t0 = audioCtx.currentTime;
        o.type = type;
        o.frequency.setValueAtTime(freq, t0);
        if (slideTo > 0) o.frequency.exponentialRampToValueAtTime(slideTo, t0 + dur);
        g.gain.setValueAtTime(vol, t0);
        g.gain.exponentialRampToValueAtTime(0.0008, t0 + dur);
        o.connect(g).connect(audioCtx.destination);
        o.start(t0);
        o.stop(t0 + dur + 0.02);
      } catch {}
    };
    const playFanfare = () => [523.25, 659.25, 783.99, 1046.5].forEach((f, i) => setTimeout(() => playTone(f, 0.14, 'triangle', 0.1), i * 65));

    // Active mode & runtime state
    let mode = 'fishing'; // fishing | bird | doodle | clicker
    let clickerSub = 'empire'; // empire | tree | shop | worlds | relics | market | pass | save
    let buyQty = 1;
    let blitz = null;
    let birdRun = createBirdRun(state, 760, 430, rival ? rival.gates : 0);
    let doodleRun = createDoodleRun(state, 460, 520, rival ? rival.heightM : 0);
    let birdPerks = EG ? EG.createRunPerks() : null;
    let doodlePerks = EG ? EG.createRunPerks() : null;
    let birdDraft = null, doodleDraft = null;
    let birdNextDraftGate = 12, doodleNextDraftM = 800;
    let birdBoss = null, birdNextBossGate = 25, birdBossKills = 0, birdShotCd = 0, birdBolts = [];
    let doodleBoss = null, doodleNextBossM = 2000, doodleBossKills = 0;
    let marketTickAcc = 0;
    let questsOpen = false;
    let birdHold = false;
    const haptic = (ms = 10) => { try { if (navigator.vibrate) navigator.vibrate(ms); } catch {} };
    let keys = { left: false, right: false };
    let pointerAimX = null;
    let chestScale = 1, chestVel = 0;
    let clickSparks = [], clickFloaters = [], clickRings = [], confetti = [];
    let lastAwardBanner = '';
    let toastTimer = 0;

    function fireConfetti(w, h) {
      const cols = ['#f3cf7a', '#7ef0b8', '#ff7b54', '#6cd8ff', '#fff3c4'];
      for (let i = 0; i < 84; i++) {
        confetti.push({
          x: w * (0.2 + Math.random() * 0.6),
          y: h * 0.3,
          vx: (Math.random() - 0.5) * 340,
          vy: -130 - Math.random() * 240,
          rot: Math.random() * TAU,
          vr: (Math.random() - 0.5) * 11,
          col: cols[i % cols.length],
          sz: 5 + Math.random() * 5,
          life: 1.5 + Math.random() * 0.8
        });
      }
    }

    function showBannerToast(msg) {
      const el = document.getElementById('ca-toast');
      if (!el) return;
      el.textContent = msg;
      el.hidden = false;
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => { el.hidden = true; }, 2800);
    }

    function copyShare() {
      const card = buildShareCard(state, window.location.origin || 'https://castward.app');
      const done = () => showBannerToast('⚔️ Copied Viral Share Card + ?rival= Ghost Link!');
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(card.text).then(done).catch(() => showBannerToast(card.summary));
      } else {
        showBannerToast(card.summary);
      }
    }

    function getSkin() {
      return HERO_SKINS.find(s => s.id === state.equippedSkin) || HERO_SKINS[0];
    }

    function updateModeBarMeta() {
      const tokEl = document.getElementById('ca-wallet-tokens');
      if (tokEl) tokEl.textContent = String(state.goldenTokens);
      const rushEl = document.getElementById('ca-rush-pill');
      if (rushEl) {
        const active = state.arcadeRush && state.arcadeRush.remainingSec > 0 && state.arcadeRush.mult > 1;
        rushEl.hidden = !active;
        if (active) rushEl.textContent = `🔥 ${state.arcadeRush.mult}x RUSH (${Math.ceil(state.arcadeRush.remainingSec)}s)`;
      }
      modeBar.querySelectorAll('[data-arcade-mode]').forEach(btn => {
        const active = btn.dataset.arcadeMode === mode;
        btn.setAttribute('aria-pressed', String(active));
        btn.classList.toggle('active', active);
      });
    }

    function renderRivalStrip() {
      const host = document.getElementById('ca-rival-strip');
      if (!host) return;
      if (!rival) { host.hidden = true; return; }
      host.hidden = false;
      const beatenAll = rival.birdBeaten && rival.doodleBeaten;
      host.classList.toggle('won', beatenAll);
      host.innerHTML = `<span class="ca-rival-badge">${beatenAll ? '🏆 RIVAL CRUSHED' : '⚔️ ARCADE RIVAL'}</span>
        <span><b>${esc(rival.name)}</b>: 🐦 ${rival.gates} Gates ${rival.birdBeaten ? '✓' : ''} · 🚀 ${rival.heightM}m ${rival.doodleBeaten ? '✓' : ''} · 🍪 ${formatCoins(rival.coins)}</span>
        <button type="button" class="ca-mini-btn" data-jump-mode="bird">Race Bird Ghost</button>
        <button type="button" class="ca-mini-btn" data-jump-mode="doodle">Climb Flag</button>
        <button type="button" class="ca-mini-x" data-dismiss-rival aria-label="Dismiss rival">×</button>`;
    }

    function resetBirdRun() {
      birdRun = createBirdRun(state, 760, 430, rival ? rival.gates : 0);
      birdPerks = EG ? EG.createRunPerks() : null;
      birdDraft = null;
      birdNextDraftGate = 12;
      birdBoss = null;
      birdNextBossGate = 25;
      birdBossKills = 0;
      birdShotCd = 0;
      birdBolts = [];
      lastAwardBanner = '';
      renderDraftHost();
    }

    function resetDoodleRun() {
      doodleRun = createDoodleRun(state, 460, 520, rival ? rival.heightM : 0);
      doodlePerks = EG ? EG.createRunPerks() : null;
      doodleDraft = null;
      doodleNextDraftM = 800;
      doodleBoss = null;
      doodleNextBossM = 2000;
      doodleBossKills = 0;
      lastAwardBanner = '';
      renderDraftHost();
    }

    function renderPinnedBar() {
      const host = document.getElementById('ca-eg-pinned-host');
      if (host && EG && endgame) host.innerHTML = EG.renderPinnedQuestStrip(endgame, questsOpen);
    }

    function renderDraftHost() {
      const bHost = document.getElementById('ca-bird-draft');
      const dHost = document.getElementById('ca-doodle-draft');
      if (bHost && EG) bHost.innerHTML = birdDraft ? EG.renderDraftOverlay(birdDraft, birdPerks, state.goldenTokens) : '';
      if (dHost && EG) dHost.innerHTML = doodleDraft ? EG.renderDraftOverlay(doodleDraft, doodlePerks, state.goldenTokens) : '';
    }

    function pickActiveDraftPerk(perkId) {
      if (!EG) return;
      if (mode === 'bird' && birdDraft) {
        const res = EG.applyPerkChoice(birdPerks, perkId);
        if (res.ok) {
          birdPerks = res.perks;
          birdDraft = null;
          playFanfare();
          if (res.evolvedNow.length) {
            fireConfetti(birdRun.w, birdRun.h);
            showBannerToast(`👑 GOD-SYNERGY EVOLVED: ${res.evolvedNow.map(s => s.icon + ' ' + s.name).join(', ')}!`);
          }
          renderDraftHost();
        }
      } else if (mode === 'doodle' && doodleDraft) {
        const res = EG.applyPerkChoice(doodlePerks, perkId);
        if (res.ok) {
          doodlePerks = res.perks;
          doodleDraft = null;
          playFanfare();
          if (res.evolvedNow.length) {
            fireConfetti(doodleRun.w, doodleRun.h);
            showBannerToast(`👑 GOD-SYNERGY EVOLVED: ${res.evolvedNow.map(s => s.icon + ' ' + s.name).join(', ')}!`);
          }
          renderDraftHost();
        }
      }
    }

    function buildMountSkeleton() {
      mount.innerHTML = `
        <div class="ca-toast" id="ca-toast" hidden role="status" aria-live="polite"></div>
        <div id="ca-eg-pinned-host"></div>
        <div class="ca-rival-strip" id="ca-rival-strip" hidden></div>
        <div class="ca-panel" data-pane="bird" hidden>
          <div class="ca-hud-top">
            <div><strong class="ca-title">🐦 Kingfisher Plunge</strong> <span class="ca-sub">Space / Click to flap · Hold glide · 12g Perk Draft · 25g Multi-Phase Boss · GRAZE! +3x</span></div>
            <div class="ca-hud-stats"><span id="ca-bird-hud">Gates: 0 · Best: ${state.bestBirdGates}</span><button type="button" class="ca-mini-btn" data-share-arcade>⚔️ Share</button><button type="button" class="ca-mini-btn" data-toggle-sound>${soundOn ? '🔊 Sound' : '🔇 Muted'}</button></div>
          </div>
          <div class="ca-canvas-wrap ca-rel"><canvas id="ca-bird-cv" width="760" height="430" tabindex="0" aria-label="Kingfisher Plunge bird flyer canvas. Press Space or click to flap."></canvas><div id="ca-bird-draft"></div></div>
        </div>
        <div class="ca-panel" data-pane="doodle" hidden>
          <div class="ca-hud-top">
            <div><strong class="ca-title">🚀 Salmon Ladder Leap</strong> <span class="ca-sub">A/D, Arrows, Mouse or Drag (wrap-around) · Click/Up shoots · 800m Perk Draft · 2,000m Active Boss</span></div>
            <div class="ca-hud-stats"><span id="ca-doodle-hud">Height: 0m · Best: ${state.bestDoodleHeight}m</span><button type="button" class="ca-mini-btn" data-share-arcade>⚔️ Share</button><button type="button" class="ca-mini-btn" data-toggle-sound>${soundOn ? '🔊 Sound' : '🔇 Muted'}</button></div>
          </div>
          <div class="ca-doodle-wrap ca-rel"><canvas id="ca-doodle-cv" width="460" height="520" tabindex="0" aria-label="Salmon Ladder Leap vertical climber canvas."></canvas><div id="ca-doodle-draft"></div></div>
        </div>
        <div class="ca-panel" data-pane="clicker" hidden>
          <div class="ca-hud-top">
            <div><strong class="ca-title">🦀 Harbor Charter Clicker 3.0 + Endgame Hub</strong> <span class="ca-sub">4 Eras · 6-Asset Market · 3-Slot Expeditions · 36-Relic Codex · 10 Worlds &amp; 50-Tier Pass</span></div>
            <div class="ca-hud-stats">
              <button type="button" class="ca-sub-btn active" data-csub="empire">🦀 Empire</button>
              <button type="button" class="ca-sub-btn" data-csub="worlds">🗺️ 10 Worlds</button>
              <button type="button" class="ca-sub-btn" data-csub="relics">🏛️ 36 Relics</button>
              <button type="button" class="ca-sub-btn" data-csub="market">📈 Market &amp; Exp</button>
              <button type="button" class="ca-sub-btn" data-csub="pass">🎯 50-Tier Pass</button>
              <button type="button" class="ca-sub-btn" data-csub="tree">🌳 12-Node Tree</button>
              <button type="button" class="ca-sub-btn" data-csub="shop">🪙 Shop &amp; Skins</button>
              <button type="button" class="ca-sub-btn" data-csub="save">💾 Save</button>
              <button type="button" class="ca-mini-btn" data-share-arcade>⚔️ Share</button>
            </div>
          </div>
          <div id="ca-offline-bar" class="ca-offline" hidden></div>
          <div id="ca-clicker-body"></div>
        </div>`;
      renderPinnedBar();
      renderRivalStrip();
    }

    function renderClickerBody() {
      const host = document.getElementById('ca-clicker-body');
      const offEl = document.getElementById('ca-offline-bar');
      if (!host) return;

      if (offEl) {
        if (offlineNote && offlineNote.coinsEarned > 0) {
          offEl.hidden = false;
          offEl.innerHTML = `<span>⛵ Offline Harbor Haul (${Math.floor(offlineNote.cappedSec / 60)}m · cap ${offlineNote.capHours}h): <b>+${formatCoins(offlineNote.coinsEarned)} coins</b> collected!</span><button type="button" class="ca-mini-btn" data-close-offline>Nice</button>`;
        } else {
          offEl.hidden = true;
        }
      }

      mount.querySelectorAll('[data-csub]').forEach(b => b.classList.toggle('active', b.dataset.csub === clickerSub));

      if (clickerSub === 'empire') {
        const netCps = blitz ? getBlitzCps(blitz) : getNetCps(state);
        const grossCps = blitz ? getBlitzCps(blitz) : getGrossCps(state);
        const claimable = getClaimablePearls(state);
        const drain = Math.round(getBarnacleDrain(state.barnacles) * 100);
        const rushStr = state.arcadeRush.remainingSec > 0 && state.arcadeRush.mult > 1
          ? `🔥 ${state.arcadeRush.mult}x Arcade Rush (${Math.ceil(state.arcadeRush.remainingSec)}s)`
          : 'Play Bird / Doodle for 2x–5x Rush';

        const tierRows = FLEET_TIERS.map((t, idx) => {
          const owned = blitz ? (blitz.tiers[t.id] || 0) : (state.tiers[t.id] || 0);
          const bank = blitz ? blitz.coins : state.coins;
          const cnt = blitz ? 1 : (buyQty === 'max' ? Math.max(1, getMaxAffordable(t, owned, bank)) : buyQty);
          const cost = blitz ? getTierCost(t, owned) : getBulkCost(t, owned, cnt);
          const can = bank >= cost && (!blitz || !blitz.finished);
          return `<button type="button" class="ca-tier ${can ? 'can' : ''}" data-buy-tier="${t.id}" ${can ? '' : 'disabled'}>
            <div><b>#${idx + 1} ${esc(t.name)}</b><span>${esc(t.note)} · +${formatCoins(t.baseCps)}/s each</span></div>
            <div class="ca-tier-r"><em>x${owned}</em><strong>${formatCoins(cost)}</strong></div>
          </button>`;
        }).join('');

        host.innerHTML = `
          <div class="ca-click-grid">
            <div class="ca-click-left">
              <div class="ca-kpi-row">
                <div><span>${blitz ? 'Blitz Coins' : 'Harbor Coins'}</span><b id="ca-kpi-coins">${formatCoins(blitz ? blitz.coins : state.coins)}</b></div>
                <div><span>Net Coins/s</span><b id="ca-kpi-cps">${formatCoins(netCps)}/s</b></div>
                <div><span>Captain Pearls</span><b>🦪 ${state.pearls} (+${state.pearls * 10}%)</b></div>
                <div><span>Golden Tokens</span><b>🪙 ${state.goldenTokens}</b></div>
              </div>
              <div class="ca-rush-strip">
                <span id="ca-rush-status">${rushStr}</span>
                <div>
                  ${blitz
                    ? `<button type="button" class="ca-mini-btn" data-exit-blitz>Exit 60s Blitz</button>`
                    : `<button type="button" class="ca-mini-btn" data-start-blitz>⏱️ 60s Blitz (Best: ${formatCoins(state.bestBlitzCoins)})</button>`}
                  <button type="button" class="ca-mini-btn" data-dividend title="Convert 500 Harbor Coins into +150 Cast & Catch Tackle Coins">🎣 +150 Tackle Coins</button>
                </div>
              </div>
              <div class="ca-click-canvas-wrap"><canvas id="ca-clicker-cv" width="520" height="350" tabindex="0" aria-label="Golden Tackle Chest clicker canvas. Tap chest, Golden Buoys, and Barnacles."></canvas></div>
              <div class="ca-click-actions">
                <button type="button" class="ca-primary-btn" data-tap-chest>🦀 Tap Golden Chest</button>
                ${!blitz && state.barnacles.length ? `<button type="button" class="ca-warn-btn" data-pop-barn>🐚 Scrape Barnacle (${state.barnacles.length} · -${drain}% CPS)</button>` : ''}
                ${!blitz ? `<button type="button" class="ca-prestige-btn" data-ascend ${claimable > 0 ? '' : 'disabled'}>🦪 ${claimable > 0 ? `Ascend (+${claimable} Pearls)` : 'Ascend at 100K Lifetime'}</button>` : ''}
              </div>
            </div>
            <div class="ca-click-right">
              <div class="ca-tiers-head">
                <h3>${blitz ? '⚡ Blitz Fleet (8x Speed)' : '10 Harbor Fleet Tiers'}</h3>
                ${!blitz ? `<div class="ca-qty">${[1, 10, 'max'].map(q => `<button type="button" class="${buyQty === q ? 'active' : ''}" data-qty="${q}">${q === 'max' ? 'MAX' : 'x' + q}</button>`).join('')}</div>` : ''}
              </div>
              <div class="ca-tiers-list" id="ca-tiers-list">${tierRows}</div>
              <p class="cc-small">Gross CPS: ${formatCoins(grossCps)}/s · Lifetime: ${formatCoins(state.lifetimeCoins)} · Barnacles Popped: ${state.barnaclesPopped}</p>
            </div>
          </div>`;
      } else if (clickerSub === 'tree') {
        const claimable = getClaimablePearls(state);
        const nodesHtml = PRESTIGE_TREE.map(n => {
          const owned = state.prestigeNodes.includes(n.id);
          const ready = canBuyPrestigeNode(state, n.id);
          const reqNames = n.requires.map(id => (PRESTIGE_TREE.find(x => x.id === id) || {}).name).join(' + ');
          return `<div class="ca-node ${owned ? 'owned' : ready ? 'ready' : 'locked'}">
            <span class="ca-node-branch">${esc(n.branch)}</span>
            <b>${owned ? '✓ ' : ''}${esc(n.name)}</b>
            <p>${esc(n.desc)}</p>
            ${reqNames ? `<small>Requires: ${esc(reqNames)}</small>` : '<small>Root Node</small>'}
            <button type="button" data-buy-node="${n.id}" ${ready ? '' : 'disabled'}>${owned ? 'Unlocked' : `Unlock · 🦪 ${n.cost}`}</button>
          </div>`;
        }).join('');
        host.innerHTML = `
          <div class="ca-sub-header">
            <div><h3>🌳 12-Node Captain Prestige Skill Tree (${state.prestigeNodes.length}/12)</h3><p>Unspent Captain Pearls: <b>🦪 ${state.pearls}</b> (each unspent pearl also grants +10% CPS &amp; Tap Power). Claimable on next Ascension: <b>+${claimable}</b>.</p></div>
            <button type="button" class="ca-prestige-btn" data-ascend ${claimable > 0 ? '' : 'disabled'}>🦪 ${claimable > 0 ? `Ascend Harbor (+${claimable} Pearls)` : 'Need 100K Lifetime Coins'}</button>
          </div>
          <div class="ca-tree-grid">${nodesHtml}</div>`;
      } else if (clickerSub === 'shop') {
        const upgHtml = TOKEN_UPGRADES.map(u => {
          const lv = state.tokenUpgrades[u.id] || 0;
          const maxed = lv >= u.maxLv;
          const cost = getTokenUpgradeCost(u.id, lv);
          const can = !maxed && state.goldenTokens >= cost;
          return `<div class="ca-shop-card">
            <b>${u.icon} ${esc(u.name)} <em>Lv ${lv}/${u.maxLv}</em></b>
            <p>${esc(u.desc)}</p>
            <button type="button" data-buy-tok-up="${u.id}" ${can ? '' : 'disabled'}>${maxed ? 'MAXED ✓' : `Upgrade · 🪙 ${cost}`}</button>
          </div>`;
        }).join('');
        const skinHtml = HERO_SKINS.map(sk => {
          const unlocked = state.unlockedSkins.includes(sk.id);
          const eq = state.equippedSkin === sk.id;
          const can = unlocked || state.goldenTokens >= sk.cost;
          return `<div class="ca-skin-card ${eq ? 'eq' : ''}">
            <div class="ca-skin-swatch" style="background:linear-gradient(135deg,${sk.primary},${sk.secondary})">${sk.icon}</div>
            <b>${esc(sk.name)}</b>
            <button type="button" data-skin="${sk.id}" ${can && !eq ? '' : 'disabled'}>${eq ? 'Equipped ✓' : unlocked ? 'Equip' : `Unlock · 🪙 ${sk.cost}`}</button>
          </div>`;
        }).join('');
        host.innerHTML = `
          <div class="ca-sub-header">
            <div><h3>🪙 Shared Golden Arcade Token Shop</h3><p>Wallet: <b>🪙 ${state.goldenTokens} Golden Tokens</b> (earn +1 every 5 Bird Gates &amp; 500m Doodle Climb!).</p></div>
          </div>
          <div class="ca-shop-grid">${upgHtml}</div>
          <h3 class="ca-skins-title">🎨 8 Unlockable Hero Skins (Active in Bird, Doodle &amp; Clicker!)</h3>
          <div class="ca-skins-grid">${skinHtml}</div>`;
      } else if (clickerSub === 'worlds' && EG && endgame) {
        host.innerHTML = EG.renderWorldMapPanel(endgame);
      } else if (clickerSub === 'relics' && EG && endgame) {
        host.innerHTML = EG.renderRelicCodexPanel(endgame);
      } else if (clickerSub === 'market' && EG && endgame) {
        host.innerHTML = EG.renderMarketExpeditionsPanel(endgame, state.coins, state.tiers, state.lifetimeCoins, Date.now());
      } else if (clickerSub === 'pass' && EG && endgame) {
        host.innerHTML = EG.renderMasteryPassPanel(endgame);
      } else {
        const card = buildShareCard(state, window.location.origin || 'https://castward.app');
        host.innerHTML = `
          <div class="ca-save-box">
            <h3>💾 Base64 Save Export / Import &amp; 1-Click Rival Share Card</h3>
            <p>Your tri-arcade scorecard: <b>${esc(card.summary)}</b></p>
            <div class="ca-save-btns">
              <button type="button" class="ca-primary-btn" data-share-arcade>⚔️ Copy Viral Share Card + ?rival= Link</button>
              <button type="button" class="ca-mini-btn" data-export-save>Export Base64 Save</button>
              <button type="button" class="ca-mini-btn" data-import-save>Import Base64 Save</button>
            </div>
            <textarea id="ca-save-text" rows="3" placeholder="Click Export to generate your Base64 backup code, or paste one here to restore..."></textarea>
            <p id="ca-save-msg" class="cc-small"></p>
          </div>`;
      }
    }

    function setMode(nextMode) {
      mode = nextMode;
      const isFishing = mode === 'fishing';
      fishStage.hidden = !isFishing;
      mount.hidden = isFishing;
      mount.querySelectorAll('[data-pane]').forEach(el => { el.hidden = el.dataset.pane !== mode; });
      if (mode === 'bird') {
        resetBirdRun();
      } else if (mode === 'doodle') {
        resetDoodleRun();
      } else if (mode === 'clicker') {
        renderClickerBody();
      }
      renderPinnedBar();
      updateModeBarMeta();
    }

    buildMountSkeleton();
    updateModeBarMeta();
    // If URL has an Arcade ?rival= payload, highlight rival strip & switch straight to Bird mode or show banner!
    if (rival) {
      const topRival = document.getElementById('cc-ghost-banner');
      if (topRival) {
        topRival.hidden = false;
        topRival.innerHTML = `<span class="cc-ghost-badge">⚔️ ARCADE RIVAL</span><span class="cc-ghost-msg"><b>${esc(rival.name)}</b>: 🐦 ${rival.gates} Gates · 🚀 ${rival.heightM}m · 🍪 ${formatCoins(rival.coins)}</span><button type="button" class="cc-ghost-cta" data-arcade-mode-jump="bird">Race Bird Ghost</button><button type="button" class="cc-ghost-cta" data-arcade-mode-jump="doodle">Climb Altitude Flag</button>`;
        topRival.addEventListener('click', e => {
          const j = e.target.closest('[data-arcade-mode-jump]');
          if (j) setMode(j.dataset.arcadeModeJump);
        });
      }
    }

    /* ---------- Mode bar & UI events ---------- */
    modeBar.addEventListener('click', e => {
      const mb = e.target.closest('[data-arcade-mode]');
      if (mb) { setMode(mb.dataset.arcadeMode); return; }
      if (e.target.closest('[data-share-arcade]')) copyShare();
    });

    mount.addEventListener('click', e => {
      const t = e.target;
      if (t.closest('[data-share-arcade]')) { copyShare(); return; }
      if (t.closest('[data-toggle-sound]')) {
        soundOn = !soundOn;
        try { localStorage.setItem('castward-arcade-sound', soundOn ? 'on' : 'off'); } catch {}
        mount.querySelectorAll('[data-toggle-sound]').forEach(b => { b.textContent = soundOn ? '🔊 Sound' : '🔇 Muted'; });
        if (soundOn) playTone(660, 0.1);
        return;
      }
      const jm = t.closest('[data-jump-mode]');
      if (jm) { setMode(jm.dataset.jumpMode); return; }
      const egOpen = t.closest('[data-eg-open]');
      if (egOpen) { clickerSub = egOpen.dataset.egOpen; setMode('clicker'); return; }
      if (t.closest('[data-eg-toggle-quests]')) { questsOpen = !questsOpen; haptic(8); renderPinnedBar(); return; }
      if (t.closest('[data-ca-full]')) {
        const on = !mount.classList.contains('ca-fullview');
        mount.classList.toggle('ca-fullview', on);
        document.documentElement.classList.toggle('cc-lock', on);
        haptic(10);
        return;
      }
      const egPick = t.closest('[data-eg-pick-perk]');
      if (egPick) { pickActiveDraftPerk(egPick.dataset.egPickPerk); return; }
      if (t.closest('[data-eg-reroll-draft]') && EG && state.goldenTokens >= 1) {
        state.goldenTokens -= 1;
        if (mode === 'bird' && birdDraft) birdDraft = { ...birdDraft, choices: EG.rollPerkDraft(birdPerks), rerolled: true };
        if (mode === 'doodle' && doodleDraft) doodleDraft = { ...doodleDraft, choices: EG.rollPerkDraft(doodlePerks), rerolled: true };
        playTone(760, 0.08);
        persist(); updateModeBarMeta(); renderDraftHost();
        return;
      }
      const qClaim = t.closest('[data-eg-claim-quest]');
      if (qClaim && EG && endgame) {
        const res = EG.claimQuest(endgame, qClaim.dataset.egClaimQuest);
        if (res.ok) {
          endgame = res.endgame;
          state.goldenTokens += res.reward.tokens;
          state.totalTokensEarned += res.reward.tokens;
          playFanfare();
          showBannerToast(`🎯 Quest Claimed! +${res.reward.xp} XP · +${res.reward.tokens}🪙 · +1 ${res.reward.crate.toUpperCase()} Crate`);
          persist(); renderPinnedBar(); updateModeBarMeta();
          if (mode === 'clicker') renderClickerBody();
        }
        return;
      }
      const wBtn = t.closest('[data-eg-world]');
      if (wBtn && EG && endgame) {
        const wid = Number(wBtn.dataset.egWorld);
        if (EG.isWorldUnlocked(endgame, wid)) {
          endgame.selectedWorld = wid;
          playTone(720, 0.09);
          persist(); renderPinnedBar(); renderClickerBody();
        }
        return;
      }
      const ascBtn = t.closest('[data-eg-asc]');
      if (ascBtn && EG && endgame) {
        const a = Number(ascBtn.dataset.egAsc);
        if (a <= EG.getMaxUnlockedAscension(endgame)) {
          endgame.selectedAscension = a;
          playTone(620, 0.09);
          persist(); renderPinnedBar(); renderClickerBody();
        }
        return;
      }
      const crBtn = t.closest('[data-eg-open-crate]');
      if (crBtn && EG && endgame) {
        const res = EG.openRelicCrate(endgame, crBtn.dataset.egOpenCrate);
        if (res.ok) {
          endgame = EG.recordQuestProgress(res.endgame, 'open_crates', 1);
          playFanfare();
          showBannerToast(`🏛️ ${res.isNew ? 'NEW RELIC!' : 'DUPLICATE SHARDS!'} ${res.relic.icon} ${res.relic.name} (${res.relic.rarity.toUpperCase()}) · +${res.shardGain} 💎 Shards`);
          persist(); renderPinnedBar(); renderClickerBody();
        }
        return;
      }
      const stBtn = t.closest('[data-eg-star]');
      if (stBtn && EG && endgame) {
        const res = EG.upgradeRelicStar(endgame, stBtn.dataset.egStar);
        if (res.ok) {
          endgame = res.endgame;
          playFanfare();
          showBannerToast(`⭐ Upgraded Relic to ★${res.newStars}!`);
          persist(); renderClickerBody();
        }
        return;
      }
      const mBuy = t.closest('[data-eg-buy]');
      if (mBuy && EG && endgame) {
        const [aid, qStr] = mBuy.dataset.egBuy.split(':');
        const res = EG.buyMarketAsset(endgame.market, aid, Number(qStr), state.coins);
        if (res.ok) {
          state.coins -= res.spent;
          endgame.market = res.market;
          playTone(640, 0.08);
          persist(); renderClickerBody();
        }
        return;
      }
      const mSell = t.closest('[data-eg-sell]');
      if (mSell && EG && endgame) {
        const rBon = EG.computeRelicBonuses(endgame);
        const res = EG.sellMarketAsset(endgame.market, mSell.dataset.egSell, 'all', rBon.marketBonus);
        if (res.ok) {
          state.coins += res.proceeds; state.runCoins += res.proceeds; state.lifetimeCoins += res.proceeds;
          state.goldenTokens += res.bonusTokens; state.totalTokensEarned += res.bonusTokens;
          endgame.market = res.market;
          if (res.profit > 0) endgame = EG.recordQuestProgress(endgame, 'market_profit', res.profit);
          playFanfare();
          showBannerToast(`📈 Sold ${mSell.dataset.egSell}: +${formatCoins(res.proceeds)} coins (${res.profit >= 0 ? '+' : ''}${res.profit} P&L${res.bonusTokens ? ` · +${res.bonusTokens}🪙` : ''})`);
          persist(); renderPinnedBar(); updateModeBarMeta(); renderClickerBody();
        }
        return;
      }
      const eStart = t.closest('[data-eg-exp-start]');
      if (eStart && EG && endgame) {
        const [sIdx, tid] = eStart.dataset.egExpStart.split(':');
        const res = EG.startExpedition(endgame, Number(sIdx), tid, Date.now());
        if (res.ok) { endgame = res.endgame; playTone(700, 0.09); persist(); renderClickerBody(); }
        return;
      }
      const eClaim = t.closest('[data-eg-exp-claim]');
      if (eClaim && EG && endgame) {
        const res = EG.claimExpedition(endgame, Number(eClaim.dataset.egExpClaim), Date.now());
        if (res.ok) {
          endgame = EG.recordQuestProgress(res.endgame, 'expeditions', 1);
          state.goldenTokens += res.tokens; state.totalTokensEarned += res.tokens;
          playFanfare();
          showBannerToast(`🧭 Expedition Loot: +1 ${res.crateRarity.toUpperCase()} Crate · +${res.tokens}🪙 · +${res.shards}💎`);
          persist(); renderPinnedBar(); updateModeBarMeta(); renderClickerBody();
        }
        return;
      }
      const pClaim = t.closest('[data-eg-pass]');
      if (pClaim && EG && endgame) {
        const res = EG.claimPassTier(endgame, Number(pClaim.dataset.egPass));
        if (res.ok) {
          endgame = res.endgame;
          state.goldenTokens += res.reward.tokens; state.totalTokensEarned += res.reward.tokens;
          playFanfare();
          showBannerToast(`🎖️ Mastery Pass Lv.${res.reward.tier} Claimed! +${res.reward.tokens}🪙 · +1 ${res.reward.crate.toUpperCase()} Crate`);
          persist(); renderPinnedBar(); updateModeBarMeta(); renderClickerBody();
        }
        return;
      }
      if (t.closest('[data-dismiss-rival]')) { rival = null; renderRivalStrip(); return; }
      if (t.closest('[data-close-offline]')) { offlineNote = null; renderClickerBody(); return; }

      const sub = t.closest('[data-csub]');
      if (sub) { clickerSub = sub.dataset.csub; renderClickerBody(); return; }

      const qtyBtn = t.closest('[data-qty]');
      if (qtyBtn) { buyQty = qtyBtn.dataset.qty === 'max' ? 'max' : Number(qtyBtn.dataset.qty); renderClickerBody(); return; }

      const tierBtn = t.closest('[data-buy-tier]');
      if (tierBtn) {
        if (blitz) {
          blitz = buyBlitzTier(blitz, tierBtn.dataset.buyTier);
        } else {
          const r = buyFleetTier(state, tierBtn.dataset.buyTier, buyQty);
          if (r.bought > 0) { state = r.state; persist(); }
        }
        playTone(720, 0.08, 'triangle', 0.09, 980);
        renderClickerBody();
        return;
      }
      if (t.closest('[data-tap-chest]')) { doChestTap(); return; }
      if (t.closest('[data-pop-barn]') && state.barnacles.length) {
        const res = tapBarnacle(state, state.barnacles[0].id);
        state = res.state;
        playTone(res.popped ? 780 : 320, 0.09, 'sawtooth', 0.08);
        if (res.popped) showBannerToast(`🐚 Barnacle popped! +${formatCoins(res.reclaimed)} coins` + (res.bonusToken ? ' +1 🪙 Token!' : ''));
        persist(); renderClickerBody(); updateModeBarMeta();
        return;
      }
      if (t.closest('[data-ascend]')) {
        const res = ascendHarbor(state, Date.now());
        if (res.pearlsEarned > 0) {
          state = res.state;
          playFanfare();
          showBannerToast(`🦪 Harbor Ascended! +${res.pearlsEarned} Captain Pearls earned!`);
          persist(); renderClickerBody(); updateModeBarMeta();
        }
        return;
      }
      if (t.closest('[data-start-blitz]')) {
        blitz = createBlitz();
        playFanfare();
        renderClickerBody();
        return;
      }
      if (t.closest('[data-exit-blitz]')) { blitz = null; renderClickerBody(); return; }
      if (t.closest('[data-dividend]')) {
        if (state.coins >= 500 && window.CastwardPlay && typeof window.CastwardPlay.grant === 'function') {
          state.coins -= 500;
          window.CastwardPlay.grant(150);
          playFanfare();
          showBannerToast('🎣 Sent +150 Tackle Coins to Cast & Catch 5.0!');
          persist(); renderClickerBody();
        } else {
          showBannerToast('Need 500 Harbor Coins to wire +150 Tackle Coins!');
        }
        return;
      }
      const nodeBtn = t.closest('[data-buy-node]');
      if (nodeBtn) {
        const res = buyPrestigeNode(state, nodeBtn.dataset.buyNode);
        if (res.ok) { state = res.state; playFanfare(); persist(); renderClickerBody(); updateModeBarMeta(); }
        return;
      }
      const upBtn = t.closest('[data-buy-tok-up]');
      if (upBtn) {
        const res = buyTokenUpgrade(state, upBtn.dataset.buyTokUp);
        if (res.ok) { state = res.state; playFanfare(); persist(); renderClickerBody(); updateModeBarMeta(); }
        return;
      }
      const skBtn = t.closest('[data-skin]');
      if (skBtn) {
        const res = unlockOrEquipSkin(state, skBtn.dataset.skin);
        if (res.ok) { state = res.state; playTone(880, 0.12); persist(); renderClickerBody(); updateModeBarMeta(); }
        return;
      }
      if (t.closest('[data-export-save]')) {
        const ta = document.getElementById('ca-save-text'), msg = document.getElementById('ca-save-msg');
        const code = encodeSave(state);
        if (ta) ta.value = code;
        if (navigator.clipboard) navigator.clipboard.writeText(code).catch(() => {});
        if (msg) msg.textContent = '✓ Base64 backup code generated & copied!';
        return;
      }
      if (t.closest('[data-import-save]')) {
        const ta = document.getElementById('ca-save-text'), msg = document.getElementById('ca-save-msg');
        const res = decodeSave(ta ? ta.value : '');
        if (res.ok) { state = res.state; persist(); updateModeBarMeta(); if (msg) msg.textContent = '✓ Save restored cleanly!'; }
        else if (msg) msg.textContent = '⚠ ' + res.error;
      }
    });

    function doChestTap(px, py) {
      chestScale = 0.84;
      chestVel = 2.8;
      const x = px || 260, y = py || 168;
      if (blitz) {
        if (blitz.finished) return;
        const r = tapBlitz(blitz);
        blitz = r.state;
        playTone(440 + r.fever.mult * 10, 0.08);
        clickFloaters.push({ x, y: y - 16, text: `+${formatCoins(r.gained)}`, col: '#ffd678', life: 0.8 });
      } else {
        const r = tapChest(state, Math.random());
        let boosted = r.state;
        let gained = r.gained;
        if (EG && endgame) {
          const rBon = EG.computeRelicBonuses(endgame);
          const pBon = EG.computePassBonuses(endgame);
          const mult = rBon.clickMult * pBon.globalMult;
          if (mult > 1) {
            const extra = gained * (mult - 1);
            gained += extra;
            boosted = { ...boosted, coins: boosted.coins + extra, runCoins: boosted.runCoins + extra, lifetimeCoins: boosted.lifetimeCoins + extra };
          }
          endgame = EG.recordQuestProgress(endgame, 'chest_taps', 1);
        }
        state = boosted;
        playTone(r.isCrit ? 880 : 420 + r.fever.mult * 8, r.isCrit ? 0.13 : 0.08, r.isCrit ? 'triangle' : 'sine');
        clickFloaters.push({ x, y: y - 16, text: (r.isCrit ? 'CRIT! +' : '+') + formatCoins(gained), col: r.isCrit ? '#ffd678' : '#7ef0b8', life: 0.85 });
      }
      clickRings.push({ x: 260, y: 168, r: 44, maxR: 130, life: 0.34, col: getSkin().trail });
      for (let i = 0; i < 10; i++) {
        const a = Math.random() * TAU, sp = 70 + Math.random() * 140;
        clickSparks.push({ x, y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 30, col: getSkin().trail, life: 0.45 });
      }
    }

    /* ---------- Canvas Pointer & Keyboard Listeners ---------- */
    const birdCv = document.getElementById('ca-bird-cv');
    const doodleCv = document.getElementById('ca-doodle-cv');

    function handleBirdAction() {
      if (birdDraft) return;
      haptic(8);
      if (birdRun.status === 'over') {
        // 0.0s INSTANT RETRY!
        resetBirdRun();
        flapBird(birdRun);
        playTone(540, 0.07, 'triangle', 0.09, 760);
      } else {
        flapBird(birdRun);
        playTone(500, 0.07, 'triangle', 0.09, 700);
      }
    }

    birdCv.addEventListener('pointerdown', e => { e.preventDefault(); birdHold = true; handleBirdAction(); });
    window.addEventListener('pointerup', () => { birdHold = false; });

    doodleCv.addEventListener('pointerdown', e => {
      e.preventDefault();
      if (doodleDraft) return;
      if (doodleRun.status === 'over') {
        // 0.0s INSTANT RETRY!
        resetDoodleRun();
        playTone(620, 0.08);
        return;
      }
      const rect = doodleCv.getBoundingClientRect();
      pointerAimX = ((e.clientX - rect.left) / rect.width) * doodleRun.w;
      const pMod = EG && doodlePerks ? EG.computePerkModifiers(doodlePerks) : { shotCount: 1 };
      fireDoodleShot(doodleRun);
      if (pMod.shotCount >= 3) {
        doodleRun.shots.push({ x: doodleRun.player.x - 16, y: doodleRun.player.y + 12, vy: 760, r: 6, alive: true });
        doodleRun.shots.push({ x: doodleRun.player.x + 16, y: doodleRun.player.y + 12, vy: 760, r: 6, alive: true });
      }
      playTone(840, 0.06, 'sine', 0.07, 1180);
    });
    doodleCv.addEventListener('pointermove', e => {
      const rect = doodleCv.getBoundingClientRect();
      pointerAimX = ((e.clientX - rect.left) / rect.width) * doodleRun.w;
    });
    doodleCv.addEventListener('pointerleave', () => { pointerAimX = null; });

    mount.addEventListener('pointerdown', e => {
      const cv = e.target.closest('#ca-clicker-cv');
      if (!cv) return;
      const rect = cv.getBoundingClientRect();
      const x = ((e.clientX - rect.left) / rect.width) * 520;
      const y = ((e.clientY - rect.top) / rect.height) * 350;

      // Check Golden Buoys first
      if (!blitz) {
        for (const o of state.goldenBuoys) {
          if (Math.hypot(x - o.x * 520, y - o.y * 350) < 28) {
            const res = claimGoldenBuoy(state, o.id);
            if (res.claimed) {
              state = res.state;
              playFanfare();
              showBannerToast(`✨ ${res.claimed.label} active for ${res.claimed.durationSec}s!`);
              persist();
            }
            return;
          }
        }
        // Check Barnacles
        for (const b of state.barnacles) {
          const dist = 68 + b.dist * 96;
          const bx = 260 + Math.cos(b.angle) * dist, by = 168 + Math.sin(b.angle) * dist;
          if (Math.hypot(x - bx, y - by) < 24) {
            const res = tapBarnacle(state, b.id);
            state = res.state;
            playTone(res.popped ? 820 : 320, 0.08, 'sawtooth', 0.08);
            if (res.popped) clickFloaters.push({ x: bx, y: by - 14, text: `+${formatCoins(res.reclaimed)}`, col: '#ffd678', life: 1.0 });
            persist();
            return;
          }
        }
      }
      doChestTap(x, y);
    });

    window.addEventListener('keydown', e => {
      if (mode === 'fishing') return;
      if (e.key === 'Escape' && mount.classList.contains('ca-fullview')) {
        mount.classList.remove('ca-fullview');
        document.documentElement.classList.remove('cc-lock');
        return;
      }
      if (e.target && ['TEXTAREA', 'INPUT'].includes(e.target.tagName)) return;
      if ((birdDraft || doodleDraft) && ['1', '2', '3'].includes(e.key)) {
        const d = mode === 'bird' ? birdDraft : doodleDraft;
        const pick = d && d.choices[Number(e.key) - 1];
        if (pick) { e.preventDefault(); pickActiveDraftPerk(pick.id); }
        return;
      }
      if (mode === 'bird' && (e.key === ' ' || e.key === 'ArrowUp' || e.key === 'w' || e.key === 'W')) {
        e.preventDefault();
        birdHold = true;
        if (!e.repeat) handleBirdAction();
      } else if (mode === 'doodle') {
        if (e.key === 'ArrowLeft' || e.key === 'a' || e.key === 'A') { e.preventDefault(); keys.left = true; pointerAimX = null; }
        if (e.key === 'ArrowRight' || e.key === 'd' || e.key === 'D') { e.preventDefault(); keys.right = true; pointerAimX = null; }
        if (e.key === ' ' || e.key === 'ArrowUp' || e.key === 'w' || e.key === 'W') {
          e.preventDefault();
          if (doodleDraft) return;
          if (doodleRun.status === 'over') {
            resetDoodleRun();
          } else if (!e.repeat) {
            fireDoodleShot(doodleRun);
            playTone(840, 0.06, 'sine', 0.07, 1180);
          }
        }
      } else if (mode === 'clicker' && clickerSub === 'empire' && (e.key === ' ' || e.key === 'Enter')) {
        e.preventDefault();
        doChestTap();
      }
    });
    window.addEventListener('keyup', e => {
      if (e.key === ' ' || e.key === 'ArrowUp' || e.key === 'w' || e.key === 'W') birdHold = false;
      if (e.key === 'ArrowLeft' || e.key === 'a' || e.key === 'A') keys.left = false;
      if (e.key === 'ArrowRight' || e.key === 'd' || e.key === 'D') keys.right = false;
    });

    /* ---------- 60fps Renderers ---------- */
    function drawBirdHero(g, x, y, r, skin, sx, sy, wing, shielded, dashing, shrink) {
      g.save();
      g.translate(x, y);
      const sc = shrink ? 0.65 : 1;
      g.scale(sx * sc, sy * sc);
      if (dashing) {
        g.fillStyle = 'rgba(255,184,74,0.35)';
        g.beginPath(); g.ellipse(-18, 0, 26, 12, 0, 0, TAU); g.fill();
      }
      // Body
      g.fillStyle = skin.primary;
      g.beginPath(); g.ellipse(0, 0, r * 1.15, r * 0.88, 0, 0, TAU); g.fill();
      // Belly
      g.fillStyle = skin.belly;
      g.beginPath(); g.ellipse(3, 5, r * 0.72, r * 0.45, 0, 0, TAU); g.fill();
      // Wing (animated flap)
      const flapY = Math.sin(wing) * 9;
      g.fillStyle = skin.secondary;
      g.beginPath(); g.moveTo(-4, -2); g.quadraticCurveTo(-16, -12 + flapY, -22, 4 + flapY); g.lineTo(-4, 6); g.closePath(); g.fill();
      // Beak
      g.fillStyle = '#f3cf7a';
      g.beginPath(); g.moveTo(r * 0.9, -3); g.lineTo(r * 1.65, 1); g.lineTo(r * 0.9, 5); g.closePath(); g.fill();
      // Eye
      g.fillStyle = '#fff'; g.beginPath(); g.arc(7, -4, 4, 0, TAU); g.fill();
      g.fillStyle = '#0f172a'; g.beginPath(); g.arc(8.2, -4, 2, 0, TAU); g.fill();
      g.restore();

      if (shielded) {
        g.save();
        g.strokeStyle = 'rgba(108,216,255,0.9)';
        g.fillStyle = 'rgba(108,216,255,0.16)';
        g.lineWidth = 2.5;
        g.beginPath(); g.arc(x, y, r * sc + 8, 0, TAU); g.fill(); g.stroke();
        g.restore();
      }
    }

    function renderBird() {
      const g = birdCv.getContext('2d');
      const w = birdRun.w, h = birdRun.h, skin = getSkin();
      const bio = birdBiomeFor(birdRun.gatesPassed);

      // 1. Parallax Sky & Sea Biome
      const sky = g.createLinearGradient(0, 0, 0, h);
      sky.addColorStop(0, bio.sky[0]); sky.addColorStop(1, bio.sky[1]);
      g.fillStyle = sky; g.fillRect(0, 0, w, h);

      // Far parallax mountains / lighthouse silhouettes
      g.fillStyle = 'rgba(10,25,35,0.28)';
      const off1 = (birdRun.scrollDist * 0.16) % 240;
      for (let x = -off1; x < w + 240; x += 240) {
        g.beginPath(); g.moveTo(x, h - 24); g.lineTo(x + 90, h - 130); g.lineTo(x + 190, h - 24); g.closePath(); g.fill();
      }
      // Mid parallax wave swells
      g.fillStyle = bio.sea;
      g.fillRect(0, h - 28, w, 28);
      g.strokeStyle = 'rgba(255,255,255,0.28)'; g.lineWidth = 2;
      g.beginPath();
      for (let x = 0; x <= w; x += 20) {
        const wy = h - 26 + Math.sin((x + birdRun.scrollDist * 0.65) * 0.04) * 4;
        if (x === 0) g.moveTo(x, wy); else g.lineTo(x, wy);
      }
      g.stroke();

      // Boss Zone pulse tint
      if (birdRun.bossZoneActive) {
        g.fillStyle = `rgba(239,68,68,${0.12 + 0.08 * Math.sin(birdRun.t * 8)})`;
        g.fillRect(0, 0, w, h);
      }

      // 2. Wind / Current Tunnels
      for (const tun of birdRun.tunnels) {
        g.save();
        g.fillStyle = tun.lift < 0 ? 'rgba(126,240,184,0.16)' : 'rgba(108,216,255,0.16)';
        g.strokeStyle = tun.lift < 0 ? 'rgba(126,240,184,0.55)' : 'rgba(108,216,255,0.55)';
        g.setLineDash([6, 4]);
        g.fillRect(tun.x, tun.y, tun.w, tun.h);
        g.strokeRect(tun.x, tun.y, tun.w, tun.h);
        g.fillStyle = '#fff'; g.font = '700 10px monospace';
        g.fillText(tun.lift < 0 ? '↑ UPDRAFT CURRENT' : '↓ DOWNDRAFT STREAM', tun.x + 10, tun.y + 18);
        g.restore();
      }

      // 3. Pier Pilings / Buoy Gates + Live Rival Ghost Gate Marker!
      for (const gate of birdRun.gates) {
        if (gate.smashed) continue;
        const topH = gate.gapY - gate.gapH * 0.5;
        const botY = gate.gapY + gate.gapH * 0.5;
        g.fillStyle = gate.boss ? '#991b1b' : bio.pillar;
        g.strokeStyle = gate.boss ? '#ffd678' : 'rgba(255,255,255,0.32)';
        g.lineWidth = 2;
        g.fillRect(gate.x, 0, gate.w, topH); g.strokeRect(gate.x, 0, gate.w, topH);
        g.fillRect(gate.x, botY, gate.w, h - 24 - botY); g.strokeRect(gate.x, botY, gate.w, h - 24 - botY);
        // Gate cap lip
        g.fillStyle = gate.boss ? '#ef4444' : bio.accent;
        g.fillRect(gate.x - 4, topH - 12, gate.w + 8, 12);
        g.fillRect(gate.x - 4, botY, gate.w + 8, 12);

        // Live Rival Ghost Marker drawn right in the flying lane!
        if (birdRun.rivalGates > 0 && gate.num === birdRun.rivalGates) {
          g.save();
          g.strokeStyle = '#ffd678'; g.lineWidth = 2.5; g.setLineDash([6, 5]);
          g.beginPath(); g.moveTo(gate.x + gate.w * 0.5, 0); g.lineTo(gate.x + gate.w * 0.5, h); g.stroke();
          g.globalAlpha = 0.72;
          drawBirdHero(g, gate.x + gate.w * 0.5, gate.gapY, 14, { primary: '#ffd678', secondary: '#f59e0b', belly: '#fff' }, 1, 1, birdRun.t * 8, false, false, false);
          g.globalAlpha = 1;
          g.fillStyle = '#ffd678'; g.font = '700 11px monospace'; g.textAlign = 'center';
          g.fillText(`👻 RIVAL GATE #${gate.num}`, gate.x + gate.w * 0.5, Math.max(24, topH - 18));
          g.restore();
        }
      }

      // 4. Baitfish Tokens & 4 Powerups
      for (const tok of birdRun.tokens) {
        g.fillStyle = '#ffd678'; g.beginPath(); g.arc(tok.x, tok.y, tok.r, 0, TAU); g.fill();
        g.strokeStyle = '#fff'; g.lineWidth = 1.5; g.stroke();
      }
      for (const pu of birdRun.powerups) {
        g.fillStyle = pu.color; g.beginPath(); g.arc(pu.x, pu.y, pu.r, 0, TAU); g.fill();
        g.strokeStyle = '#fff'; g.lineWidth = 2; g.stroke();
        g.font = '14px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
        g.fillText(pu.icon, pu.x, pu.y + 1);
      }

      // 5. Player Kingfisher + Auto-Target Bolts & Active Multi-Phase Canvas Boss!
      for (const b of birdBolts) {
        g.fillStyle = '#80ffdb'; g.beginPath(); g.arc(b.x, b.y, 5, 0, TAU); g.fill();
      }
      if (birdBoss && EG) EG.drawCanvasBoss(g, birdBoss, w, h, 0);
      if (birdRun.player.invuln <= 0 || Math.floor(birdRun.t * 16) % 2 === 0) {
        drawBirdHero(g, birdRun.player.x, birdRun.player.y, birdRun.player.r, skin, birdRun.player.squashX, birdRun.player.squashY, birdRun.player.wingPhase, birdRun.shields > 0, birdRun.dashGates > 0, birdRun.shrinkSec > 0);
      }

      // 6. Popups & Confetti
      for (const po of birdRun.popups) {
        g.globalAlpha = Math.min(1, po.life * 1.3);
        g.font = '800 14px monospace'; g.textAlign = 'center'; g.fillStyle = '#091118';
        g.fillText(po.text, po.x + 1, po.y + 1);
        g.fillStyle = po.color; g.fillText(po.text, po.x, po.y);
      }
      g.globalAlpha = 1;
      drawConfetti(g);

      // 7. In-canvas HUD strip
      g.fillStyle = 'rgba(8,20,24,0.72)'; g.fillRect(10, 10, w - 20, 32);
      g.fillStyle = '#f7f2e2'; g.font = '700 12px monospace'; g.textAlign = 'left'; g.textBaseline = 'middle';
      const buffs = [];
      if (birdRun.shields > 0) buffs.push(`🫧x${birdRun.shields}`);
      if (birdRun.magnetSec > 0) buffs.push(`🧲${Math.ceil(birdRun.magnetSec)}s`);
      if (birdRun.dashGates > 0) buffs.push(`⚡${birdRun.dashGates}`);
      if (birdRun.shrinkSec > 0) buffs.push(`✨${Math.ceil(birdRun.shrinkSec)}s`);
      g.fillText(`GATES: ${birdRun.gatesPassed} · SCORE: ${birdRun.score} · ${bio.name}`, 20, 26);
      g.textAlign = 'right'; g.fillStyle = '#ffd678';
      g.fillText(buffs.join(' ') || `GRAZE COMBO x${birdRun.grazeCombo}`, w - 20, 26);

      if (birdRun.status === 'ready') {
        g.fillStyle = 'rgba(8,20,24,0.68)'; g.fillRect(w * 0.5 - 190, h * 0.56, 380, 74);
        g.fillStyle = '#f3cf7a'; g.font = '800 20px sans-serif'; g.textAlign = 'center';
        g.fillText('TAP / SPACE TO LAUNCH', w * 0.5, h * 0.56 + 28);
        g.fillStyle = '#e6f2f5'; g.font = '600 12px sans-serif';
        g.fillText('Hold to wing-glide · Pass within 12px of edge for GRAZE! +3x', w * 0.5, h * 0.56 + 52);
      } else if (birdRun.status === 'over') {
        g.fillStyle = 'rgba(8,18,22,0.84)'; g.fillRect(w * 0.5 - 210, h * 0.3, 420, 152);
        g.strokeStyle = '#f3cf7a'; g.lineWidth = 2; g.strokeRect(w * 0.5 - 210, h * 0.3, 420, 152);
        g.fillStyle = '#f3cf7a'; g.font = '800 22px sans-serif'; g.textAlign = 'center';
        g.fillText(`SPLASH DOWN · ${birdRun.gatesPassed} GATES`, w * 0.5, h * 0.3 + 34);
        g.fillStyle = '#fff'; g.font = '700 13px monospace';
        g.fillText(`Score: ${birdRun.score} · Max Graze: x${birdRun.maxGraze} · Best: ${state.bestBirdGates}`, w * 0.5, h * 0.3 + 64);
        g.fillStyle = '#7ef0b8'; g.font = '700 12px monospace';
        g.fillText(lastAwardBanner || 'Press SPACE or CLICK for 0.0s Instant Retry!', w * 0.5, h * 0.3 + 96);
        g.fillStyle = '#ffd678'; g.font = '800 14px sans-serif';
        g.fillText('▶ PRESS SPACE / CLICK FOR 0.0s INSTANT RETRY', w * 0.5, h * 0.3 + 128);
      }

      const hudEl = document.getElementById('ca-bird-hud');
      if (hudEl) hudEl.textContent = `Gates: ${birdRun.gatesPassed} · Best: ${state.bestBirdGates} · 🪙 ${state.goldenTokens}`;
    }

    function renderDoodle() {
      const g = doodleCv.getContext('2d');
      const w = doodleRun.w, h = doodleRun.h, skin = getSkin();
      const bio = doodleBiomeFor(doodleRun.heightM);
      const toScreenY = worldY => h - (worldY - doodleRun.cameraY);

      // 1. Altitude Biome Sky
      const sky = g.createLinearGradient(0, 0, 0, h);
      sky.addColorStop(0, bio.sky[0]); sky.addColorStop(1, bio.sky[1]);
      g.fillStyle = sky; g.fillRect(0, 0, w, h);

      // Waterfall mist lines
      g.strokeStyle = 'rgba(255,255,255,0.08)'; g.lineWidth = 2;
      const mistOff = (doodleRun.cameraY * 0.35) % 64;
      for (let y = mistOff; y < h; y += 64) {
        g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke();
      }

      // 2. Live Friend Altitude Flag planted right in mid-air!
      if (doodleRun.rivalHeightM > 0) {
        const flagWorldY = doodleRun.rivalHeightM / 0.4;
        const fy = toScreenY(flagWorldY);
        if (fy > -30 && fy < h + 30) {
          g.save();
          g.strokeStyle = '#ffd678'; g.lineWidth = 2; g.setLineDash([6, 4]);
          g.beginPath(); g.moveTo(0, fy); g.lineTo(w, fy); g.stroke();
          g.fillStyle = '#ffd678';
          g.fillRect(w - 148, fy - 22, 140, 20);
          g.fillStyle = '#1b1406'; g.font = '800 11px monospace'; g.textAlign = 'center'; g.textBaseline = 'middle';
          g.fillText(`🚩 ${rival ? rival.name : 'RIVAL'} ${doodleRun.rivalHeightM}m`, w - 78, fy - 12);
          g.restore();
        }
      }

      // 3. 7 Platform Types
      for (const pl of doodleRun.platforms) {
        if (pl.broken || pl.used) continue;
        const sy = toScreenY(pl.y + pl.h);
        if (sy > h + 20 || sy < -30) continue;
        const def = PLATFORM_TYPES.find(t => t.id === pl.type) || PLATFORM_TYPES[0];
        g.fillStyle = def.color;
        g.beginPath(); g.roundRect(pl.x, sy, pl.w, pl.h, 6); g.fill();
        g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 1.5; g.stroke();
        if (pl.type === 'cracking') {
          g.strokeStyle = '#2d150c'; g.beginPath(); g.moveTo(pl.x + pl.w * 0.45, sy); g.lineTo(pl.x + pl.w * 0.55, sy + pl.h); g.stroke();
        } else if (pl.type === 'spring') {
          g.fillStyle = '#ffd678'; g.fillRect(pl.x + pl.w * 0.5 - 8, sy - 8, 16, 8);
        } else if (pl.type === 'propeller') {
          g.fillStyle = '#7ef0b8'; g.beginPath(); g.arc(pl.x + pl.w * 0.5, sy - 7, 8, 0, TAU); g.fill();
        } else if (pl.type === 'jetpack') {
          g.fillStyle = '#ff6b35'; g.fillRect(pl.x + pl.w * 0.5 - 7, sy - 14, 14, 14);
        }
      }

      // Falling cracking-trap debris
      for (const d of doodleRun.debris) {
        g.save();
        g.translate(d.x, toScreenY(d.y));
        g.rotate(d.rot);
        g.fillStyle = '#8a523c';
        g.fillRect(-14, -5, 28, 10);
        g.restore();
      }

      // 4. Collectibles, Hazards & Upward Shots
      for (const c of doodleRun.collectibles) {
        const cy = toScreenY(c.y);
        g.fillStyle = '#ffd678'; g.beginPath(); g.arc(c.x, cy, c.r, 0, TAU); g.fill();
      }
      for (const hz of doodleRun.hazards) {
        const hy = toScreenY(hz.y);
        g.fillStyle = '#dc2626'; g.beginPath(); g.arc(hz.x, hy, hz.r, 0, TAU); g.fill();
        g.strokeStyle = '#fecaca'; g.lineWidth = 2; g.stroke();
        g.fillStyle = '#fff'; g.font = '14px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
        g.fillText(hz.kind === 'glacier-drone' ? '👾' : '🦅', hz.x, hy);
      }
      for (const sh of doodleRun.shots) {
        g.fillStyle = '#80ffdb'; g.beginPath(); g.arc(sh.x, toScreenY(sh.y), sh.r, 0, TAU); g.fill();
      }

      // 5. Player Salmon Hero (with jetpack/propeller flame trail & Active Canvas Boss!)
      if (doodleBoss && EG) EG.drawCanvasBoss(g, doodleBoss, w, h, doodleRun.cameraY);
      const py = toScreenY(doodleRun.player.y);
      if (doodleRun.player.boostType) {
        g.fillStyle = doodleRun.player.boostType === 'jetpack' ? 'rgba(255,140,40,0.85)' : 'rgba(126,240,184,0.8)';
        g.beginPath(); g.moveTo(doodleRun.player.x - 10, py + 12); g.lineTo(doodleRun.player.x, py + 44 + Math.random() * 14); g.lineTo(doodleRun.player.x + 10, py + 12); g.closePath(); g.fill();
      }
      drawBirdHero(g, doodleRun.player.x, py, doodleRun.player.r, skin, doodleRun.player.facing, 1, doodleRun.t * 10, doodleRun.shields > 0, doodleRun.player.boostType === 'jetpack', false);

      // 6. Popups & Confetti
      for (const po of doodleRun.popups) {
        g.globalAlpha = Math.min(1, po.life * 1.2);
        g.font = '800 13px monospace'; g.textAlign = 'center'; g.fillStyle = po.color;
        g.fillText(po.text, po.x, toScreenY(po.y));
      }
      g.globalAlpha = 1;
      drawConfetti(g);

      // 7. HUD
      g.fillStyle = 'rgba(8,20,24,0.74)'; g.fillRect(10, 10, w - 20, 32);
      g.fillStyle = '#f7f2e2'; g.font = '700 12px monospace'; g.textAlign = 'left'; g.textBaseline = 'middle';
      g.fillText(`${doodleRun.heightM}m · ${bio.name}`, 18, 26);
      g.textAlign = 'right'; g.fillStyle = '#ffd678';
      g.fillText(`${doodleRun.shields > 0 ? '🫧x' + doodleRun.shields + ' ' : ''}SCORE ${doodleRun.score}`, w - 18, 26);

      if (doodleRun.status === 'over') {
        g.fillStyle = 'rgba(8,18,22,0.86)'; g.fillRect(w * 0.5 - 190, h * 0.34, 380, 148);
        g.strokeStyle = '#7ef0b8'; g.lineWidth = 2; g.strokeRect(w * 0.5 - 190, h * 0.34, 380, 148);
        g.fillStyle = '#7ef0b8'; g.font = '800 22px sans-serif'; g.textAlign = 'center';
        g.fillText(`PEAK REACHED · ${doodleRun.heightM}m`, w * 0.5, h * 0.34 + 34);
        g.fillStyle = '#fff'; g.font = '700 13px monospace';
        g.fillText(`Score: ${doodleRun.score} · Best: ${state.bestDoodleHeight}m`, w * 0.5, h * 0.34 + 64);
        g.fillStyle = '#ffd678'; g.font = '700 11.5px monospace';
        g.fillText(lastAwardBanner || 'Earn 1 Token per 500m + Clicker Rush!', w * 0.5, h * 0.34 + 94);
        g.fillStyle = '#f3cf7a'; g.font = '800 13.5px sans-serif';
        g.fillText('▶ CLICK / SPACE FOR 0.0s INSTANT RETRY', w * 0.5, h * 0.34 + 124);
      }

      const hudEl = document.getElementById('ca-doodle-hud');
      if (hudEl) hudEl.textContent = `Height: ${doodleRun.heightM}m · Best: ${state.bestDoodleHeight}m · 🪙 ${state.goldenTokens}`;
    }

    function renderClickerCanvas(dt) {
      const cv = document.getElementById('ca-clicker-cv');
      if (!cv) return;
      const g = cv.getContext('2d'), w = 520, h = 350, cx = 260, cy = 168, skin = getSkin();
      const heat = blitz ? blitz.feverHeat : state.feverHeat;
      const fever = getFeverTier(heat);

      chestVel = (chestVel + (1 - chestScale) * 240 * dt) * Math.exp(-14 * dt);
      chestScale = clamp(chestScale + chestVel * dt, 0.78, 1.24);

      const bg = g.createRadialGradient(cx, cy, 24, cx, cy, 310);
      bg.addColorStop(0, fever.mult >= 15 ? '#3b1e0c' : '#133238');
      bg.addColorStop(1, '#08151a');
      g.fillStyle = bg; g.fillRect(0, 0, w, h);

      // Orbiting Hero Companions matching equipped skin!
      const totalFleet = Object.values(blitz ? blitz.tiers : state.tiers).reduce((a, b) => a + b, 0);
      const compCount = clamp(2 + Math.floor(Math.sqrt(totalFleet)), 2, 10);
      const nowSec = performance.now() * 0.001;
      for (let i = 0; i < compCount; i++) {
        const ang = nowSec * (0.7 + (i % 3) * 0.15) + (i / compCount) * TAU;
        const rad = 112 + (i % 2) * 22;
        const ox = cx + Math.cos(ang) * rad, oy = cy + Math.sin(ang) * rad * 0.74;
        g.fillStyle = skin.primary; g.beginPath(); g.arc(ox, oy, 8, 0, TAU); g.fill();
        g.strokeStyle = skin.trail; g.lineWidth = 1.5; g.stroke();
      }

      // Shockwave rings
      clickRings = clickRings.filter(r => r.life > 0);
      for (const r of clickRings) {
        r.life -= dt;
        const p = 1 - Math.max(0, r.life / 0.34);
        g.strokeStyle = r.col; g.globalAlpha = (1 - p) * 0.75; g.lineWidth = 3;
        g.beginPath(); g.arc(r.x, r.y, r.r + (r.maxR - r.r) * p, 0, TAU); g.stroke();
      }
      g.globalAlpha = 1;

      // Barnacle Parasites creeping & latching
      if (!blitz) {
        for (const b of state.barnacles) {
          const dist = 68 + b.dist * 96;
          const bx = cx + Math.cos(b.angle) * dist, by = cy + Math.sin(b.angle) * dist;
          if (b.latched) {
            g.strokeStyle = 'rgba(239,68,68,0.65)'; g.lineWidth = 3;
            g.beginPath(); g.moveTo(cx, cy); g.lineTo(bx, by); g.stroke();
          }
          g.fillStyle = '#991b1b'; g.strokeStyle = '#fca5a5'; g.lineWidth = 2;
          g.beginPath(); g.arc(bx, by, 15, 0, TAU); g.fill(); g.stroke();
          g.fillStyle = '#fff'; g.font = '700 10px monospace'; g.textAlign = 'center'; g.textBaseline = 'middle';
          g.fillText('🐚' + b.hp, bx, by);
        }
      }

      // Golden Tackle Chest Centerpiece
      g.save();
      g.translate(cx, cy);
      g.scale(chestScale, 2 - chestScale);
      g.fillStyle = skin.secondary;
      g.strokeStyle = '#f3cf7a'; g.lineWidth = 4;
      g.beginPath(); g.roundRect(-56, -40, 112, 80, 14); g.fill(); g.stroke();
      g.fillStyle = skin.primary;
      g.fillRect(-54, -8, 108, 14);
      g.fillStyle = '#ffd678';
      g.beginPath(); g.roundRect(-14, -14, 28, 28, 6); g.fill();
      g.fillStyle = '#1b1406'; g.font = '800 12px monospace'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('TAP', 0, 1);
      g.restore();

      // Golden Buoys
      if (!blitz) {
        for (const o of state.goldenBuoys) {
          const ox = o.x * w, oy = o.y * h;
          g.fillStyle = '#f59e0b'; g.strokeStyle = '#fef08a'; g.lineWidth = 2.5;
          g.beginPath(); g.arc(ox, oy, 18, 0, TAU); g.fill(); g.stroke();
          g.fillStyle = '#fff'; g.font = '800 10px monospace'; g.textAlign = 'center'; g.textBaseline = 'middle';
          g.fillText(o.kind === 'tide_7x_cps' ? '7x' : '50x', ox, oy);
        }
      }

      // Sparks & Floaters
      clickSparks = clickSparks.filter(p => p.life > 0);
      for (const p of clickSparks) {
        p.life -= dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 240 * dt;
        g.globalAlpha = Math.max(0, p.life / 0.45); g.fillStyle = p.col;
        g.beginPath(); g.arc(p.x, p.y, 3, 0, TAU); g.fill();
      }
      clickFloaters = clickFloaters.filter(f => f.life > 0);
      for (const f of clickFloaters) {
        f.life -= dt; f.y -= 54 * dt;
        g.globalAlpha = Math.max(0, f.life); g.font = '800 14px monospace'; g.textAlign = 'center'; g.fillStyle = f.col;
        g.fillText(f.text, f.x, f.y);
      }
      g.globalAlpha = 1;

      // Bottom Fever Meter
      g.fillStyle = 'rgba(0,0,0,0.65)'; g.fillRect(16, h - 34, w - 32, 22);
      g.fillStyle = fever.color; g.fillRect(18, h - 32, (w - 36) * (heat / 100), 18);
      g.fillStyle = '#fff'; g.font = '700 11px monospace'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(blitz ? `⏱️ 60s BLITZ: ${blitz.remainingSec.toFixed(1)}s · ${fever.label}` : `FEVER: ${fever.label} (${Math.round(heat)}%)`, w * 0.5, h - 23);

      // Update live KPI numbers without rebuilding full DOM every frame
      const kC = document.getElementById('ca-kpi-coins'), kP = document.getElementById('ca-kpi-cps');
      if (kC) kC.textContent = formatCoins(blitz ? blitz.coins : state.coins);
      if (kP) kP.textContent = formatCoins(blitz ? getBlitzCps(blitz) : getNetCps(state)) + '/s';
    }

    function drawConfetti(g) {
      confetti = confetti.filter(c => c.life > 0);
      for (const c of confetti) {
        g.save();
        g.globalAlpha = Math.min(1, c.life);
        g.translate(c.x, c.y);
        g.rotate(c.rot);
        g.fillStyle = c.col;
        g.fillRect(-c.sz * 0.5, -c.sz * 0.3, c.sz, c.sz * 0.6);
        g.restore();
      }
    }

    /* ---------- Main 60fps Loop ---------- */
    let prevTs = performance.now(), saveAcc = 0, uiAcc = 0;
    function loop(now) {
      const dt = clamp((now - prevTs) / 1000, 0, 0.05);
      prevTs = now;

      // Always tick Clicker economy gently in background so Rush & passive CPS stay alive!
      if (blitz) {
        const wasFin = blitz.finished;
        blitz = tickBlitz(blitz, dt);
        if (!wasFin && blitz.finished) {
          const bonus = Math.floor(blitz.totalCoins * 0.25);
          state.coins += bonus; state.runCoins += bonus; state.lifetimeCoins += bonus;
          state.bestBlitzCoins = Math.max(state.bestBlitzCoins, blitz.totalCoins);
          playFanfare();
          showBannerToast(`⏱️ Blitz Finished: ${formatCoins(blitz.totalCoins)} (+25% bonus to Empire!)`);
          persist(); renderClickerBody();
        }
      } else {
        state = tickClicker(state, dt);
        if (EG && endgame) {
          const eraInfo = EG.computeEraAndSynergies(state.tiers, state.lifetimeCoins);
          const relBon = EG.computeRelicBonuses(endgame);
          const passBon = EG.computePassBonuses(endgame);
          const egMult = eraInfo.totalMult * relBon.cpsMult * passBon.globalMult;
          if (egMult > 1) {
            const extra = getNetCps(state) * (egMult - 1) * dt;
            if (extra > 0) { state.coins += extra; state.runCoins += extra; state.lifetimeCoins += extra; }
          }
          marketTickAcc += dt;
          if (marketTickAcc >= 2.5) {
            marketTickAcc = 0;
            endgame.market = EG.tickMarket(endgame.market);
            if (mode === 'clicker' && clickerSub === 'market') renderClickerBody();
          }
        }
      }

      // Step confetti
      for (const c of confetti) {
        c.life -= dt; c.x += c.vx * dt; c.y += c.vy * dt; c.vy += 420 * dt; c.rot += c.vr * dt;
      }

      if (mode === 'bird') {
        if (!birdDraft) {
          const pMod = EG && birdPerks ? EG.computePerkModifiers(birdPerks) : { slowMo: 1, rapidFireInterval: 0.72, bossDmgMult: 1, chainGrazeDmg: 0, bulletTimeSec: 0, shieldRegenPeriod: 0, relicBonusChance: 0, guaranteedEpicCrate: false, scoreMult: 1 };
          const stepDt = birdPerks && birdPerks.slowMoSec > 0 ? dt * 0.55 : dt;
          if (birdPerks && birdPerks.slowMoSec > 0) birdPerks.slowMoSec = Math.max(0, birdPerks.slowMoSec - dt);
          if (birdPerks && pMod.shieldRegenPeriod > 0 && birdRun.status === 'playing') {
            birdPerks.shieldRegenTimer += dt;
            if (birdPerks.shieldRegenTimer >= pMod.shieldRegenPeriod) { birdPerks.shieldRegenTimer = 0; birdRun.shields = Math.min(3, birdRun.shields + 1); }
          }
          const prevStatus = birdRun.status;
          stepBirdRun(birdRun, stepDt, birdHold);

          // Phoenix Second-Wind Revive perk!
          if (prevStatus === 'playing' && birdRun.status === 'over' && birdPerks && birdPerks.phoenixCharges > 0) {
            birdPerks.phoenixCharges--;
            birdRun.status = 'playing';
            birdRun.player.y = birdRun.h * 0.45;
            birdRun.player.vy = -260;
            birdRun.player.invuln = 2.0;
            birdRun.popups.push({ x: birdRun.player.x, y: birdRun.player.y - 24, text: '🔥 PHOENIX REVIVE!', color: '#ffb84a', life: 1.2 });
            playFanfare();
          }

          // Trigger Roguelike 1-of-3 Perk Draft every 12 Gates!
          if (EG && birdRun.status === 'playing' && birdRun.gatesPassed >= birdNextDraftGate) {
            birdNextDraftGate += 12;
            birdDraft = { choices: EG.rollPerkDraft(birdPerks), rerolled: false };
            renderDraftHost();
          }

          // Spawn & step Active Multi-Phase HP-Bar Boss every 25 Gates!
          if (EG && endgame && birdRun.status === 'playing' && birdRun.gatesPassed >= birdNextBossGate && (!birdBoss || birdBoss.defeated)) {
            birdBoss = EG.spawnCanvasBoss('bird', Math.floor(birdNextBossGate / 25), endgame.selectedWorld, endgame.selectedAscension, birdRun.w, birdRun.h, 0);
            birdNextBossGate += 25;
            birdRun.popups.push({ x: birdRun.w * 0.5, y: 90, text: `👹 BOSS: ${birdBoss.name}!`, color: '#ef4444', life: 1.5 });
          }
          if (EG && endgame && birdBoss && !birdBoss.defeated && birdRun.status === 'playing') {
            EG.stepCanvasBoss(birdBoss, stepDt, birdRun.player.x, birdRun.player.y, birdRun.w, birdRun.h, 0);
            // Auto-fire wing bolts at Boss!
            birdShotCd -= stepDt;
            if (birdShotCd <= 0) {
              birdShotCd = pMod.rapidFireInterval;
              const ang = Math.atan2(birdBoss.y - birdRun.player.y, birdBoss.x - birdRun.player.x);
              const nShots = pMod.shotCount >= 3 ? 3 : 1;
              for (let i = 0; i < nShots; i++) {
                const sp = (i - (nShots - 1) * 0.5) * 0.16;
                birdBolts.push({ x: birdRun.player.x + 16, y: birdRun.player.y, vx: Math.cos(ang + sp) * 440, vy: Math.sin(ang + sp) * 440, alive: true });
              }
            }
            const relBon = EG.computeRelicBonuses(endgame);
            for (const b of birdBolts) {
              b.x += b.vx * stepDt; b.y += b.vy * stepDt;
              if (Math.hypot(b.x - birdBoss.x, b.y - birdBoss.y) < birdBoss.r + 8) {
                b.alive = false;
                const hit = EG.damageCanvasBoss(birdBoss, 18 * pMod.bossDmgMult * relBon.bossDmg, pMod.relicBonusChance, pMod.guaranteedEpicCrate);
                if (hit.defeatedNow) {
                  birdBossKills++;
                  birdRun.bonusTokens += 4;
                  birdRun.score += 50;
                  endgame.crates[hit.crateRarity] = (endgame.crates[hit.crateRarity] || 0) + 1;
                  endgame = EG.recordQuestProgress(endgame, 'boss_kill', 1);
                  fireConfetti(birdRun.w, birdRun.h);
                  playFanfare();
                  birdRun.popups.push({ x: birdBoss.x - 40, y: birdBoss.y, text: `📦 ${hit.crateRarity.toUpperCase()} RELIC CRATE!`, color: '#ffd678', life: 1.6 });
                  persist(); renderPinnedBar();
                }
              }
            }
            birdBolts = birdBolts.filter(b => b.alive && b.x < birdRun.w + 30);
            // Boss projectiles vs player
            for (const pr of birdBoss.projectiles) {
              if (Math.hypot(pr.x - birdRun.player.x, pr.y - birdRun.player.y) < pr.r + birdRun.player.r - 2) {
                pr.alive = false;
                if (birdRun.shields > 0) { birdRun.shields--; birdRun.player.invuln = 1.0; playTone(240, 0.14, 'sawtooth'); }
                else if (birdRun.player.invuln <= 0 && birdRun.dashGates <= 0) { birdRun.status = 'over'; }
              }
            }
          }

          for (const ev of birdRun.events) {
            if (ev.type === 'graze') {
              playTone(560 + Math.min(8, ev.combo) * 85, 0.11, 'triangle', 0.12, 920);
              if (birdPerks && pMod.bulletTimeSec > 0) birdPerks.slowMoSec = pMod.bulletTimeSec;
              if (EG && birdBoss && !birdBoss.defeated && pMod.chainGrazeDmg > 0) EG.damageCanvasBoss(birdBoss, pMod.chainGrazeDmg);
              if (EG && endgame) endgame = EG.recordQuestProgress(endgame, 'graze_hits', 1);
            }
            else if (ev.type === 'gate') {
              playTone(520, 0.06, 'sine', 0.07);
              if (EG && endgame) endgame = EG.recordQuestProgress(endgame, 'bird_gates', 1);
            }
            else if (ev.type === 'powerup') playTone(740, 0.12, 'triangle', 0.1, 1100);
            else if (ev.type === 'shield_pop') playTone(260, 0.16, 'sawtooth', 0.1, 110);
            else if (ev.type === 'boss_clear' || ev.type === 'rival_beaten') {
              playFanfare();
              if (ev.type === 'rival_beaten') {
                fireConfetti(birdRun.w, birdRun.h);
                if (rival) { rival.birdBeaten = true; state.rivalsBeaten++; renderRivalStrip(); }
              }
            }
          }
          if (prevStatus === 'playing' && birdRun.status === 'over') {
            playTone(170, 0.22, 'sawtooth', 0.11, 70);
            const aw = awardArcadeRun(state, 'bird', birdRun.gatesPassed, birdRun.bonusTokens, birdRun.score, { maxGraze: birdRun.maxGraze });
            state = aw.state;
            let starTxt = '';
            if (EG && endgame) {
              const cr = EG.recordCampaignResult(endgame, endgame.selectedWorld, endgame.selectedAscension, 'bird', birdRun.gatesPassed, birdBossKills);
              endgame = cr.endgame;
              starTxt = cr.earnedStars > 0 ? ` · ${'★'.repeat(cr.earnedStars)} W${endgame.selectedWorld}` : '';
            }
            lastAwardBanner = `+${aw.tokensAwarded} 🪙 · ${aw.rushMult}x Rush${starTxt}`;
            persist(); renderPinnedBar(); updateModeBarMeta();
          }
        }
        renderBird();
      } else if (mode === 'doodle') {
        if (!doodleDraft) {
          const pMod = EG && doodlePerks ? EG.computePerkModifiers(doodlePerks) : { bossDmgMult: 1, relicBonusChance: 0, guaranteedEpicCrate: false };
          const prevStatus = doodleRun.status;
          const prevM = doodleRun.heightM;
          let ix = (keys.right ? 1 : 0) - (keys.left ? 1 : 0);
          if (pointerAimX !== null) ix = clamp((pointerAimX - doodleRun.player.x) / 60, -1, 1);
          stepDoodleRun(doodleRun, dt, ix);

          if (EG && endgame && doodleRun.heightM > prevM) {
            endgame = EG.recordQuestProgress(endgame, 'doodle_m', doodleRun.heightM - prevM);
          }

          // Safety Floor Trampoline / Phoenix Revive save from falling!
          if (prevStatus === 'playing' && doodleRun.status === 'over' && doodlePerks) {
            if (doodlePerks.trampolineReady) {
              doodlePerks.trampolineReady = false;
              doodleRun.status = 'playing';
              doodleRun.player.y = doodleRun.cameraY + 60;
              doodleRun.player.vy = 1150;
              doodleRun.popups.push({ x: doodleRun.player.x, y: doodleRun.player.y + 20, text: '🛟 SAFETY TRAMPOLINE!', color: '#7ef0b8', life: 1.2 });
              playFanfare();
            } else if (doodlePerks.phoenixCharges > 0) {
              doodlePerks.phoenixCharges--;
              doodleRun.status = 'playing';
              doodleRun.player.y = doodleRun.cameraY + 90;
              doodleRun.player.vy = 1280;
              doodleRun.player.invuln = 2.0;
              doodleRun.popups.push({ x: doodleRun.player.x, y: doodleRun.player.y + 20, text: '🔥 PHOENIX REVIVE!', color: '#ffb84a', life: 1.2 });
              playFanfare();
            }
          }

          // Trigger Roguelike 1-of-3 Perk Draft every 800m!
          if (EG && doodleRun.status === 'playing' && doodleRun.heightM >= doodleNextDraftM) {
            doodleNextDraftM += 800;
            doodleDraft = { choices: EG.rollPerkDraft(doodlePerks), rerolled: false };
            renderDraftHost();
          }

          // Spawn & step Active Multi-Phase HP-Bar Boss every 2,000m!
          if (EG && endgame && doodleRun.status === 'playing' && doodleRun.heightM >= doodleNextBossM && (!doodleBoss || doodleBoss.defeated)) {
            doodleBoss = EG.spawnCanvasBoss('doodle', Math.floor(doodleNextBossM / 2000), endgame.selectedWorld, endgame.selectedAscension, doodleRun.w, doodleRun.h, doodleRun.cameraY);
            doodleNextBossM += 2000;
            doodleRun.popups.push({ x: doodleRun.w * 0.5, y: doodleRun.player.y + 120, text: `👹 BOSS: ${doodleBoss.name}!`, color: '#ef4444', life: 1.5 });
          }
          if (EG && endgame && doodleBoss && !doodleBoss.defeated && doodleRun.status === 'playing') {
            EG.stepCanvasBoss(doodleBoss, dt, doodleRun.player.x, doodleRun.player.y, doodleRun.w, doodleRun.h, doodleRun.cameraY);
            const relBon = EG.computeRelicBonuses(endgame);
            const handleBossKill = hit => {
              if (!hit.defeatedNow) return;
              doodleBossKills++;
              doodleRun.bonusTokens += 4;
              doodleRun.score += 350;
              endgame.crates[hit.crateRarity] = (endgame.crates[hit.crateRarity] || 0) + 1;
              endgame = EG.recordQuestProgress(endgame, 'boss_kill', 1);
              fireConfetti(doodleRun.w, doodleRun.h);
              playFanfare();
              doodleRun.popups.push({ x: doodleBoss.x, y: doodleBoss.y, text: `📦 ${hit.crateRarity.toUpperCase()} RELIC CRATE!`, color: '#ffd678', life: 1.6 });
              persist(); renderPinnedBar();
            };
            // Upward shots hit boss
            for (const sh of doodleRun.shots) {
              if (sh.alive && Math.hypot(sh.x - doodleBoss.x, sh.y - doodleBoss.y) < doodleBoss.r + sh.r) {
                sh.alive = false;
                handleBossKill(EG.damageCanvasBoss(doodleBoss, 26 * pMod.bossDmgMult * relBon.bossDmg, pMod.relicBonusChance, pMod.guaranteedEpicCrate));
              }
            }
            // Stomp boss from above for 3x crit slam!
            if (doodleRun.player.vy < 0 && Math.hypot(doodleRun.player.x - doodleBoss.x, doodleRun.player.y - doodleBoss.y) < doodleBoss.r + doodleRun.player.r && doodleRun.player.y > doodleBoss.y) {
              doodleRun.player.vy = 860;
              playTone(740, 0.12, 'triangle', 0.12, 1080);
              handleBossKill(EG.damageCanvasBoss(doodleBoss, 75 * pMod.bossDmgMult * relBon.bossDmg, pMod.relicBonusChance, pMod.guaranteedEpicCrate));
            }
          }

          for (const ev of doodleRun.events) {
            if (ev.type === 'bounce' || ev.type === 'cloud_bounce') playTone(380, 0.07, 'sine', 0.07, 540);
            else if (ev.type === 'spring') playTone(440, 0.16, 'triangle', 0.11, 980);
            else if (ev.type === 'propeller' || ev.type === 'jetpack') playTone(320, 0.25, 'sawtooth', 0.09, 880);
            else if (ev.type === 'crack') playTone(160, 0.09, 'square', 0.07, 90);
            else if (ev.type === 'hazard_shot' || ev.type === 'hazard_stomp') playTone(680, 0.09, 'triangle', 0.09, 980);
            else if (ev.type === 'rival_beaten') {
              playFanfare();
              fireConfetti(doodleRun.w, doodleRun.h);
              if (rival) { rival.doodleBeaten = true; state.rivalsBeaten++; renderRivalStrip(); }
            }
          }
          if (prevStatus === 'playing' && doodleRun.status === 'over') {
            playTone(160, 0.24, 'sawtooth', 0.1, 65);
            const aw = awardArcadeRun(state, 'doodle', doodleRun.heightM, doodleRun.bonusTokens, doodleRun.score);
            state = aw.state;
            let starTxt = '';
            if (EG && endgame) {
              const cr = EG.recordCampaignResult(endgame, endgame.selectedWorld, endgame.selectedAscension, 'doodle', doodleRun.heightM, doodleBossKills);
              endgame = cr.endgame;
              starTxt = cr.earnedStars > 0 ? ` · ${'★'.repeat(cr.earnedStars)} W${endgame.selectedWorld}` : '';
            }
            lastAwardBanner = `+${aw.tokensAwarded} 🪙 · ${aw.rushMult}x Rush${starTxt}`;
            persist(); renderPinnedBar(); updateModeBarMeta();
          }
        }
        renderDoodle();
      } else if (mode === 'clicker' && clickerSub === 'empire') {
        renderClickerCanvas(dt);
      }

      saveAcc += dt;
      uiAcc += dt;
      if (uiAcc >= 0.6) {
        uiAcc = 0;
        updateModeBarMeta();
        if (mode === 'clicker' && clickerSub === 'empire') {
          // Refresh disabled states on fleet tier buttons smoothly
          mount.querySelectorAll('[data-buy-tier]').forEach(btn => {
            const t = FLEET_TIERS.find(x => x.id === btn.dataset.buyTier);
            if (!t) return;
            const owned = blitz ? (blitz.tiers[t.id] || 0) : (state.tiers[t.id] || 0);
            const bank = blitz ? blitz.coins : state.coins;
            const cnt = blitz ? 1 : (buyQty === 'max' ? Math.max(1, getMaxAffordable(t, owned, bank)) : buyQty);
            const cost = blitz ? getTierCost(t, owned) : getBulkCost(t, owned, cnt);
            const can = bank >= cost && (!blitz || !blitz.finished);
            btn.disabled = !can;
            btn.classList.toggle('can', can);
          });
        }
      }
      if (saveAcc >= 5) { saveAcc = 0; persist(); }
      requestAnimationFrame(loop);
    }

    requestAnimationFrame(loop);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})(typeof globalThis !== 'undefined' ? globalThis : this);
