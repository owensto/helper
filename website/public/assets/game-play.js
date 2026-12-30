/* Cast & Catch 5.0. One-thumb fishing on photo water. No libraries. No network calls after the scene image. */
(() => {
  'use strict';
  const root = document.querySelector('[data-cast-game]');
  if (!root) return;
  const G = window.CastwardGame, C = window.CastwardCareer, V5 = window.CastwardV5, $ = id => document.getElementById(id);
  const canvas = $('cc-canvas'), ctx = canvas.getContext && canvas.getContext('2d');
  if (!ctx) { $('cc-hint').textContent = 'This browser cannot draw the game.'; return; }
  const places = JSON.parse($('career-data').textContent).places;
  const PLATES = JSON.parse(root.dataset.plates), FISH_ART = root.dataset.fishArt || '';
  const LOG_KEY = 'castward-cast-catch-v2', CAREER_KEY = 'castward-career-v2';
  const TAU = Math.PI * 2, clamp = G.clamp, lerp = (a, b, t) => a + (b - a) * t, rand = (a, b) => a + Math.random() * (b - a);
  const reducedQuery = matchMedia('(prefers-reduced-motion: reduce)');
  const esc = x => String(x).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const today = () => new Date().toISOString().slice(0, 10);

  /* ---------- Saved progress (same keys and formats as the earlier game) ---------- */
  const read = k => { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch { return null; } };
  const write = (k, v) => { try { localStorage.setItem(k, typeof v === 'string' ? v : JSON.stringify(v)); return true; } catch { return false; } };
  let log = G.restore(read(LOG_KEY)), career = C.restore(read(CAREER_KEY), places);
  const dailyBonus = C.visit(career, today());
  const save = () => { write(LOG_KEY, log); write(CAREER_KEY, career); };
  // Trophy book: how many of each species, the longest and the heaviest. Only this browser.
  const BOOK_KEY = 'castward-book-v1', num = v => typeof v === 'number' && isFinite(v) && v >= 0;
  let book = {}; { const raw = read(BOOK_KEY) || {}; for (const sp of G.species) { const b = raw[sp.id], c = log.collected[sp.id]; if (b && num(b.n) && num(b.w) && num(b.l) && b.n >= 1) book[sp.id] = { n: Math.floor(b.n), w: b.w, l: b.l }; else if (c) book[sp.id] = { n: 1, w: c.weight, l: c.length }; } }
  // Quests: one short goal at a time, with a coin reward. Own key; the older keys keep their formats.
  // Depth, supplies, workshop, stars, daily set and session best. Own key.
  const META_KEY = 'castward-more-v1';
  let meta = C.moreRestore(read(META_KEY)), tune = C.tune(meta), rig = C.rigEffects(meta), session = null, sessionResult = '', lastDerby = null, rival = null, ghost = null;
  let condShift = 0, cond = G.conditionsOf(today(), 0, 'river', 0), sonarOn = false, cup = null;
  const saveMeta = () => { write(META_KEY, meta); tune = C.tune(meta); rig = C.rigEffects(meta); };
  const depthOpen = () => log.total >= C.unlocks.depth;
  const QUEST_KEY = 'castward-quests-v1', questCtx = () => ({ total: log.total, depth: depthOpen(), complete: Object.keys(log.collected).length >= G.species.length });
  let quest = C.questRestore(read(QUEST_KEY), questCtx());
  let sound = false; try { sound = localStorage.getItem('castward-sound') === 'on'; } catch {}
  const daily = G.daily(today()), WATER_ORDER = ['river', 'lake', 'ice', 'flats', 'offshore', 'reef'];

  /* ---------- Fish art (delegated to modular game-v5.js) ---------- */
  const { SHAPES, drawFish, drawShadow } = V5;
  // Species photos are white rectangles. Cut the white out once, then draw the cached canvas.
  const pics = Object.create(null);
  function loadFish(id) {
    let rec = pics[id];
    if (rec) return rec.cv || null;
    rec = pics[id] = { cv: null };
    const img = new Image();
    img.decoding = 'async';
    img.onload = () => {
      try {
        const w = img.naturalWidth, h = img.naturalHeight, c = document.createElement('canvas');
        c.width = w; c.height = h;
        const g = c.getContext('2d');
        g.drawImage(img, 0, 0);
        const im = g.getImageData(0, 0, w, h), d = im.data, row = w * 4;
        const corners = [0, row - 4, (h - 1) * row, h * row - 4];
        let br = 0, bgc = 0, bb = 0;
        for (const i of corners) { br += d[i]; bgc += d[i + 1]; bb += d[i + 2]; }
        br /= 4; bgc /= 4; bb /= 4;
        for (let i = 0; i < d.length; i += 4) {
          const dr = d[i] - br, dg = d[i + 1] - bgc, db = d[i + 2] - bb;
          const dist = Math.sqrt(dr * dr + dg * dg + db * db);
          if (dist < 34) d[i + 3] = dist < 14 ? 0 : Math.min(255, (dist - 14) * 12.5);
        }
        g.putImageData(im, 0, 0);
        rec.cv = c;
      } catch {}
    };
    img.src = FISH_ART + id + '-320.webp';
    return null;
  }
  function paintFish(c, sp, len, dir, tilt) {
    const pic = pics[sp.id] && pics[sp.id].cv;
    c.save(); c.rotate(tilt || 0); c.scale(dir < 0 ? -1 : 1, 1);
    if (pic) { const w = len * 1.42, h = w * pic.height / pic.width; c.drawImage(pic, -w * .58, -h * .48, w, h); }
    else drawFish(c, sp, len);
    c.restore();
  }

  /* ---------- Sound and touch feedback (small synth, off until the player turns it on) ---------- */
  let audio = null;
  function tone(freq, dur, type = 'sine', vol = .12, slide = 0) {
    if (!sound) return;
    try {
      audio = audio || new (window.AudioContext || window.webkitAudioContext)();
      if (audio.state === 'suspended') audio.resume();
      const o = audio.createOscillator(), g = audio.createGain(), t0 = audio.currentTime;
      o.type = type; o.frequency.setValueAtTime(freq, t0); if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(30, freq + slide), t0 + dur);
      g.gain.setValueAtTime(vol, t0); g.gain.exponentialRampToValueAtTime(.0008, t0 + dur);
      o.connect(g).connect(audio.destination); o.start(t0); o.stop(t0 + dur + .02);
    } catch {}
  }
  function hiss(dur, vol = .16, cut = 1400) {
    if (!sound) return;
    try {
      audio = audio || new (window.AudioContext || window.webkitAudioContext)();
      const n = Math.floor(audio.sampleRate * dur), buf = audio.createBuffer(1, n, audio.sampleRate), d = buf.getChannelData(0);
      for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 2);
      const s = audio.createBufferSource(), f = audio.createBiquadFilter(), g = audio.createGain();
      f.type = 'lowpass'; f.frequency.value = cut; g.gain.value = vol; s.buffer = buf; s.connect(f).connect(g).connect(audio.destination); s.start();
    } catch {}
  }
  const buzz = p => { try { if (navigator.vibrate) navigator.vibrate(p); } catch {} };

  /* ---------- Scene ---------- */
  let W = 0, H = 0, dpr = 1, hzY = 0, bg = document.createElement('canvas'), plate = null, plateFor = '';
  let water = 'river', place = null, pool = [], gear = C.effects(career);
  let phase = 'ready', fish = [], lure = null, cast = null, wait = null, F = null, hooked = null, lost = null;
  let t = 0, rings = [], drops = [], hold = false, aim = null, keyAim = false, paused = false, visible = true, streak = 0, lastCatch = null, tapStart = null, rodKick = 0;
  let shake = 0, boil = null, lift = null, aid = false, floaters = [], redTick = 0, flash = 0, goldIn = 2;
  // Light on the water. 0 is the scene as photographed. Dusk, night and dawn are low light.
  // Walleye, burbot and brown trout feed more in low light, so they bite more then.
  const LIGHTS = [{ name: '', casts: 4 }, { name: 'Dusk', casts: 3, mul: '#e9a583', a: .5 }, { name: 'Night', casts: 3, mul: '#27365f', a: .8 }, { name: 'Dawn', casts: 2, mul: '#b9c3dc', a: .5 }];
  const LOWLIGHT = ['walleye', 'burbot', 'brown-trout'];
  let light = (h => h >= 5 && h < 8 ? 3 : h >= 8 && h < 18 ? 0 : h >= 18 && h < 21 ? 1 : 2)(new Date().getHours()), lightCasts = 0;
  const lowNames = () => pool.filter(s => LOWLIGHT.includes(s.id)).map(s => s.name.toLowerCase());
  const told = {};
  const markPause = v => { paused = v; root.dataset.paused = v ? 'true' : 'false'; };
  markPause(false);
  const still = () => reducedQuery.matches;
  const proj = (u, d) => { const k = Math.pow(1 - d, 1.7); return { x: W / 2 + u * W * (.2 + .46 * Math.pow(1 - d, 1.2)), y: hzY + (H - hzY) * (.05 + .9 * k), s: .2 + .8 * Math.pow(1 - d, 1.3) }; };
  function unproj(x, y) { const k = clamp(((y - hzY) / (H - hzY) - .05) / .9, 0, 1), d = clamp(1 - Math.pow(k, 1 / 1.7), .14, .9); return { u: clamp((x - W / 2) / (W * (.2 + .46 * Math.pow(1 - d, 1.2))), -1, 1), d }; }

  function bake() {
    bg.width = canvas.width; bg.height = canvas.height;
    const c = bg.getContext('2d'), P = PLATES[water];
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (plate && plateFor === water) {
      const sc = Math.max(W / plate.naturalWidth, H / plate.naturalHeight), dw = plate.naturalWidth * sc, dh = plate.naturalHeight * sc;
      const oy = clamp(H * .37 - P.hz * dh, H - dh, 0); hzY = oy + P.hz * dh;
      c.drawImage(plate, (W - dw) / 2, oy, dw, dh);
    } else {
      hzY = H * .37; const w = G.waters[water];
      let g = c.createLinearGradient(0, 0, 0, hzY); g.addColorStop(0, w.sky[0]); g.addColorStop(1, w.sky[1]); c.fillStyle = g; c.fillRect(0, 0, W, hzY);
      g = c.createLinearGradient(0, hzY, 0, H); g.addColorStop(0, w.water[0]); g.addColorStop(1, w.water[1]); c.fillStyle = g; c.fillRect(0, hzY, W, H - hzY);
    }
    const L = LIGHTS[light];
    if (L.mul) {
      c.globalAlpha = L.a; c.globalCompositeOperation = 'multiply'; c.fillStyle = L.mul; c.fillRect(0, 0, W, H); c.globalCompositeOperation = 'source-over';
      const m = c.createLinearGradient(0, hzY - H * .12, 0, hzY + H * .1); m.addColorStop(0, 'rgba(255,255,255,0)'); m.addColorStop(.5, light === 2 ? 'rgba(150,175,230,.5)' : light === 3 ? 'rgba(255,240,225,.75)' : 'rgba(255,170,110,.6)'); m.addColorStop(1, 'rgba(255,255,255,0)');
      c.globalAlpha = .55; c.fillStyle = m; c.fillRect(0, hzY - H * .12, W, H * .22); c.globalAlpha = 1;
    }
    // Soft edges so the labels stay readable. Baked once.
    let g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, 'rgba(8,20,18,.42)'); g.addColorStop(.16, 'rgba(8,20,18,0)'); g.addColorStop(.72, 'rgba(8,20,18,0)'); g.addColorStop(1, 'rgba(8,20,18,.5)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  }
  function resize() {
    W = canvas.clientWidth; H = canvas.clientHeight; if (!W || !H) return;
    dpr = Math.min(window.devicePixelRatio || 1, W < 700 ? 2 : 1.5);
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr); bake();
  }
  function loadPlate() {
    const P = PLATES[water], want = water, img = new Image();
    img.decoding = 'async'; img.onload = () => { if (want !== water) return; plate = img; plateFor = want; bake(); };
    const need = Math.max(W * dpr, H * dpr * 1.5) * .55, sizes = Object.keys(P.sizes).map(Number).sort((a, b) => a - b);
    img.src = P.sizes[sizes.find(n => n >= need) || sizes[sizes.length - 1]];
  }

  /* ---------- Fish in the water ---------- */
  function kindOf(sp, prof) {
    if (prof.jump) return 'jump';
    if (prof.run >= 4.2 || sp.shape === 'tuna' || sp.id === 'wahoo' || sp.id === 'barracuda') return 'run';
    if (prof.force >= 1.3 || sp.shape === 'sturgeon' || sp.shape === 'pike' || sp.id === 'grouper' || sp.id === 'giant-trevally') return 'deep';
    if (sp.shape === 'bass' || sp.shape === 'perch') return 'shake';
    return 'pull';
  }
  function pickSpecies() {
    const fit = depthOpen() && C.lureDepth[career.equipped.lure] === meta.depth;
    const condFit = depthOpen() && meta.depth === cond.optimalDepth, lureFit = career.equipped.lure === cond.recommendedLure;
    const bonus = ((gear.attraction || 1) - 1) * .12 + tune.tier + (fit ? .06 : 0) + cond.rarityBonus + (condFit ? .04 : 0) + (lureFit ? cond.lureBonus : 0), r = Math.random();
    const tier = !log.total ? 'common' : r > .955 - bonus ? 'legendary' : r > .68 - bonus ? 'rare' : 'common';
    let list = pool.filter(s => s.rarity === tier); if (!list.length) list = pool;
    const wts = list.map(s => (depthOpen() ? C.depthWeight(s.id, meta.depth) : 1) * (C.depthOf[s.id] === cond.optimalDepth ? 1.35 : 1) * (light && LOWLIGHT.includes(s.id) ? 3 : 1));
    let roll = Math.random() * wts.reduce((a, b) => a + b, 0), i = 0;
    while (i < list.length - 1 && (roll -= wts[i]) > 0) i++;
    return list[i];
  }
  function setDepth(d) {
    if (phase !== 'ready' || !depthOpen() || d === meta.depth) return;
    meta.depth = d; saveMeta(); tone(520 - d * 110, .07, 'triangle', .06);
    fish = fish.map(f => f.state === 'cruise' && !f.gold ? Object.assign(spawn(false), { u: f.u, d: f.d, dir: f.dir, alpha: Math.min(f.alpha, .35) }) : f);
    renderRig();
  }
  function nextLure() {
    const own = ['spinner', 'fly', 'jig'].filter(id => career.owned.includes(id)), order = [null, ...own], cur = order.indexOf(career.equipped.lure || null), next = order[(cur + 1) % order.length];
    if (next) career.equipped.lure = next; else delete career.equipped.lure;
    save(); hud(); tone(600, .06, 'triangle', .06);
  }
  function spawn(edge, gold, forceBoss) {
    const dir = Math.random() < .5 ? -1 : 1;
    if (forceBoss || (gold && log.total >= 2 && Math.random() < .2)) {
      const bs = G.bossSpecimen(typeof forceBoss === 'object' ? forceBoss : G.bossFor(water));
      return { sp: bs.sp, spec: { length: bs.length, weight: bs.weight, size: bs.size }, gold: true, boss: bs.boss, life: 20, u: -dir * .88, d: rand(.42, .66), dir, speed: .075, wig: rand(0, TAU), state: 'cruise', alpha: 0, big: 1.48 };
    }
    const sp = pickSpecies(); let spec = G.specimen(sp, Math.random, 0);
    if (gold) { const u = rand(.74, .97), length = Math.round(sp.min + (sp.max - sp.min) * u); spec = { length, size: u, weight: Math.max(.01, Math.round(G.weightAt(sp, length) * rand(.94, 1.06) * 100) / 100) }; }
    return { sp, spec, gold: !!gold, boss: null, life: 16, u: gold ? -dir * .92 : edge ? -dir * 1.25 : rand(-.75, .75), d: gold ? rand(.4, .66) : rand(.3, .78), dir, speed: gold ? .085 : rand(.045, .1), wig: rand(0, TAU), state: 'cruise', alpha: 0, big: .75 + Math.min(1.5, spec.length / 95) };
  }
  const fishCount = () => 4 + ((gear.cast || 1) >= 1.2 ? 1 : 0) + ((gear.cast || 1) >= 1.45 ? 1 : 0);
  function stock() { fish = []; for (let i = 0; i < fishCount(); i++) fish.push(spawn(false)); if (!log.total) { fish[0].u = .08; fish[0].d = .5; fish[0].speed = .03; } }
  function setWater(w, p) {
    water = w; place = p || null;
    cond = G.conditionsOf(today(), light, water, condShift);
    pool = place ? C.targets(place) : G.species.filter(s => s.water === w);
    if (!pool.length) pool = G.species.filter(s => s.water === w);
    career.place = place ? place.id : null; write('castward-water', w);
    phase = 'ready'; lure = null; F = null; hooked = null; hold = false; stock(); loadPlate(); bake(); hud(); hint(); save();
    const mine = pool; setTimeout(() => { if (mine === pool) mine.forEach(s => loadFish(s.id)); }, 900);
  }

  /* ---------- Player actions ---------- */
  function toReady() {
    phase = 'ready'; lure = null; lost = null;
    if (lightCasts >= LIGHTS[light].casts) {
      light = (light + 1) % LIGHTS.length; lightCasts = 0; bake(); stock(); hud();
      const n = lowNames(), who = n.length ? n.join(' and ').replace(/^./, c => c.toUpperCase()) + (n.length > 1 ? ' bite' : ' bites') + ' more in low light.' : '';
      toast(light ? LIGHTS[light].name + '. ' + (who || 'The light is low.') : 'Full daylight.');
    } else if (log.total && !fish.some(f => f.gold) && --goldIn <= 0) addGold();
    hint(); hud();
  }
  function addGold(boss) { goldIn = 4 + Math.floor(Math.random() * 3); const f = spawn(true, true, boss); fish.push(f); toast(f.boss ? '👑 Boss Leviathan: ' + f.boss.name + ' spotted!' : 'A trophy fish. Cast on the gold shadow.'); buzz(f.boss ? [40, 40, 80] : 30); tone(f.boss ? 660 : 880, .18, 'triangle', .08, 440); return f; }
  function burst(x, y, col, n) { if (still()) return; for (let i = 0; i < n && drops.length < 200; i++) { const a = rand(0, TAU), v = rand(90, 300); drops.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 140, life: rand(.5, 1), r: rand(1.6, 3.6), c: i % 3 ? col : '#fff' }); } }
  function castTo(x, y) {
    if (phase !== 'ready') return;
    if (C.firstCast(career)) save();
    aid = !log.total;
    const p = unproj(x, Math.max(y, hzY + (H - hzY) * .08));
    cast = { from: rodTip(), to: p, t: 0 }; lure = { ...p }; phase = 'cast'; rodKick = 1; keyAim = false; hideCard();
    hiss(.28, .1, 2600); hint();
  }
  function splashAt(u, d, n = 10, big = 1) {
    rings.push({ u, d, age: 0, big });
    if (still()) return;
    const p = proj(u, d);
    for (let i = 0; i < n && drops.length < 140; i++) drops.push({ x: p.x + rand(-6, 6) * p.s * big, y: p.y, vx: rand(-60, 60) * p.s * big, vy: rand(-190, -70) * p.s * big, life: rand(.35, .7), r: rand(1, 2.4) * p.s * big + .6 });
  }
  function startWait() {
    phase = 'wait'; splashAt(lure.u, lure.d, 9, .8); hiss(.16, .14, 900); tone(190, .12, 'sine', .1, -90);
    if (aid) {
      const sp = pool.find(s => s.rarity === 'common') || pool[0];
      let best = fish.find(f => f.sp.rarity === 'common');
      if (!best) { best = spawn(false); fish.push(best); }
      if (best.sp.rarity !== 'common') best.sp = sp;
      best.u = lure.u; best.d = lure.d; best.alpha = 1; best.state = 'cruise';
      wait = { fish: best, t: 0, delay: .2, near: 0, seq: null, step: 0, stepT: 0, dip: 0, quality: 1, aid: true };
      aid = false; toast('A fish is on your cast'); hint(); return;
    }
    let best = null, bd = 9;
    for (const f of fish) { if (f.state !== 'cruise') continue; const dd = Math.hypot(f.u - lure.u, (f.d - lure.d) * 2.2); if (dd < bd) { bd = dd; best = f; } }
    if (!best) { best = spawn(true); fish.push(best); bd = 1; }
    const boost = (gear.attraction || 1) * tune.attract * rig.action * cond.strikeRate, first = !log.total, cad = G.cadenceForLure(career.equipped.lure || null);
    wait = { fish: best, t: 0, delay: clamp((bd < .3 ? rand(.25, .6) : bd < .62 ? rand(.6, 1.1) : rand(1.1, 1.8)) / boost, .18, 2.0), near: bd, seq: null, step: 0, stepT: 0, dip: 0, quality: bd < .3 ? 1 : bd < .62 ? .5 : .15, cad, cadPhase: 0, cadHits: 0 };
    if (first) wait.delay = Math.min(wait.delay, 1);
    toast(bd < .3 ? 'Right on the fish' : bd < .62 ? 'Close. It saw the splash.' : 'A long way from a fish');
    hint();
  }
  function tapWait() {
    if (!wait) return;
    const cur = wait.seq && wait.seq[wait.step];
    if (cur && cur[0] === 'nib') { toast('Wait. Tap when the float goes under.'); wait.seq.splice(wait.step + 1, 0, ['pause', .5]); return; }
    if (wait.cad && !wait.aid) {
      const synced = wait.cadHits === 0 || (wait.cadPhase >= .5 && wait.cadPhase <= .99);
      wait.cadPhase = 0;
      if (synced && wait.cadHits < 5) { wait.cadHits++; floaters.push({ text: 'Sync x' + wait.cadHits, u: lure.u, d: lure.d, age: 0, col: '#ffd678' }); tone(620 + wait.cadHits * 75, .05, 'triangle', .06); }
    }
    if (wait.fish.state === 'cruise') wait.t += wait.cadHits ? .85 : .7;
    rings.push({ u: lure.u, d: lure.d, age: 0, big: .5 }); rodKick = .4; tone(520, .04, 'triangle', .04);
  }
  function hook() {
    hooked = wait.fish; hooked.state = 'hooked';
    const sp = hooked.sp, cadRes = G.evalCadence(career.equipped.lure || null, wait.cad ? wait.cad.id : 'twitch', wait.cadHits || 0);
    if (cadRes.hits >= 2 && !hooked.boss) { const u = clamp(hooked.spec.size + cadRes.trophyBonus, 0, .99), nl = Math.min(sp.max, Math.round(sp.min + (sp.max - sp.min) * u)); if (nl > hooked.spec.length) { hooked.spec.length = nl; hooked.spec.size = u; hooked.spec.weight = Math.max(.01, Math.round(G.weightAt(sp, nl) * 100) / 100); } }
    const prof = hooked.boss ? G.bossFightProfile(hooked.boss, hooked.spec.size) : G.fightProfile(sp, hooked.spec.size), kind = kindOf(sp, prof);
    const runs = hooked.boss ? 5 : hooked.gold ? (sp.rarity === 'legendary' ? 5 : sp.rarity === 'rare' ? 3 : 2) : sp.rarity === 'legendary' ? 4 + (hooked.spec.size > .5 ? 1 : 0) : sp.rarity === 'rare' ? 2 + (hooked.spec.size > .6 ? 1 : 0) : 1 + (hooked.spec.size > .7 ? 1 : 0);
    const hard = hooked.boss ? 1.65 : sp.rarity === 'legendary' ? 1.6 : sp.rarity === 'rare' ? 1.25 : 1;
    F = { hard, prof, kind, dist: 7 + lure.d * 24, tension: .38, stamina: 1, mode: 'pull', modeT: log.total ? rand(1.4, 2.4) : 3, runs: log.total ? runs : 1, time: 0, zone: 0, red: 0, slack: 0, u: lure.u, dir: Math.random() < .5 ? -1 : 1, jump: 0, clean: true, click: 0, flow: 0, smooth: false, gold: hooked.gold, boss: hooked.boss || null, bossPhase: hooked.boss ? 1 : 0, cadHits: cadRes.hits, wear: 0, loose: 0, net: null, missed: false, ease: log.total < 5 ? 1.6 : 1 };
    const quick = !!wait.seq && wait.stepT < (.45 + rig.hookup);
    if (quick) { F.stamina = .85; F.quick = true; }
    floaters.push({ text: hooked.boss ? '👑 ' + hooked.boss.name : hooked.gold ? 'Trophy fish on!' : quick ? 'Fast strike!' : 'Fish on!', u: lure.u, d: lure.d, age: 0, col: hooked.boss || quick || hooked.gold ? '#ffd678' : '#fff' });
    phase = 'fight'; hold = false; if (!still()) { shake = 1; flash = 1; } loadFish(sp.id);
    buzz(60); tone(330, .1, 'square', .08, 200); splashAt(lure.u, lure.d, still() ? 6 : 14, 1.2);
    if (!told[kind]) { told[kind] = true; const msg = { jump: 'Jumper: let go when it jumps', run: 'Long run: let go until it stops', deep: 'Heavy fish: let go before the bar turns red', shake: 'Head shaker: keep reeling when it shakes' }[kind]; if (msg) toast(msg); }
    hint();
  }
  function castDone() { if (meta.scent > 0) meta.scent--; saveMeta(); }
  function endCast(reason) {
    lost = { t: 0, reason }; phase = 'lost'; hold = false; lightCasts++;
    if (streak > 1) floaters.push({ text: 'Streak lost', u: 0, d: .5, age: 0, col: '#ff9d85' });
    streak = 0; C.questEvent(quest, { type: 'lose' }); write(QUEST_KEY, quest); C.dailyEvent(career, meta, today(), { type: 'lose' }, false, questCtx()); castDone();
    if (cup && cup.active) { const cr = C.cupRecordCast(cup, 0, ''); if (cr.roundComplete) { C.cupResolveRound(career, meta, cup); saveMeta(); save(); setTimeout(() => openSheet('cc-cup-sheet', renderCup), 600); } }
    hud();
    if (hooked) { hooked.state = 'flee'; hooked = null; }
    if (wait && wait.fish && wait.fish.state !== 'cruise') wait.fish.state = 'flee';
    F = null; wait = null; hint();
  }
  function land() {
    const sp = hooked.sp, sz = hooked.spec, date = today();
    const entry = { id: sp.id, species: sp.name, water: G.waters[water].name, length: sz.length, weight: sz.weight, date }, rankWas = C.rank(C.rankPoints(log.collected, book)).name;
    const isNew = !log.collected[sp.id], bestSpecies = !log.collected[sp.id] || sz.length > log.collected[sp.id].length;
    if (bestSpecies) log.collected[sp.id] = entry;
    const bestWeight = !log.best || sz.weight > log.best.weight; if (bestWeight) log.best = entry;
    log.total++; log.log.unshift(entry); log.log = log.log.slice(0, 12);
    const bk = book[sp.id] || (book[sp.id] = { n: 0, w: 0, l: 0 }); bk.n++; bk.w = Math.max(bk.w, sz.weight); bk.l = Math.max(bk.l, sz.length); write(BOOK_KEY, book);
    const challenge = !place && water === daily.water && (log.daily[date] || 0) < 3;
    if (challenge) log.daily[date] = (log.daily[date] || 0) + 1;
    const clean = F.clean, quick = !!F.quick, smooth = !!F.smooth, gold = !!hooked.gold, boss = hooked.boss || null, cadHits = F.cadHits || 0, before = C.level(career), xp0 = career.xp; lightCasts++; streak++;
    const reward = C.land(career, place, entry, clean, date, challenge);
    const bossRes = boss ? C.recordBoss(career, meta, boss.id) : null;
    if (bossRes && bossRes.coins) reward.coins += bossRes.coins;
    const ev = { type: 'land', id: sp.id, rarity: sp.rarity, trophy: !!reward.trophy, quick, clean, smooth, low: !!light, isNew, depth: depthOpen() ? meta.depth : 1, net: !!F.net && !F.missed };
    const extra = C.bonus(ev, streak, reward.coins); if (cadHits >= 2) extra.parts.push(['Cadence Sync x' + cadHits, cadHits * 8]); extra.coins = extra.parts.reduce((n, p) => n + p[1], 0); career.coins += extra.coins; career.xp += extra.xp;
    quest.best = Math.max(quest.best, streak);
    const questDone = C.questEvent(quest, ev, questCtx()); if (questDone) { career.coins += questDone.coins; career.xp += 40; } write(QUEST_KEY, quest);
    const dz = C.dailyEvent(career, meta, date, ev, (log.daily[date] || 0) >= 3, questCtx()), stars = C.starsClaim(career, meta, sp.water, log.collected, book);
    if (session) { session.w += sz.weight; session.n++; if (sz.weight > (session.bestW || 0)) { session.bestW = sz.weight; session.bestName = sp.name; } }
    let cupDone = false;
    if (cup && cup.active) { const cr = C.cupRecordCast(cup, sz.weight, sp.name); if (cr.roundComplete) { C.cupResolveRound(career, meta, cup); cupDone = true; } }
    checkGhost(sz.weight, session ? session.w : 0, cup ? cup.totalBag : 0);
    let beatRival = false, rivalDiff = 0;
    if (rival && rival.kind === 'catch' && !rival.beaten && sz.weight > rival.weightKg) {
      rival.beaten = true; beatRival = true; rivalDiff = sz.weight - rival.weightKg;
      floaters.push({ text: 'CROWN CLAIMED!', u: hooked.u, d: .24, age: 0, col: '#ffd678' });
      renderRival();
    }
    const xp = Math.max(10, Math.round((career.xp - xp0) * C.xpScale(before))); career.xp = xp0 + xp;
    const lv = C.level(career), opened = lv > before ? places.filter(p => p.level > before && p.level <= lv) : [];
    const news = []; if (log.total === C.unlocks.depth) news.push('<b>New</b> Choose the hook depth before each cast');
    for (const [key, text] of [['session', 'A 3-minute session. Tap the quest.'], ['workshop', 'The workshop in Tackle'], ['setup', 'Line setups in Tackle']]) if (before < C.unlocks[key] && lv >= C.unlocks[key]) news.push('<b>New</b> ' + text);
    const rankNow = C.rank(C.rankPoints(log.collected, book)).name, newRank = rankNow !== rankWas ? rankNow : '';
    if (bestSpecies && !isNew) floaters.push({ text: 'New record!', u: hooked.u, d: .3, age: 0, col: '#ffd678' });
    castDone();
    lastCatch = { xp, sp, sz, entry, isNew, bestSpecies, bestWeight, reward, extra, questDone, opened, dz, stars, news, newRank, gold, boss, bossRes, cupDone, smooth, clean, quick, beatRival, rivalDiff, streakNow: streak, light: LIGHTS[light].name, levelUp: lv > before, dailyDone: challenge && log.daily[date] === 3 };
    { const q = proj(hooked.u, .16); burst(q.x, q.y - H * .1, sp.rarity === 'legendary' || gold ? '#f3cf6e' : sp.rarity === 'rare' ? '#9fd6e0' : '#eaf2e6', sp.rarity === 'common' && !gold ? 14 : 36); }
    lift = { sp, u: hooked.u, dir: hooked.dir || 1, big: hooked.big, t: 0, card: false };
    loadFish(sp.id); splashAt(hooked.u, .12, still() ? 4 : 14, 1.5);
    fish = fish.filter(f => f !== hooked); fish.push(spawn(true)); hooked = null; F = null; wait = null; lure = null; hold = false;
    phase = 'landed'; save(); buzz(sp.rarity === 'common' && !gold ? [40, 60, 120] : [40, 50, 80, 50, 200]);
    [523, 659, 784, 1046].forEach((f, i) => setTimeout(() => tone(f, .28, 'triangle', .1), i * 90));
    hud(); renderLog(); renderDaily(); hint();
  }

  /* ---------- Simulation ---------- */
  function rodTip() { return { x: W * (W < 700 ? .6 : .58), y: H * .615 }; }
  function step(dt) {
    t += dt; rodKick = Math.max(0, rodKick - dt * 2.2);
    if (session && phase !== 'landed') { const was = Math.ceil(session.left); session.left -= dt; if (session.left <= 0 && (phase === 'ready' || phase === 'lost')) return endSession(); if (Math.ceil(session.left) !== was) sessionHud(); }
    for (const f of fish) {
      f.alpha = Math.min(1, f.alpha + dt * .7); f.wig += dt * (f.state === 'cruise' ? 5 : 11);
      if (f.gold && f.state === 'cruise' && phase === 'ready' && (f.life -= dt) <= 0) { f.state = 'flee'; toast('The trophy fish left.'); hint(); }
      if (f.state === 'cruise') { f.u += f.dir * f.speed * dt; f.d = clamp(f.d + Math.sin(t * .35 + f.wig * .02) * .012 * dt, .24, .82); if (Math.abs(f.u) > 1.3) f.dir = f.u > 0 ? -1 : 1; }
      else if (f.state === 'approach' && lure) { const dx = lure.u - f.u, dd = lure.d - f.d, m = Math.hypot(dx, dd * 2.2); f.dir = dx >= 0 ? 1 : -1; if (m > .035) { const v = .62 * dt / m; f.u += dx * v; f.d += dd * v; } }
      else if (f.state === 'flee') { f.u += f.dir * .9 * dt; f.alpha = Math.max(0, f.alpha - dt * 1.6); }
    }
    if (fish.some(f => f.state === 'flee' && (f.alpha <= 0 || Math.abs(f.u) > 1.4))) { fish = fish.filter(f => !(f.state === 'flee' && (f.alpha <= 0 || Math.abs(f.u) > 1.4))); while (fish.length < fishCount()) fish.push(spawn(true)); }
    if (phase === 'ready' && Math.random() < dt * .22 && !still()) { const f = fish[Math.floor(Math.random() * fish.length)]; if (f && f.state === 'cruise' && Math.abs(f.u) < 1) rings.push({ u: f.u, d: f.d, age: 0, big: .45 }); }
    if (phase === 'cast') { cast.t += dt / .62; if (cast.t >= 1) startWait(); }
    else if (phase === 'wait' || phase === 'strike') {
      const f = wait.fish; wait.t += dt;
      if (phase === 'wait' && wait.cad && !wait.aid) wait.cadPhase = ((wait.cadPhase || 0) + dt / wait.cad.interval) % 1;
      if (f.state === 'cruise' && wait.t > wait.delay) f.state = 'approach';
      if (f.state === 'approach' && Math.hypot(f.u - lure.u, (f.d - lure.d) * 2.2) < .05 && !wait.seq) {
        const n = wait.aid ? 0 : !log.total ? 1 : Math.floor(Math.random() * 3), seq = [['pause', wait.aid ? .35 : rand(.35, .7)]];
        for (let i = 0; i < n; i++) seq.push(['nib', .32], ['pause', rand(.45, 1)]);
        seq.push(['strike', (wait.aid || !log.total ? 2.8 : f.sp.rarity === 'legendary' ? 1 : 1.25) * (gear.stealth || 1) * rig.stealth * tune.strike]); wait.seq = seq; wait.step = 0; wait.stepT = 0;
      }
      if (wait.seq) {
        const cur = wait.seq[wait.step]; wait.stepT += dt;
        if (wait.stepT === dt && cur[0] === 'nib') { rings.push({ u: lure.u, d: lure.d, age: 0, big: .4 }); tone(240, .05, 'sine', .05); buzz(12); }
        if (cur[0] === 'strike' && phase !== 'strike') { phase = 'strike'; boil = { u: lure.u, d: lure.d, t: 0 }; splashAt(lure.u, lure.d, still() ? 4 : 8, .9); tone(160, .16, 'sine', .14, -70); buzz(90); hint(); }
        wait.dip = cur[0] === 'nib' ? Math.sin(Math.min(1, wait.stepT / cur[1]) * Math.PI) * .45 : cur[0] === 'strike' ? Math.min(1, wait.stepT * 9) : 0;
        if (wait.stepT >= cur[1]) { if (cur[0] === 'strike') endCast('miss'); else { wait.step++; wait.stepT = 0; } }
      }
    }
    else if (phase === 'fight') fight(dt);
    else if (phase === 'lost') { lost.t += dt; if (lost.t > 2.3) toReady(); }
    shake = Math.max(0, shake - dt / .28); flash = Math.max(0, flash - dt / .22);
    if (boil) { boil.t += dt; if (boil.t > .7) boil = null; }
    if (lift) { lift.t += dt; if (!lift.card && lift.t > (still() ? .08 : .82)) { lift.card = true; if (phase === 'landed') showCard(); } if (lift.t > 1.35) lift = null; }
    for (const r of rings) r.age += dt; rings = rings.filter(r => r.age < 1.5);
    if (floaters.length) { for (const q of floaters) q.age += dt; floaters = floaters.filter(q => q.age < 1.1); }
    for (const p of drops) { p.life -= dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 420 * dt; } drops = drops.filter(p => p.life > 0);
  }
  function fight(dt) {
    const f = F;
    if (f.net) { f.net.t += dt; hooked.u = f.u += (0 - f.u) * Math.min(1, dt * 2); hooked.d += (.36 - hooked.d) * Math.min(1, dt * 6); if (!still() && Math.random() < dt * 5) splashAt(f.u + rand(-.04, .04), hooked.d, 2, .7); if (f.net.t > 3.3) netMiss(); return; }
    const tired = f.stamina <= 0, air = f.jump > .12, reel = hold && !air;
    const runScale = f.kind === 'run' ? Math.min(1.28, f.prof.run / 2.8) : 1;
    f.time += dt; f.modeT -= dt;
    if (f.modeT <= 0) {
      if (f.mode !== 'pull') { f.mode = 'pull'; f.modeT = rand(2.2, 3.4); hint(); }
      else if (f.runs > 0 && !tired) {
        f.runs--; f.dir = -f.dir;
        // A head shaker does not run. It shakes, and a loose line lets the hook go.
        if (f.kind === 'shake') { f.mode = 'shake'; f.modeT = rand(1.4, 2); buzz([20, 30, 20, 30, 20]); tone(220, .3, 'square', .06, 60); }
        else { f.mode = 'run'; f.modeT = rand(1.3, 2) * runScale / (gear.control || 1); if (f.kind === 'jump') f.jump = 1; buzz([30, 40, 30]); tone(140, .25, 'sawtooth', .07, 120); }
        splashAt(f.u, fishD(), still() ? 4 : 12, 1.2); if (!still()) shake = .55; hint();
      } else { f.mode = 'pull'; f.modeT = 2.5; }
    }
    const jumping = f.jump > .12, run = f.mode === 'run', shaking = f.mode === 'shake';
    let rise = (run ? 1.05 * f.prof.force * f.hard : shaking ? .1 : tired ? .06 : .23 * f.prof.force) * rig.tension;
    if (f.kind === 'deep') rise *= 1.32;
    if (jumping && hold) f.tension += dt * 1.5 * f.hard;
    else if (reel) f.tension += dt * rise / ((gear.strength || 1) * rig.strength);
    else f.tension -= dt * (run ? .85 : shaking ? 1.1 : .55);
    if ((run || jumping) && !hold) f.tension = Math.max(f.tension, .22);
    f.tension = clamp(f.tension, 0, 1);
    const zone = f.tension > .3 && f.tension < .8, slow = .72 + .28 * f.prof.duration;
    const flowWas = f.flow;
    if (f.tension >= .8) f.flow = 0; else if (zone && reel) f.flow = Math.min(1, f.flow + dt / 2.2);
    if (flowWas < 1 && f.flow >= 1) { const first = !f.smooth; f.smooth = true; if (first) hint(); floaters.push({ text: 'Smooth reel!', u: f.u, d: fishD(), age: 0, col: '#ffd678' }); buzz(25); tone(990, .12, 'triangle', .08, 500); }
    else if (flowWas >= .45 && !f.flow) floaters.push({ text: 'Too tight', u: f.u, d: fishD(), age: 0, col: '#ff9d85' });
    const reelK = (f.kind === 'deep' && zone ? 1.18 : 1) * (zone ? 1 + .7 * f.flow : 1);
    if (jumping) {}
    else if (reel) f.dist -= dt * (run ? -.5 : shaking ? 1.1 : zone ? 3.3 * reelK : f.tension >= .8 ? 1.3 : 1.9) * (gear.reel || 1) * tune.reel * rig.reel * (tired ? 1.3 : 1) / slow;
    else f.dist += dt * (run ? 2.4 / runScale : .3);
    f.stamina -= dt * (run ? .2 : shaking ? .16 : reel ? .1 : .025) / f.prof.duration;
    if (f.boss && f.bossPhase === 1 && f.stamina <= .66) { f.bossPhase = 2; f.mode = 'run'; f.modeT = 1.6; f.runs++; floaters.push({ text: 'BOSS PHASE 2: DEEP SURGE!', u: f.u, d: fishD(), age: 0, col: '#ff8a6b' }); toast(f.boss.name + ' surges into Phase 2!'); }
    else if (f.boss && f.bossPhase === 2 && f.stamina <= .33) { f.bossPhase = 3; f.mode = 'run'; f.modeT = 1.7; f.runs++; floaters.push({ text: 'FINAL PHASE: LAST STAND!', u: f.u, d: fishD(), age: 0, col: '#ffd678' }); toast(f.boss.name + ' makes its Final Stand!'); }
    if (tired && f.mode === 'pull' && !f.tiredSaid) { f.tiredSaid = true; toast('It is tired. Bring it in.'); }
    if (zone && reel) f.zone += dt;
    f.red = f.tension >= .97 ? f.red + dt : Math.max(0, f.red - dt * 2); if (f.tension > .9) f.clean = false;
    if (f.tension >= .8) f.wear += dt / (WEAR_TIME * tune.wear * rig.wear * (gear.strength || 1) * f.ease);
    f.loose = shaking && !hold ? f.loose + dt : Math.max(0, f.loose - dt * .5);
    if (f.tension > .82 && hold) { redTick -= dt; if (redTick <= 0) { redTick = .22; buzz(18); tone(420 + f.tension * 500, .03, 'square', .03); } }
    f.slack = f.tension <= .02 && f.mode === 'pull' && !jumping ? f.slack + dt : 0;
    f.dist = clamp(f.dist, 0, 46);
    const span = f.kind === 'deep' ? .28 : .8;
    const target = run ? f.dir * span : f.dir * .3 * Math.sin(f.time * 1.3) + (shaking ? Math.sin(f.time * 26) * .09 : 0);
    f.u += (target - f.u) * Math.min(1, dt * (run ? (f.kind === 'deep' ? .7 : 1.6) : shaking ? 9 : .9));
    hooked.u = f.u; hooked.d = fishD(); hooked.dir = shaking ? (Math.sin(f.time * 26) > 0 ? 1 : -1) : run && f.kind !== 'deep' ? f.dir : -Math.sign(f.u || 1);
    if (f.jump > 0) { const was = f.jump; f.jump -= dt / .95; if (was > .05 && f.jump <= .05) { f.dist += 1.5; splashAt(f.u, fishD(), still() ? 3 : 16, 1.5); hiss(.28, .18, 800); } }
    if (reel && !run) { f.click -= dt; if (f.click <= 0) { f.click = zone ? .07 - .03 * f.flow : .12; tone(1700 + 500 * f.flow, .012, 'square', .02); } }
    if (!still() && Math.random() < dt * (run || shaking ? 8 : 2.2)) splashAt(f.u + rand(-.03, .03), fishD(), 2, .65);
    if (f.red > (f.hard > 1.5 ? .4 : f.hard > 1 ? .5 : .6) * f.ease || f.wear >= 1) {
      if (meta.leader > 0) { meta.leader--; saveMeta(); f.red = 0; f.wear = Math.min(f.wear, .5); f.tension = .45; hold = false; toast('The shock leader saved the line.'); buzz(60); }
      else { tone(900, .08, 'sawtooth', .12, -700); buzz(160); endCast(f.wear >= 1 ? 'wear' : 'snap'); }
    }
    else if (f.loose > tune.shake) endCast('shook');
    else if (f.slack > 3.6) endCast('slack');
    else if (f.dist <= 4) { if (f.gold || hooked.sp.rarity === 'legendary') { f.net = { t: 0 }; f.dist = 4; f.mode = 'pull'; hold = false; buzz(40); tone(700, .1, 'triangle', .08, 200); hint(); } else land(); }
  }
  // The net: a trophy or legendary fish at the rod. Tap when the ring is on the gold band. A miss sends the fish out again.
  const WEAR_TIME = 1.9, netGood = () => { const k = (F.net.t % 1.1) / 1.1; return k > .58 && k < .92; };
  function netTap() { if (F.net.t < .2) return; if (netGood()) land(); else netMiss(); }
  function netMiss() { F.missed = true; F.net = null; F.dist = 11; F.mode = 'run'; F.modeT = 1.1; F.tension = .3; hold = false; floaters.push({ text: 'Missed the net', u: F.u, d: .2, age: 0, col: '#ff9d85' }); buzz([30, 30, 60]); splashAt(F.u, .1, still() ? 4 : 14, 1.3); hint(); }
  const fishD = () => clamp((F.dist - 4) / 34 + (F.kind === 'deep' ? .16 : 0), F.kind === 'deep' ? .24 : .03, .88);

  /* ---------- Drawing ---------- */
  function drawBoil() {
    if (!boil) return;
    const p = proj(boil.u, boil.d), k = boil.t / .7;
    ctx.save();
    for (let i = 0; i < 3; i++) {
      const a = Math.max(0, .62 - k * (.65 + i * .1)), rad = (12 + k * 52 + i * 9) * p.s;
      ctx.strokeStyle = 'rgba(255,255,255,' + a + ')'; ctx.lineWidth = 2.1 - i * .35;
      ctx.beginPath(); ctx.ellipse(p.x, p.y, rad, rad * .36, 0, 0, TAU); ctx.stroke();
    }
    if (!still()) for (let i = 0; i < 6; i++) {
      const a = (k * 1.35 + i * .16) % 1, ang = i * 1.05 + .4;
      ctx.globalAlpha = (1 - a) * .8; ctx.fillStyle = '#fff';
      ctx.beginPath(); ctx.arc(p.x + Math.cos(ang) * a * 24 * p.s, p.y - a * 32 * p.s, (2.3 - a) * p.s + .4, 0, TAU); ctx.fill();
    }
    ctx.restore();
  }
  function draw() {
    const CW = canvas.width, CH = canvas.height, P = PLATES[water];
    const sh = shake > 0 && !still() ? shake * 6 : 0, ox = sh ? Math.sin(t * 70) * sh : 0, oy = sh ? Math.cos(t * 49) * sh * .6 : 0;
    ctx.setTransform(1, 0, 0, 1, ox * dpr, oy * dpr); ctx.drawImage(bg, 0, 0);
    if (!still()) {
      // The photo water moves: thin rows shift sideways, more near the camera.
      const y0 = Math.ceil(hzY * dpr) + 2, stepPx = Math.max(2, Math.round(2.5 * dpr)), span = CH - y0;
      for (let y = y0; y < CH; y += stepPx) { const k = (y - y0) / span, ph = 46 * Math.sqrt(k); const off = (Math.sin(ph - t * 1.5) * (.5 + k * 3.4) + Math.sin(ph * 2.7 + t * 2.2) * k * 1.3) * dpr; ctx.drawImage(bg, 0, y, CW, stepPx, off, y, CW, stepPx); }
    }
    ctx.setTransform(dpr, 0, 0, dpr, ox * dpr, oy * dpr);
    if (!still()) { ctx.strokeStyle = 'rgba(255,255,255,.1)'; for (let i = 0; i < 22; i++) { const k = Math.pow((i * .618) % 1, 1.6), y = hzY + (H - hzY) * (.04 + .9 * k), len = (10 + (i % 5) * 9) * (.3 + k * 1.3), x = ((i * 173 + t * (9 + (i % 4) * 5) * (.3 + k)) % (W + 120)) - 60; ctx.lineWidth = .6 + k; ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + len / 2, y + Math.sin(t * 1.4 + i) * 1.6 * k, x + len, y); ctx.stroke(); } }
    // Fish under the surface.
    const base = Math.max(112, Math.min(W, 900) * .2);
    for (const f of fish) {
      if (f === hooked && F && F.jump > 0) continue;
      const p = proj(f.u, f.d), len = base * f.big * p.s, isHooked = f === hooked;
      drawShadow(ctx, p.x, p.y, len, f.dir, f.wig, f.alpha * (isHooked ? .82 : f.state === 'approach' ? .74 : .6) * (light === 2 ? .5 : P.light ? .55 : 1), light === 2 ? '#c9d6ea' : P.shadow);
      if (f.gold && f.state !== 'flee') {
        drawShadow(ctx, p.x, p.y, len, f.dir, f.wig, f.alpha * .75, f.boss ? '#ff7b54' : '#f3cf6e');
        ctx.fillStyle = f.boss ? '#ffd678' : '#fff3c4';
        for (let i = 0; i < 5; i++) { const a = still() ? .5 : (t * .8 + i * .2) % 1, k = 1 - Math.abs(a - .5) * 2, r = k * (2 + i % 2) + .4, sx = p.x + Math.cos(i * 2.4 + 1) * len * .45, sy = p.y - 5 - Math.sin(i * 1.7) * len * .08 - a * 12; ctx.globalAlpha = f.alpha * k; ctx.fillRect(sx - r * 2, sy - .7, r * 4, 1.4); ctx.fillRect(sx - .7, sy - r * 2, 1.4, r * 4); }
        ctx.globalAlpha = 1;
        if (phase === 'ready' && f.state === 'cruise') { const a = still() ? .4 : (t * 1.1) % 1, rad = (22 + a * 26) * p.s + len * .32; ctx.strokeStyle = 'rgba(243,207,110,' + (1 - a).toFixed(2) + ')'; ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(p.x, p.y, rad, rad * .42, 0, 0, TAU); ctx.stroke(); }
      }
      if (gear.sonar && f.state === 'cruise' && phase === 'ready') { ctx.fillStyle = f.sp.rarity === 'legendary' ? '#f3cf6e' : f.sp.rarity === 'rare' ? '#9fd6e0' : 'rgba(255,255,255,.55)'; ctx.beginPath(); ctx.arc(p.x, p.y - len * .22 - 6, 2.5, 0, TAU); ctx.fill(); }
    }
    if (phase === 'ready' && !log.total && fish[0]) { const p = proj(fish[0].u, fish[0].d), a = (t * 1.1) % 1; ctx.strokeStyle = 'rgba(255,240,196,' + (1 - a) + ')'; ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(p.x, p.y, (26 + a * 34) * p.s + 10, ((26 + a * 34) * p.s + 10) * .42, 0, 0, TAU); ctx.stroke(); }
    if (phase === 'ready' && keyAim && aim) { const p = proj(aim.u, aim.d); ctx.strokeStyle = '#fff0c4'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.ellipse(p.x, p.y, 20 * p.s + 6, (20 * p.s + 6) * .42, 0, 0, TAU); ctx.moveTo(p.x - 6, p.y); ctx.lineTo(p.x + 6, p.y); ctx.stroke(); }
    for (const r of rings) { const p = proj(r.u, r.d), a = r.age / 1.5, rad = (8 + a * 46) * p.s * r.big + 3; ctx.strokeStyle = 'rgba(255,255,255,' + (.55 * (1 - a)) + ')'; ctx.lineWidth = 1.4 * p.s + .4; ctx.beginPath(); ctx.ellipse(p.x, p.y, rad, rad * .36, 0, 0, TAU); ctx.stroke(); if (a > .25) { ctx.beginPath(); ctx.ellipse(p.x, p.y, rad * .55, rad * .2, 0, 0, TAU); ctx.stroke(); } }
    drawBoil();
    // Rod, line and float.
    const tip = rodTip(), tension = F ? F.tension : 0; let end = null, floatP = null;
    if (phase === 'cast') { const k = Math.min(1, cast.t), q = proj(cast.to.u, cast.to.d), e = 1 - Math.pow(1 - k, 1.6); end = { x: lerp(tip.x, q.x, e), y: lerp(tip.y, q.y, e) - Math.sin(k * Math.PI) * H * .22 }; floatP = { ...end, s: lerp(.9, q.s, e), dip: 0 }; }
    else if ((phase === 'wait' || phase === 'strike') && lure) { const q = proj(lure.u, lure.d); end = { x: q.x, y: q.y + Math.sin(t * 2.1) * 1.2 * q.s }; floatP = { ...end, s: q.s, dip: wait ? wait.dip : 0 }; }
    else if (phase === 'fight' && hooked) { const q = proj(hooked.u, hooked.d); end = { x: q.x + hooked.dir * base * hooked.big * q.s * .4, y: q.y }; }
    const kick = rodKick * (phase === 'cast' ? 1 : .35), bx = W * (W < 700 ? .8 : .7), by = H + 30;
    const tx = tip.x + (end && F ? (end.x - tip.x) * .16 * tension : 0) - kick * W * .05 + Math.sin(t * .9) * 1.5, ty = tip.y + tension * H * .075 + kick * H * .07;
    const cx = lerp(bx, tip.x, .62) - tension * W * .02, cy = lerp(by, tip.y, .78) - H * .05 * (1 - tension);
    if (end) {
      const sag = F ? (1 - tension) * 26 : phase === 'cast' ? 4 : 30;
      ctx.strokeStyle = F ? (tension > .8 ? '#ff8a6b' : F.flow >= 1 ? '#ffd678' : tension > .3 ? 'rgba(255,250,225,.9)' : 'rgba(255,250,225,.6)') : 'rgba(255,250,225,.72)'; ctx.lineWidth = F && (tension > .8 || F.flow >= 1) ? 1.6 : 1;
      ctx.beginPath(); ctx.moveTo(tx, ty); ctx.quadraticCurveTo((tx + end.x) / 2 + (F && tension > .8 && !still() ? Math.sin(t * 95) * 2.2 : 0), (ty + end.y) / 2 + sag, end.x, end.y + (floatP ? -3 * floatP.s : 0)); ctx.stroke();
    }
    if (floatP) {
      const r = 6.5 * floatP.s + (W < 700 ? 4.2 : 2.5), yy = floatP.y + floatP.dip * r * 1.7;
      ctx.save(); ctx.beginPath(); ctx.rect(floatP.x - r * 2, floatP.y - r * 6, r * 4, r * 6 + (phase === 'cast' ? r * 3 : 1)); ctx.clip();
      ctx.fillStyle = '#f4efe1'; ctx.beginPath(); ctx.ellipse(floatP.x, yy - r * .5, r * .78, r, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#d6452f'; ctx.beginPath(); ctx.ellipse(floatP.x, yy - r * .5, r * .78, r, 0, Math.PI, TAU); ctx.fill();
      ctx.fillStyle = '#2a2f2b'; ctx.fillRect(floatP.x - .7, yy - r * 2.3, 1.4, r * .9); ctx.fillStyle = 'rgba(255,255,255,.55)'; ctx.beginPath(); ctx.ellipse(floatP.x - r * .28, yy - r * .9, r * .16, r * .3, .4, 0, TAU); ctx.fill();
      ctx.restore();
      if (phase !== 'cast') { ctx.strokeStyle = 'rgba(255,255,255,.4)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.ellipse(floatP.x, floatP.y, r * (1.5 + Math.sin(t * 2) * .12), r * .5, 0, 0, TAU); ctx.stroke(); }
      if (phase === 'strike') { const a = .6 + .4 * Math.sin(t * 22); ctx.fillStyle = 'rgba(255,214,120,' + a + ')'; ctx.font = '800 ' + Math.round(30 * floatP.s + 22) + 'px "Barlow Condensed",sans-serif'; ctx.textAlign = 'center'; ctx.fillText('!', floatP.x, floatP.y - r * 3.2); }
    }
    if (phase === 'fight' && hooked) {
      const q = proj(hooked.u, hooked.d), len = base * hooked.big * q.s;
      if (F.jump > 0) { const k = 1 - F.jump, hgt = Math.sin(k * Math.PI) * (H * .1 + len * .5); const jl = Math.min(len * 1.2, W * .5), m = Math.min(W / 2, jl * .95 + 10); ctx.save(); ctx.translate(clamp(q.x + (hooked.dir || 1) * k * len * .45, m, W - m), Math.max(q.y - hgt, jl * .5 + 50)); paintFish(ctx, hooked.sp, jl, hooked.dir || 1, lerp(-.8, .65, k)); ctx.restore(); }
      else { ctx.strokeStyle = 'rgba(255,255,255,.5)'; ctx.lineWidth = 1.2; for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.ellipse(q.x - hooked.dir * i * len * .22, q.y, len * (.3 + i * .14), len * (.07 + i * .03), 0, 0, TAU); ctx.globalAlpha = .5 - i * .14; ctx.stroke(); } ctx.globalAlpha = 1; if (F.mode === 'run' && !still()) { ctx.strokeStyle = 'rgba(255,255,255,.55)'; ctx.lineWidth = 1.6; const hx = q.x + hooked.dir * len * .45; for (const sgn of [-1, 1]) { ctx.beginPath(); ctx.moveTo(hx, q.y); ctx.quadraticCurveTo(hx - hooked.dir * len * .5, q.y + sgn * len * .1, hx - hooked.dir * len * (1 + .12 * Math.sin(t * 9)), q.y + sgn * len * .22); ctx.stroke(); } } }
    }
    if (lift && lift.t < 1.25) {
      const k = Math.min(1, lift.t / .9), q = proj(lift.u, .16), len = Math.min(base * lift.big * Math.max(.72, q.s) * 1.28, W * .56), m = Math.min(W / 2, len * .95 + 10);
      const hgt = still() ? len * .12 : Math.sin(k * Math.PI * .5) * H * .24;
      ctx.save(); ctx.translate(clamp(q.x, m, W - m), q.y - H * .08 - hgt);
      paintFish(ctx, lift.sp, len, lift.dir, still() ? -.12 : lerp(-.5, .2, k));
      ctx.restore();
    }
    // The rod: a tapered blank with a cork grip, drawn in short segments.
    ctx.lineCap = 'round'; let px = bx, py = by;
    for (let i = 1; i <= 16; i++) { const k = i / 16, a = 1 - k, x = a * a * bx + 2 * a * k * cx + k * k * tx, y = a * a * by + 2 * a * k * cy + k * k * ty; ctx.strokeStyle = k < .16 ? '#a8845a' : '#161c1a'; ctx.lineWidth = lerp(W < 700 ? 12 : 17, 1.6, Math.pow(k, .6)); ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(x, y); ctx.stroke(); if (k > .2 && i % 4 === 0) { ctx.strokeStyle = '#8f9a94'; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.arc(x, y + 2, 2.4 * (1 - k) + 1, 0, TAU); ctx.stroke(); } px = x; py = y; }
    for (const p of drops) { ctx.fillStyle = p.c || 'rgba(240,244,236,.82)'; ctx.globalAlpha = Math.min(1, p.life * 2.4); ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, TAU); ctx.fill(); } ctx.globalAlpha = 1;
    if (floaters.length) { ctx.textAlign = 'center'; for (const q of floaters) { const p = proj(q.u, q.d), a = q.age / 1.1; ctx.globalAlpha = a < .15 ? a / .15 : 1 - Math.pow(a, 3); ctx.font = '800 ' + Math.round(W < 700 ? 30 : 38) + 'px "Barlow Condensed",sans-serif'; const x = clamp(p.x, 80, W - 80), y = Math.max(120, p.y - 34 - a * 46); ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(10,24,20,.7)'; ctx.strokeText(q.text.toUpperCase(), x, y); ctx.fillStyle = q.col; ctx.fillText(q.text.toUpperCase(), x, y); } ctx.globalAlpha = 1; }
    if (F && F.tension > .8) { const a = (F.tension - .8) * 3 * (still() ? .7 : .75 + .25 * Math.sin(t * 16)), g = ctx.createRadialGradient(W / 2, H / 2, Math.max(W, H) * .34, W / 2, H / 2, Math.max(W, H) * .7); g.addColorStop(0, 'rgba(200,40,20,0)'); g.addColorStop(1, 'rgba(200,40,20,' + a.toFixed(3) + ')'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
    if (F && F.net && hooked) {
      const q = proj(hooked.u, hooked.d), k = (F.net.t % 1.1) / 1.1, good = netGood(), base2 = W < 700 ? 34 : 44, r = base2 * lerp(2.6, .75, k), cy = q.y - 6;
      ctx.lineWidth = 7; ctx.strokeStyle = 'rgba(243,207,110,.5)'; ctx.beginPath(); ctx.ellipse(q.x, cy, base2 * 1.24, base2 * 1.24 * .5, 0, 0, TAU); ctx.stroke();
      ctx.lineWidth = good ? 5 : 3; ctx.strokeStyle = good ? '#ffd678' : '#fff'; ctx.beginPath(); ctx.ellipse(q.x, cy, r, r * .5, 0, 0, TAU); ctx.stroke();
    }
    if (flash > 0) { ctx.fillStyle = 'rgba(255,255,255,' + (flash * .3).toFixed(3) + ')'; ctx.fillRect(0, 0, W, H); }
    if (F) {
      const bar = $('cc-tension-fill'); bar.style.width = Math.round(F.tension * 100) + '%'; bar.dataset.zone = F.tension >= .8 ? 'red' : F.flow >= 1 ? 'flow' : F.tension > .3 ? 'good' : 'slack';
      $('cc-dist').textContent = Math.max(0, Math.round(F.dist - 4)) + ' m' + (F.boss ? ' · 👑 Phase ' + F.bossPhase + '/3' : '') + (F.flow > .2 ? ' · reel x' + (1 + .7 * F.flow).toFixed(1) : '') + (session ? ' · ' + clock(session.left) : ''); $('cc-fight').dataset.run = F.mode !== 'pull' ? '1' : '';
      const wf = $('cc-wear-fill'); if (wf) { wf.style.width = Math.round((1 - Math.min(1, F.wear)) * 100) + '%'; wf.parentNode.parentNode.dataset.low = F.wear > .6 ? '1' : ''; } $('cc-fight').dataset.flow = F.flow >= 1 ? '1' : '';
    }
    if (V5) {
      if (sonarOn) V5.drawSonar($('cc-sonar-cv'), { water, cond, gear, fish, lure, hooked, phase, F, wait, t, meta });
      V5.renderCadence($('cc-cadence'), wait, phase);
    }
  }

  /* ---------- Interface ---------- */
  let toastTimer = 0;
  function toast(text) { const el = $('cc-toast'); el.textContent = text; el.hidden = false; el.classList.remove('show'); void el.offsetWidth; el.classList.add('show'); clearTimeout(toastTimer); toastTimer = setTimeout(() => { el.hidden = true; }, 2200); }
  function hint() {
    const el = $('cc-hint'); let text = '', sub = '';
    if (phase === 'ready') { text = 'Tap the water to cast'; sub = !log.total ? 'Aim for the fish shadow in the ring.' : fish.some(f => f.gold && f.state === 'cruise') ? 'The gold shadow is a trophy fish. It leaves soon.' : 'Aim for a shadow. A big shadow is a big fish.'; }
    else if (phase === 'cast') text = '';
    else if (phase === 'wait') { text = 'Watch the float'; sub = 'Tap when it goes under. Not before.'; }
    else if (phase === 'strike') { text = 'Tap now!'; }
    else if (phase === 'fight') {
      if (F.net) { text = 'Tap to net it!'; sub = 'Tap when the ring is on the gold band.'; }
      else if (F.mode === 'shake') { text = 'Shake! Keep reeling'; sub = 'A loose line lets the hook go.'; }
      else if (F.jump > .12) { text = 'It jumps. Let go!'; sub = 'Hold again when it lands.'; }
      else if (F.mode === 'run' && F.kind === 'run') { text = 'Long run. Let go!'; sub = 'Hold again when the bar drops.'; }
      else if (F.mode === 'run' && F.kind === 'deep') { text = 'It digs down'; sub = 'Let go before the bar turns red.'; }
      else if (F.mode === 'run') { text = 'It runs. Let go!'; sub = 'Hold again when the bar drops.'; }
      else if (F.kind === 'deep') { text = 'Hold to reel'; sub = 'Heavy fish. Let go before the bar turns red.'; }
      else { text = 'Hold to reel'; sub = F.smooth ? 'Smooth reel. Stay in the green band.' : 'Stay in the green band to reel faster. Let go before the red.'; }
    }
    else if (phase === 'lost') { text = { miss: 'Too late. It let go.', snap: 'The line broke.', slack: 'The hook came loose.', wear: 'The line wore through.', shook: 'It shook the hook.' }[lost.reason]; sub = { miss: 'Tap the moment the float goes under.', snap: 'Let go when the bar turns red.', slack: 'Hold to keep the line tight.', wear: 'Time in the red wears the line. Watch the line mark.', shook: 'Keep reeling when it shakes its head.' }[lost.reason]; }
    el.innerHTML = text ? '<b>' + esc(text) + '</b>' + (sub ? '<span>' + esc(sub) + '</span>' : '') : '';
    el.dataset.phase = phase; el.hidden = !text || phase === 'landed';
    $('cc-fight').hidden = phase !== 'fight';
    canvas.style.touchAction = phase === 'fight' || phase === 'strike' || phase === 'wait' ? 'none' : 'pan-y';
    root.dataset.phase = phase; root.dataset.kind = phase === 'fight' && F ? F.kind : '';
  }
  function goalText() {
    const date = today(), n = Object.keys(log.collected).length;
    if (!log.total) return 'Goal: land your first fish';
    if (place) { const o = career.objectives[place.id] || [], ts = C.targets(place); if (!o[0]) return 'Goal: catch a ' + ts[0].name.toLowerCase(); if (!o[2]) return 'Goal: land a fish and keep the bar out of the red'; if (!o[1]) return 'Goal: land a trophy fish here'; return place.name + ' is complete. Choose a new place.'; }
    if (water === daily.water && (log.daily[date] || 0) < 3) return 'Today: ' + (log.daily[date] || 0) + ' of 3 fish for the daily bonus';
    const here = G.species.filter(s => s.water === water), got = here.filter(s => log.collected[s.id]).length;
    if (got < here.length) return G.waters[water].name + ': ' + got + ' of ' + here.length + ' species caught';
    return n < G.species.length ? 'All ' + here.length + ' ' + G.waters[water].name.toLowerCase() + ' species caught. Try a new water.' : 'Fish Log complete: ' + n + ' of ' + n + ' species';
  }
  function hud() {
    gear = C.effects(career); cond = G.conditionsOf(today(), light, water, condShift);
    $('cc-water-name').textContent = (place ? place.name : G.waters[water].name) + (light ? ' · ' + LIGHTS[light].name : '');
    $('cc-level').textContent = 'LV ' + C.level(career); $('cc-coins').textContent = career.coins.toLocaleString();
    $('cc-log-count').textContent = Object.keys(log.collected).length + '/' + G.species.length;
    $('cc-goal').textContent = goalText(); renderRig(); sessionHud();
    if (V5) { V5.renderCondPill($('cc-cond-pill'), cond, meta); V5.renderCupHud($('cc-cup-hud'), cup); V5.renderGhostBanner($('cc-ghost-banner'), ghost); }
    const sb = $('cc-sonar-btn'); if (sb) sb.setAttribute('aria-pressed', String(sonarOn));
    const sp = $('cc-sonar-panel'); if (sp) sp.hidden = !sonarOn;
    const lvl = C.level(career), def = C.questOf(quest), put = (id, fn) => { const el = $(id); if (el) fn(el); };
    put('cc-xp', el => { el.style.width = (lvl >= 30 ? 100 : Math.round(career.xp % 180 / 1.8)) + '%'; });
    put('cc-streak', el => { el.hidden = streak < 1; el.innerHTML = '<b>Streak ' + streak + '</b><span>next fish +' + C.streakPct(streak + 1) + '%</span>'; el.dataset.hot = streak > 2 ? '1' : ''; });
    put('cc-quest', el => { const key = def.id + ':' + quest.done; if (el.dataset.key && el.dataset.key !== key) { el.classList.remove('new'); void el.offsetWidth; el.classList.add('new'); } el.dataset.key = key; $('cc-quest-pay').textContent = '+' + def.coins + ' coins' + (el.tagName === 'BUTTON' ? ' · goals ›' : ''); $('cc-quest-text').textContent = def.text; $('cc-quest-bar').style.width = Math.round(quest.n / def.need * 100) + '%'; $('cc-quest-n').textContent = quest.n + ' of ' + def.need; });
    $('cc-sound').setAttribute('aria-pressed', String(sound)); $('cc-sound').textContent = sound ? 'Sound on' : 'Sound off';
  }
  const imperial = sz => (sz.length / 2.54 >= 24 ? (sz.length / 2.54).toFixed(0) : (sz.length / 2.54).toFixed(1)) + ' in · ' + (sz.weight * 2.20462 >= 10 ? (sz.weight * 2.20462).toFixed(0) : (sz.weight * 2.20462).toFixed(1)) + ' lb';
  function artTo(el, sp, pad = .86) { const r = Math.min(window.devicePixelRatio || 1, 2), w = el.clientWidth || 300, h = el.clientHeight || 120; el.width = w * r; el.height = h * r; const c = el.getContext('2d'); c.setTransform(r, 0, 0, r, 0, 0); c.clearRect(0, 0, w, h); const [D] = SHAPES[sp.shape] || SHAPES.trout, long = sp.shape === 'billfish' || sp.shape === 'sail' ? 128 : 104, len = Math.min(w * pad / (long / 100), h * .8 / ((D * 2 + (sp.shape === 'sail' ? 40 : 22)) / 100)); c.translate(w / 2 - (long - 100) / 200 * len, h / 2 + (sp.shape === 'sail' ? len * .12 : len * .02)); drawFish(c, sp, len); }
  let payTimer = 0, cardAt = 0;
  function showCard() {
    const k = lastCatch, sp = k.sp, card = $('cc-card');
    $('cc-card-rarity').textContent = (k.isNew ? 'New species · ' : k.bestSpecies ? 'New record · ' : '') + (k.gold ? 'Trophy fish · ' : '') + sp.rarity.charAt(0).toUpperCase() + sp.rarity.slice(1); $('cc-card-rarity').dataset.rarity = sp.rarity;
    const crownEl = $('cc-card-crown');
    if (crownEl) {
      if (k.boss) { crownEl.textContent = '👑 BOSS LEVIATHAN DEFEATED: ' + k.boss.name + (k.bossRes && k.bossRes.first ? ' · NEW BOSS CROWN!' : ''); crownEl.hidden = false; }
      else if (k.beatRival) { crownEl.textContent = '👑 CROWN CLAIMED! You beat the rival catch by +' + lb(k.rivalDiff) + '!'; crownEl.hidden = false; }
      else if (rival && rival.kind === 'catch' && !rival.beaten) { crownEl.textContent = '⚔️ Rival target: ' + lb(rival.weightKg) + ' — need +' + lb(Math.max(.05, rival.weightKg - k.sz.weight)) + ' more to take the crown'; crownEl.hidden = false; }
      else crownEl.hidden = true;
    }
    const chBtn = $('cc-challenge');
    if (chBtn) { chBtn.textContent = k.beatRival ? '👑 Send Revenge Challenge' : '⚔️ Challenge a buddy'; chBtn.classList.toggle('revenge', !!k.beatRival); }
    $('cc-card-img').parentNode.dataset.glow = k.gold || sp.rarity === 'legendary' ? 'gold' : sp.rarity === 'rare' ? 'rare' : '';
    $('cc-card-name').textContent = sp.name;
    $('cc-card-size').innerHTML = '<b>' + imperial(k.sz) + '</b> <span>' + k.sz.length + ' cm · ' + k.sz.weight.toFixed(2) + ' kg</span>';
    const tags = []; if (k.bestWeight && log.total > 1) tags.push('Your heaviest fish'); else if (k.bestSpecies && !k.isNew) tags.push('Your longest ' + sp.name.toLowerCase()); if (k.light) tags.push('Caught at ' + k.light.toLowerCase()); if (k.dailyDone) tags.push('Daily bonus');
    $('cc-card-tags').innerHTML = tags.map(x => '<li>' + esc(x) + '</li>').join('') + k.extra.parts.map(([label, n], i) => '<li class="pay" style="animation-delay:' + (.25 + i * .09).toFixed(2) + 's">' + esc(label) + ' <b>+' + n + '</b></li>').join('');
    const more = []; if (k.questDone) more.push('<b>Quest done</b> ' + esc(k.questDone.text.split('. ')[0]) + ' · +' + k.questDone.coins + ' coins'); if (k.levelUp) more.push('<b>Level ' + C.level(career) + '</b>' + (k.opened.length ? ' New place' + (k.opened.length > 1 ? 's' : '') + ': ' + esc(k.opened.slice(0, 3).map(p => p.name).join(', ')) : ''));
    for (const q of k.dz.done) more.push('<b>Today</b> ' + esc(q.text) + ' · +' + C.dailyCoins + ' coins'); if (k.dz.bonus) more.push('<b>Today</b> All three quests done · +' + C.dailyBonus + ' coins');
    if (k.stars.coins) more.push('<b>' + esc(G.waters[sp.water].name) + '</b> ' + k.stars.stars + (k.stars.stars > 1 ? ' stars' : ' star') + ' · +' + k.stars.coins + ' coins');
    if (k.newRank) more.push('<b>New rank</b> ' + esc(k.newRank)); more.push(...k.news);
    const box = $('cc-card-extra'); if (box) { box.innerHTML = more.slice(0, 4).join('<br>'); box.hidden = !more.length; }
    const pct = v => (clamp((v - sp.min) / (sp.max - sp.min), 0, 1) * 100).toFixed(1), best = log.collected[sp.id], range = $('cc-card-range');
    if (range) range.innerHTML = '<i><b style="left:' + pct(k.sz.length) + '%"></b>' + (best && best.length > k.sz.length ? '<u style="left:' + pct(best.length) + '%"></u>' : '') + '</i><span>' + sp.min + ' cm</span><span>' + (best && best.length > k.sz.length ? 'Your best: ' + best.length + ' cm' : k.isNew ? 'Size range in this game' : 'Your new best') + '</span><span>' + sp.max + ' cm</span>';
    $('cc-card-fact').textContent = sp.fact || '';
    const coins = k.reward.coins + k.extra.coins, xp = k.xp, pay = $('cc-card-reward'), show = n => { pay.textContent = '+' + n + ' coins · +' + xp + ' XP'; };
    clearInterval(payTimer); show(still() ? coins : k.reward.coins);
    if (!still() && coins > k.reward.coins) { let i = 0; payTimer = setInterval(() => { i++; show(Math.round(lerp(k.reward.coins, coins, Math.min(1, i / 14)))); if (i >= 14) clearInterval(payTimer); }, 45); }
    cardAt = performance.now();
    const link = $('cc-card-real'); link.href = place ? place.canonicalPath : '/environments/' + G.waters[water].route + '/'; link.textContent = place ? 'Plan ' + place.name + ' for real ↗' : ({ river: 'Fish rivers and streams', lake: 'Fish lakes and reservoirs', ice: 'Go ice fishing', flats: 'Fish saltwater flats', offshore: 'Fish offshore', reef: 'Fish a reef' }[water]) + ' for real ↗';
    card.hidden = false; showArt($('cc-card-img'), $('cc-card-art'), sp, 640); card.classList.remove('in'); void card.offsetWidth; card.classList.add('in');
    setTimeout(() => $('cc-again').focus({ preventScroll: true }), 50);
  }
  function showArt(img, cv, sp, size) {
    img.hidden = true; cv.hidden = false; artTo(cv, sp);
    img.onload = () => { img.hidden = false; cv.hidden = true; }; img.onerror = () => { img.hidden = true; cv.hidden = false; };
    img.alt = sp.name; img.src = FISH_ART + sp.id + '-' + size + '.webp';
  }
  function hideCard() { $('cc-card').hidden = true; }
  // A viral trophy card of the catch: the scene, the fish, streak, crown badge, and a beat-this-catch challenge CTA.
  function shareCanvas() {
    const k = lastCatch; if (!k) return null;
    const c = document.createElement('canvas'), w = c.width = 1080, h = c.height = 1350, g = c.getContext('2d'), body = getComputedStyle(document.body).fontFamily, disp = '"Barlow Condensed",sans-serif';
    const sc = Math.max(w / bg.width, h / bg.height); g.fillStyle = '#1b332d'; g.fillRect(0, 0, w, h); g.drawImage(bg, (w - bg.width * sc) / 2, (h - bg.height * sc) / 2, bg.width * sc, bg.height * sc);
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(8,22,18,.68)'); gr.addColorStop(.3, 'rgba(8,22,18,.22)'); gr.addColorStop(.62, 'rgba(8,22,18,.76)'); gr.addColorStop(1, 'rgba(8,22,18,.96)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const fit = (text, font, size, max) => { do { g.font = font.replace('%', size); size -= 4; } while (g.measureText(text).width > max && size > 24); };
    g.textAlign = 'center'; g.fillStyle = '#f7f2e2'; g.font = '700 44px ' + disp; g.fillText('CAST & CATCH · CASTWARD.APP/PLAY', w / 2, 92);
    if (k.beatRival || k.gold || k.sp.rarity === 'legendary' || (k.streakNow && k.streakNow >= 2)) {
      const pill = k.beatRival ? '👑 CROWN CLAIMED · BEAT THE RIVAL' : (k.gold ? '🏆 TROPHY CATCH' : k.sp.rarity === 'legendary' ? '⭐ LEGENDARY CATCH' : '') + (k.streakNow >= 2 ? (k.gold || k.sp.rarity === 'legendary' ? '  ·  ' : '') + '🔥 ' + k.streakNow + '-FISH STREAK' : '');
      g.fillStyle = '#f3cf7a'; g.beginPath(); if (g.roundRect) g.roundRect(190, 108, 700, 44, 22); else g.rect(190, 108, 700, 44); g.fill();
      g.fillStyle = '#1b1406'; g.font = '800 24px ' + body; g.fillText(pill, w / 2, 138);
    }
    g.fillStyle = '#fff'; g.beginPath(); if (g.roundRect) g.roundRect(80, 174, 920, 586, 40); else g.rect(80, 174, 920, 586); g.fill();
    if (k.gold || k.sp.rarity === 'legendary' || k.beatRival) { g.strokeStyle = '#f3cf7a'; g.lineWidth = 8; g.stroke(); }
    const pic = $('cc-card-img');
    if (!pic.hidden && pic.complete && pic.naturalWidth) { const r = Math.min(840 / pic.naturalWidth, 520 / pic.naturalHeight), pw = pic.naturalWidth * r, ph = pic.naturalHeight * r; g.drawImage(pic, 540 - pw / 2, 467 - ph / 2, pw, ph); }
    else { g.save(); g.translate(540, 467); drawFish(g, k.sp, 700); g.restore(); }
    const tags = [k.isNew ? 'New species' : '', k.sp.rarity.charAt(0).toUpperCase() + k.sp.rarity.slice(1), k.reward.trophy ? 'Trophy size' : '', k.light ? 'Caught at ' + k.light.toLowerCase() : ''].filter(Boolean).join('  ·  ');
    g.fillStyle = '#f3cf7a'; g.font = '700 34px ' + body; g.fillText(tags.toUpperCase(), w / 2, 842);
    g.fillStyle = '#fff'; fit(k.sp.name.toUpperCase(), '700 %px ' + disp, 150, 980); g.fillText(k.sp.name.toUpperCase(), w / 2, 982);
    g.fillStyle = '#f7f2e2'; g.font = '700 62px ' + body; g.fillText(imperial(k.sz), w / 2, 1074);
    g.globalAlpha = .84; g.font = '500 34px ' + body; g.fillText(k.sz.length + ' cm · ' + k.sz.weight.toFixed(2) + ' kg · ' + k.entry.water + ' · ' + Object.keys(log.collected).length + '/' + G.species.length + ' Fish Log', w / 2, 1132); g.globalAlpha = 1;
    g.fillStyle = 'rgba(243,207,122,.35)'; g.fillRect(140, 1178, 800, 2);
    g.fillStyle = '#f3cf7a'; g.font = '800 36px ' + body; g.fillText('⚔️ CAN YOU BEAT THIS CATCH? · CASTWARD.APP/PLAY', w / 2, 1244);
    g.globalAlpha = .72; g.fillStyle = '#f7f2e2'; g.font = '500 24px ' + body; g.fillText('A Cast & Catch game catch · Free in your browser', w / 2, 1292); g.globalAlpha = 1;
    return c;
  }
  function catchMeter(sp, sz, gold) {
    const pct = clamp((sz.length - sp.min) / Math.max(1, sp.max - sp.min), 0, 1), filled = Math.max(1, Math.min(5, Math.ceil(pct * 5)));
    const sq = sp.rarity === 'legendary' || gold ? '🟨' : sp.rarity === 'rare' ? '🟦' : '🟩';
    return sq.repeat(filled) + '⬜'.repeat(5 - filled) + (gold ? '🏆' : sp.rarity === 'legendary' ? '⭐' : '🎣');
  }
  function challengeLink(k = lastCatch) {
    if (!k) return location.origin + '/play/';
    return location.origin + '/play/?challenge=' + encodeURIComponent(k.sp.id + ':' + k.sz.weight.toFixed(2) + ':' + water + ':' + (k.streakNow || streak || 1));
  }
  function challengeText(k = lastCatch) {
    if (!k) return '';
    const head = k.beatRival ? '👑 I just stole the crown in Cast & Catch!' : '🎣 Cast & Catch · Can you beat my catch?';
    const tier = (k.gold ? 'Trophy ' : '') + (k.sp.rarity === 'legendary' ? 'Legendary ' : k.sp.rarity === 'rare' ? 'Rare ' : '');
    const st = (k.streakNow || streak) >= 2 ? ' · 🔥 ' + (k.streakNow || streak) + '-fish streak' : '';
    return [
      head,
      '🐟 ' + lb(k.sz.weight) + ' ' + k.sp.name + ' (' + tier.trim() + (tier ? ' · ' : '') + k.entry.water + ')',
      catchMeter(k.sp, k.sz, k.gold) + st + ' · ' + Object.keys(log.collected).length + '/' + G.species.length + ' Fish Log',
      '⚔️ Beat my catch free: ' + challengeLink(k),
    ].join('\n');
  }
  async function challengeBuddy() {
    const k = lastCatch, btn = $('cc-challenge'); if (!k || !btn) return;
    const orig = btn.textContent, text = challengeText(k), url = challengeLink(k);
    const say = msg => { btn.textContent = msg; setTimeout(() => { btn.textContent = orig; }, 2600); };
    try {
      if (navigator.share) { await navigator.share({ title: 'Beat my Cast & Catch trophy!', text, url }); say('Challenge sent!'); return; }
    } catch (e) { if (e && e.name === 'AbortError') return; }
    try { await navigator.clipboard.writeText(text); say('Challenge link copied!'); toast('Challenge copied — paste it to a friend!'); }
    catch { say('Link ready'); }
  }
  function shareCatch() {
    const k = lastCatch, c = shareCanvas(), btn = $('cc-share'); if (!c) return;
    const say = text => { btn.textContent = text; setTimeout(() => { btn.textContent = 'Save trophy card (PNG)'; }, 2600); };
    c.toBlob(async blob => {
      if (!blob) return say('The picture could not be made.');
      const name = 'cast-and-catch-' + k.sp.id + '.png', url = challengeLink(k), text = challengeText(k);
      try { const file = new File([blob], name, { type: 'image/png' }); if (navigator.canShare && navigator.canShare({ files: [file] })) { await navigator.share({ files: [file], title: 'Cast & Catch', text, url }); return; } } catch (e) { if (e && e.name === 'AbortError') return; }
      const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
      try { await navigator.clipboard.writeText(text); say('Card saved + challenge copied!'); } catch { say('Card saved.'); }
    }, 'image/png');
  }
  function derbyRank(w, n) {
    if (w >= 45 || n >= 7) return { icon: '👑', name: 'Master Angler' };
    if (w >= 20 || n >= 5) return { icon: '⚓', name: 'Captain' };
    if (w >= 6 || n >= 3) return { icon: '🎣', name: 'Guide' };
    return { icon: '🪝', name: 'Deckhand' };
  }
  function derbyShareText(d = lastDerby) {
    if (!d) return '';
    const rk = derbyRank(d.w, d.n), url = location.origin + '/play/?derby=' + encodeURIComponent(d.w.toFixed(2) + ':' + d.n + ':' + d.water + ':' + d.date);
    const bar = '🎣'.repeat(Math.min(6, d.n)) + (d.n > 6 ? '+' : '') || '🌊';
    return [
      '🏆 Cast & Catch 90s Daily Derby · ' + d.date,
      rk.icon + ' ' + rk.name + ' · ' + lb(d.w) + ' (' + d.n + ' fish on ' + G.waters[d.water].name + ')',
      d.bestName ? '🐟 Biggest: ' + lb(d.bestW) + ' ' + d.bestName : '',
      bar,
      '⚔️ Beat my 90s bag free: ' + url,
    ].filter(Boolean).join('\n');
  }
  async function shareDerby(btn) {
    if (!lastDerby) return;
    const text = derbyShareText(lastDerby);
    try { if (navigator.share) { await navigator.share({ title: 'Cast & Catch 90s Daily Derby', text }); if (btn) btn.textContent = 'Challenge sent!'; return; } } catch (e) { if (e && e.name === 'AbortError') return; }
    try { await navigator.clipboard.writeText(text); if (btn) btn.textContent = 'Derby scorecard copied!'; toast('Derby scorecard copied — challenge a friend!'); } catch {}
  }
  function parseChallengeParams() {
    try {
      const p = new URLSearchParams(location.search);
      const ch = p.get('challenge');
      if (ch) {
        const [spId, wRaw, wtr, stRaw] = ch.split(':'), weightKg = parseFloat(wRaw);
        const sp = G.species.find(s => s.id === spId);
        if (isFinite(weightKg) && weightKg > 0 && G.waters[wtr]) {
          return { kind: 'catch', spId, spName: sp ? sp.name : 'fish', weightKg, water: wtr, streak: parseInt(stRaw, 10) || 1, beaten: false };
        }
      }
      const db = p.get('derby');
      if (db) {
        const [wRaw, nRaw, wtr, dt] = db.split(':'), weightKg = parseFloat(wRaw), count = parseInt(nRaw, 10) || 0;
        if (isFinite(weightKg) && weightKg >= 0 && G.waters[wtr]) {
          return { kind: 'derby', weightKg, count, water: wtr, date: dt || today(), beaten: false };
        }
      }
    } catch {}
    return null;
  }
  function renderRival() {
    const el = $('cc-rival'), tx = $('cc-rival-text'), go = $('cc-rival-go');
    if (!el || !tx) return;
    if (!rival) { el.hidden = true; return; }
    el.hidden = false;
    el.classList.toggle('won', !!rival.beaten);
    if (rival.kind === 'catch') {
      if (go) go.hidden = true;
      tx.textContent = rival.beaten
        ? '👑 Crown claimed! You beat the ' + lb(rival.weightKg) + ' ' + rival.spName + ' rival catch.'
        : '⚔️ Rival Challenge: Land over ' + lb(rival.weightKg) + ' on ' + G.waters[rival.water].name + ' (rival: ' + rival.spName + ')';
    } else {
      if (go) go.hidden = !!rival.beaten || !!session;
      tx.textContent = rival.beaten
        ? '👑 Derby Crown claimed! You beat ' + lb(rival.weightKg) + ' in 90s!'
        : '🏆 Derby Challenge: Beat ' + lb(rival.weightKg) + ' (' + rival.count + ' fish) in 90s on ' + G.waters[rival.water].name;
    }
  }
  function again() { const openCup = lastCatch && lastCatch.cupDone; hideCard(); lift = null; toReady(); hud(); if (openCup) openSheet('cc-cup-sheet', renderCup); else canvas.focus({ preventScroll: true }); }

  function renderLog() {
    const n = Object.keys(log.collected).length;
    const bossHtml = V5 ? V5.renderBossHall(meta) : '';
    const html = bossHtml + WATER_ORDER.map(w => { const list = G.species.filter(s => s.water === w); return '<h3>' + esc(G.waters[w].name) + ' · ' + list.filter(s => log.collected[s.id]).length + ' of ' + list.length + ' · ' + starText(C.waterStars(w, log.collected, book).stars) + '</h3><ul class="cc-log-grid">' + list.map(s => { const c = log.collected[s.id], b = book[s.id], crown = V5 && V5.speciesHasBossCrown(s.id, meta), tier = s.rarity === 'legendary' ? 'Legendary fish' : s.rarity === 'rare' ? 'Rare fish' : 'Common fish'; return '<li class="' + (c ? 'got ' : '') + s.rarity + (crown ? ' boss-crowned' : '') + '"><img' + (c ? '' : ' class="cc-shade"') + ' src="' + FISH_ART + s.id + '-320.webp" alt="" loading="lazy" width="320" height="213" onerror="this.replaceWith(Object.assign(document.createElement(\'canvas\'),{className:\'cc-art-fallback\'}))">' + (c ? '<b>' + (crown ? '👑 ' : '') + esc(s.name) + '</b><span>Best: ' + imperial({ length: b ? b.l : c.length, weight: b ? b.w : c.weight }) + '</span><em>' + (crown ? 'Boss Crown · ' : '') + tier.replace(' fish', '') + ' · caught ' + (b ? b.n : 1) + (b && b.n > 1 ? ' times' : ' time') + '</em>' : '<b>' + tier + '</b><span>Not caught yet' + (depthOpen() ? '. Try a ' + C.depths[C.depthOf[s.id]].toLowerCase() + ' hook.' : '') + (LOWLIGHT.includes(s.id) ? ' Bites more in low light.' : '') + '</span>') + '</li>'; }).join('') + '</ul>'; }).join('');
    for (const host of document.querySelectorAll('[data-fish-log]')) host.innerHTML = html;
    document.querySelectorAll('[data-log-count]').forEach(el => { el.textContent = n + ' of ' + G.species.length; });
    const best = $('cc-best'); if (best) best.textContent = log.best ? log.best.species + ', ' + imperial(log.best) : 'No fish yet';
  }
  const starText = n => '★'.repeat(n) + '☆'.repeat(3 - n), lb = kg => (kg * 2.20462 >= 10 ? (kg * 2.20462).toFixed(0) : (kg * 2.20462).toFixed(1)) + ' lb';
  const clock = sec => { const n = Math.max(0, Math.ceil(sec)); return Math.floor(n / 60) + ':' + String(n % 60).padStart(2, '0'); };
  // Today: the daily water and two more quests. All three pay a bonus.
  function dailyRows() {
    const date = today(), n = Math.min(3, log.daily[date] || 0), d = meta.daily.date === date ? meta.daily : { n: [0, 0], paid: [false, false], bonus: false }, set = C.dailySet(date, questCtx());
    return { rows: [{ text: 'Land 3 fish on the ' + G.waters[daily.water].name.toLowerCase() + ' water', n, need: 3, coins: 180 }, ...set.map((q, i) => ({ text: q.text, n: d.paid[i] ? q.need : Math.min(q.need, d.n[i]), need: q.need, coins: C.dailyCoins }))], bonus: d.bonus };
  }
  function renderDaily() {
    const el = $('cc-daily'); if (!el) return;
    const { rows } = dailyRows(), done = rows.filter(r => r.n >= r.need).length;
    $('cc-daily-text').innerHTML = rows.map((r, i) => (i + 1) + '. ' + esc(r.text) + ': ' + r.n + ' of ' + r.need + ' (' + r.coins + ' coins)').join('<br>') + '<br>All three pay ' + C.dailyBonus + ' coins more.';
    $('cc-daily-count').textContent = done + ' of 3'; $('cc-daily-go').hidden = rows[0].n >= 3 || (water === daily.water && !place);
    const fill = $('cc-daily-fill'), bar = $('cc-daily-bar');
    if (fill) fill.style.width = Math.round((done / 3) * 100) + '%';
    if (bar) bar.setAttribute('aria-valuenow', String(done));
  }
  // The rig bar: hook depth and lure, before the cast. It opens after the third fish.
  function renderRig() {
    const el = $('cc-rig'); if (!el) return;
    const open = depthOpen(); el.hidden = !open; root.dataset.rig = open ? '1' : ''; if (!open) return;
    el.querySelectorAll('[data-depth]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.depth === meta.depth)));
    const here = pool.filter(s => C.depthOf[s.id] === meta.depth), known = here.filter(s => log.collected[s.id]).map(s => s.name.toLowerCase()), rest = here.length - known.length;
    $('cc-rig-hint').textContent = (here.length ? C.depths[meta.depth] + ' hook: ' + [...known, rest ? rest + ' not caught yet' : ''].filter(Boolean).join(', ') : C.depths[meta.depth] + ' hook: no fish here bites most at this depth') + (meta.scent > 0 ? ' · scent: ' + meta.scent + (meta.scent > 1 ? ' casts' : ' cast') : '');
    const lure = $('cc-lure'), own = ['spinner', 'fly', 'jig'].filter(id => career.owned.includes(id)), cur = career.equipped.lure, g = C.gear.find(x => x.id === cur);
    lure.hidden = !own.length; lure.dataset.fit = g && C.lureDepth[cur] === meta.depth ? '1' : '';
    lure.innerHTML = g ? '<b>' + esc(g.name) + '</b><span>' + (C.lureDepth[cur] === meta.depth ? 'more rare fish here' : 'best: ' + C.depths[C.lureDepth[cur]].toLowerCase()) + '</span>' : '<b>No lure</b><span>tap to change</span>';
    if (V5) V5.renderRigPills($('cc-rig-v5'), meta);
  }
  function checkGhost(catchKg, sessKg, cupKg) {
    if (!ghost || ghost.beaten) return;
    const scoreLb = Math.max(catchKg, sessKg, cupKg) * 2.20462;
    if (scoreLb > ghost.s) {
      ghost.beaten = true;
      if (V5) { V5.renderGhostBanner($('cc-ghost-banner'), ghost); V5.launchConfetti($('cc-stage')); }
      floaters.push({ text: 'RIVAL BEATEN!', u: 0, d: .28, age: 0, col: '#ffd678' });
      toast('🎉 RIVAL BEATEN! You passed ' + ghost.s + ' lb!');
    }
  }
  function rivalPayloadFor(mode) {
    const rk = C.rank(C.rankPoints(log.collected, book)).name;
    if (mode === 'cup') {
      const kg = (cup && cup.totalBag) || (meta.cups && meta.cups.bestBag) || (log.best ? log.best.weight : 4.5);
      const medal = meta.cups && meta.cups.medals.includes('gold') ? 'Gold Angler Cup' : meta.cups && meta.cups.medals.includes('silver') ? 'Silver Semi-Finalist' : rk;
      return { s: +(kg * 2.20462).toFixed(1), m: 'cup', r: medal, f: log.best ? log.best.species : 'Angler Cup Bag', d: today() };
    }
    if (mode === 'boss') {
      const bId = meta.bosses && meta.bosses.length ? meta.bosses[meta.bosses.length - 1] : null;
      const bObj = bId ? G.bosses.find(x => x.id === bId) : null;
      const kg = log.best ? log.best.weight : 3.2;
      return { s: +(kg * 2.20462).toFixed(1), m: 'boss', r: bObj ? 'Boss Crown' : rk, f: bObj ? bObj.name : (log.best ? log.best.species : 'Trophy Catch'), d: today() };
    }
    const dKg = (lastDerby && lastDerby.w) || meta.best || (log.best ? log.best.weight : 3.5);
    const dr = derbyRank(dKg, (lastDerby && lastDerby.n) || 3).name;
    return { s: +(dKg * 2.20462).toFixed(1), m: 'derby', r: dr, f: (lastDerby && lastDerby.bestName) || (log.best ? log.best.species : 'Daily Derby Bag'), d: today() };
  }
  function renderCup() { if (V5) V5.renderCupSheet($('cc-cup-body'), cup, meta); }
  function startCup() {
    if (session) return;
    if (phase === 'landed') hideCard();
    cup = C.cupCreate(today(), (meta.cups ? meta.cups.wins : 0) + Math.floor(Math.random() * 999));
    setWater(C.cupRounds[0].water, null);
    toast('🏅 Angler Cup R1: River Qualifier (5 casts)!'); buzz([35, 35, 70]); tone(740, .12, 'triangle', .1);
  }
  function sessionHud() {
    const el = $('cc-session'); root.dataset.session = session ? '1' : ''; if (!el) return;
    el.hidden = !session;
    if (session) {
      const rk = session.mode === 'derby' ? derbyRank(session.w, session.n) : null;
      const totalSec = session.mode === 'derby' ? 90 : 180;
      const pct = Math.max(0, Math.min(100, Math.round((session.left / totalSec) * 100)));
      el.innerHTML = '<b>' + (rk ? '🏆 ' : '') + clock(session.left) + '</b><span>' + lb(session.w) + ' · ' + session.n + ' fish' + (rk ? ' · ' + rk.name : '') + '</span><i class="cc-derby-meter" aria-hidden="true"><u style="width:' + pct + '%"></u></i>';
    }
    const db = $('cc-derby-btn');
    if (db) { db.textContent = session && session.mode === 'derby' ? '🏆 Derby live' : '🏆 Daily Derby'; db.disabled = !!session; }
    renderRival();
  }
  function startDerby() {
    if (session) return;
    if (phase === 'landed') again();
    session = { left: 90, w: 0, n: 0, bestW: 0, bestName: '', mode: 'derby', water };
    sessionResult = '';
    hud(); toast('🏆 90s Daily Derby! Land the heaviest bag!'); buzz([35, 35, 70]); tone(784, .12, 'triangle', .1);
  }
  function startSession() {
    if (C.level(career) < C.unlocks.session || session) return;
    session = { left: 180, w: 0, n: 0, bestW: 0, bestName: '', mode: 'session', water }; sessionResult = ''; if (phase === 'landed') again(); hud(); toast('3 minutes. The most weight wins.');
  }
  function endSession() {
    const s = session, r = C.sessionEnd(career, meta, s.w, s.n); session = null; saveMeta(); save();
    if (s.mode === 'derby') {
      const rk = derbyRank(s.w, s.n);
      let beat = false;
      if (rival && rival.kind === 'derby' && !rival.beaten && s.w > rival.weightKg) { rival.beaten = true; beat = true; renderRival(); }
      lastDerby = { w: s.w, n: s.n, bestW: s.bestW || 0, bestName: s.bestName || '', water: s.water || water, date: today(), coins: r.coins, beat };
      sessionResult = '<div class="cc-derby-card"><h4>' + rk.icon + ' 90s Daily Derby: ' + esc(rk.name) + '</h4>'
        + (beat ? '<p><b>👑 CROWN CLAIMED! You beat the rival derby bag!</b></p>' : '')
        + '<p><b>' + lb(s.w) + '</b> total · ' + s.n + ' fish on ' + esc(G.waters[lastDerby.water].name) + (s.bestName ? ' · Biggest: ' + lb(s.bestW) + ' ' + esc(s.bestName) : '') + '</p>'
        + '<p>' + (r.best ? '🏆 New personal best! ' : meta.best ? 'Best bag: ' + lb(meta.best) + '. ' : '') + '+' + r.coins + ' coins</p>'
        + '<button type="button" class="cc-derby-share" data-act="share-derby">⚔️ Share Derby Scorecard &amp; Challenge Friends</button>'
        + '<button type="button" class="cc-rival-copy-btn" data-copy-rival="derby">⚔️ Challenge a Friend (Copy Rival Link)</button></div>';
      checkGhost(0, s.w, 0);
    } else {
      sessionResult = '<p class="cc-result"><b>Session over: ' + s.n + ' fish, ' + lb(s.w) + '</b><br>' + (r.best ? 'A new best. ' : meta.best ? 'Your best: ' + lb(meta.best) + '. ' : '') + '+' + r.coins + ' coins</p>';
    }
    if (phase === 'lost') toReady(); hud(); buzz([60, 60, 160]); openSheet('cc-goals-sheet', renderGoals); sessionResult = '';
  }
  function renderGoals() {
    const host = $('cc-goals-body'); if (!host) return;
    const lv = C.level(career), rk = C.rank(C.rankPoints(log.collected, book)), def = C.questOf(quest), free = meta.swap !== quest.id + ':' + quest.done, { rows, bonus } = dailyRows();
    host.innerHTML = '<h3>Rank</h3><p><b>' + esc(rk.name) + '</b> · ' + rk.points + ' rank points · level ' + lv + (rk.next ? '. Next rank: ' + esc(rk.next.name) + ' at ' + rk.next.points + ' points.' : '.') + ' Each species in the Fish Log gives 1 point. Each star gives 3.</p>'
      + '<h3>Quest · +' + def.coins + ' coins</h3><div class="cc-row"><p>' + esc(def.text) + ' · ' + quest.n + ' of ' + def.need + '</p><button type="button" data-act="swap"' + (!free && career.coins < 30 ? ' disabled' : '') + '>' + (free ? 'Change quest' : 'Change · 30 coins') + '</button></div>'
      + '<h3>Today</h3><ul class="cc-checks">' + rows.map(r => '<li class="' + (r.n >= r.need ? 'done' : '') + '"><span>' + esc(r.text) + '</span><em>' + r.n + ' of ' + r.need + ' · +' + r.coins + '</em></li>').join('') + '</ul><p class="cc-small">' + (bonus ? 'All three done today. The bonus is in your coins.' : 'All three done: ' + C.dailyBonus + ' coins more.') + '</p>'
      + '<h3>3-minute session &amp; Daily Derby</h3>' + sessionResult + '<button type="button" class="cc-rival-copy-btn" data-copy-rival="derby">⚔️ Challenge a Friend (Copy Rival Link)</button>' + (lv >= C.unlocks.session ? '<div class="cc-row"><p>Land the most weight in 3 minutes. 15 coins for each fish, 150 coins for a new best.' + (meta.best ? ' Your best: ' + lb(meta.best) + '.' : '') + '</p><button type="button" data-act="session"' + (session ? ' disabled' : '') + '>' + (session ? 'Running' : 'Start') + '</button></div>' : '<p class="cc-small">Opens at level ' + C.unlocks.session + '.</p>')
      + '<h3>Stars</h3><ul class="cc-checks">' + WATER_ORDER.map(w => { const st = C.waterStars(w, log.collected, book); return '<li><span>' + esc(G.waters[w].name) + ' <i>' + starText(st.stars) + '</i></span><em>' + st.got + ' of ' + st.all + ' species · ' + st.big + ' trophy size</em></li>'; }).join('') + '</ul><p class="cc-small">1 star: half of the species of a water (100 coins). 2 stars: all species (300 coins). 3 stars: a trophy-size catch of each species (800 coins).</p>';
  }
  // Supplies, workshop and line setup: more to buy after the nine tackle items.
  function renderShop() {
    const host = $('cc-shop-more'); if (!host) return;
    const lv = C.level(career), row = (name, text, btn) => '<li><div><b>' + esc(name) + '</b><span>' + esc(text) + '</span></div>' + btn + '</li>';
    let html = '';
    if (log.total) html += '<h3>Supplies</h3><ul class="cc-tackle">' + C.supplies.map(x => row(x.name + (meta[x.id] ? ' · ' + meta[x.id] + (x.id === 'scent' ? ' casts left' : ' ready') : ''), x.text, '<button type="button" data-sup="' + x.id + '"' + (career.coins < x.cost || meta[x.id] + x.add > x.max ? ' disabled' : '') + '>' + x.cost + ' coins</button>')).join('') + '</ul>';
    html += '<h3>Workshop</h3>' + (lv >= C.unlocks.workshop ? '<ul class="cc-tackle">' + C.upgrades.map(u => { const n = meta.up[u.id], cost = u.costs[n]; return row(u.name + ' · level ' + n + ' of ' + u.costs.length, u.text, '<button type="button" data-up="' + u.id + '"' + (cost === undefined || career.coins < cost ? ' disabled' : '') + '>' + (cost === undefined ? 'Full' : cost + ' coins') + '</button>'); }).join('') + '</ul>' : '<p class="cc-small">Opens at level ' + C.unlocks.workshop + '. Three parts, four levels each.</p>');
    html += '<h3>Line setup</h3>' + (lv >= C.unlocks.setup ? '<ul class="cc-tackle">' + C.setups.map(x => row(x.name, x.text, '<button type="button" data-setup="' + x.id + '"' + (meta.setup === x.id ? ' disabled' : '') + '>' + (meta.setup === x.id ? 'In use' : 'Use') + '</button>')).join('') + '</ul>' : '<p class="cc-small">Opens at level ' + C.unlocks.setup + '. A light, a balanced or a heavy line. No cost.</p>');
    if (V5) html += V5.renderTackleRigSection(meta);
    host.innerHTML = html;
  }
  function renderWaters() {
    const lv = C.level(career);
    $('cc-waters-list').innerHTML = WATER_ORDER.map(w => '<button type="button" data-w="' + w + '" aria-pressed="' + (!place && w === water) + '" style="background-image:url(' + PLATES[w].thumb + ')"><b>' + esc(G.waters[w].name) + '</b><span>' + G.species.filter(s => s.water === w).length + ' species · ' + starText(C.waterStars(w, log.collected, book).stars) + (w === daily.water ? ' · daily bonus' : '') + '</span></button>').join('');
    $('cc-places-list').innerHTML = places.map(p => { const locked = p.level > lv, o = career.objectives[p.id] || [], done = o.filter(Boolean).length; return '<li class="' + (locked ? 'locked' : '') + (place && place.id === p.id ? ' on' : '') + '"><div><b>' + esc(p.name) + '</b><span>' + esc(p.country) + ' · ' + esc(C.targets(p).map(s => s.name).slice(0, 3).join(', ')) + (done ? ' · ' + done + '/3 goals' : '') + '</span></div>' + (locked ? '<em>Level ' + p.level + '</em>' : '<button type="button" data-p="' + esc(p.id) + '">Fish here</button>') + '<a href="' + esc(p.canonicalPath) + '">Real trip ↗</a></li>'; }).join('');
  }
  function renderTackle() {
    $('cc-tackle-coins').textContent = career.coins.toLocaleString() + ' coins'; renderShop();
    $('cc-tackle-list').innerHTML = C.gear.map(g => { const own = career.owned.includes(g.id), on = career.equipped[g.slot] === g.id; return '<li><div><b>' + esc(g.name) + '</b><span>' + esc(TACKLE[g.id] || g.effect) + '</span><a href="/guides/' + g.guide + '/">See the real gear ↗</a></div><button type="button" data-g="' + g.id + '" ' + (on || (!own && career.coins < g.cost) ? 'disabled' : '') + '>' + (on ? 'In use' : own ? 'Use' : g.cost + ' coins') + '</button></li>'; }).join('');
  }
  // What each item does in this game. The names and prices come from the shared career rules.
  const TACKLE = { spinner: 'Fish come to the float sooner. A few more rare fish.', fly: 'The strongest pull on fish. More rare fish.', jig: 'Fish come to the float a little sooner.', rod: 'Shorter runs. One more fish in reach.', line: 'A stronger line. The bar climbs slower.', reel: 'Brings line in 18% faster.', waders: 'More time to tap when the float goes under.', kayak: 'Sonar: a dot shows how rare each shadow is. More time to hook.', boat: 'Sonar, and one more fish in reach.' };
  function openSheet(id, render) { const d = $(id); if (!d || phase === 'fight' || phase === 'strike') return; render && render(); markPause(true); if (d.showModal) d.showModal(); else d.setAttribute('open', ''); if (id === 'cc-log-sheet') renderLog(); }
  document.querySelectorAll('.cc-sheet').forEach(d => { d.addEventListener('close', () => { markPause(false); last = 0; }); d.addEventListener('click', e => { if (e.target === d || e.target.closest('[data-close]')) d.close(); }); });

  $('cc-water-btn').onclick = () => openSheet('cc-waters-sheet', renderWaters);
  $('cc-tackle-btn').onclick = () => openSheet('cc-tackle-sheet', renderTackle);
  $('cc-log-btn').onclick = () => openSheet('cc-log-sheet');
  $('cc-waters-list').onclick = e => { const b = e.target.closest('[data-w]'); if (!b) return; setWater(b.dataset.w, null); $('cc-waters-sheet').close(); renderDaily(); };
  $('cc-places-list').onclick = e => { const b = e.target.closest('[data-p]'); if (!b) return; const p = places.find(x => x.id === b.dataset.p); if (!p || p.level > C.level(career)) return; if (!career.permits.includes(p.licence)) career.permits.push(p.licence); setWater(p.water, p); $('cc-waters-sheet').close(); renderDaily(); };
  if ($('cc-quest') && $('cc-quest').tagName === 'BUTTON') $('cc-quest').onclick = () => openSheet('cc-goals-sheet', renderGoals);
  if ($('cc-rig')) $('cc-rig').onclick = e => {
    const b = e.target.closest('[data-depth]');
    if (b) setDepth(+b.dataset.depth);
    else if (e.target.closest('#cc-lure') && phase === 'ready') nextLure();
    else if (e.target.closest('[data-cycle-knot]')) { const i = C.knots.findIndex(x => x.id === meta.knot); meta.knot = C.knots[(i + 1) % C.knots.length].id; saveMeta(); hud(); toast('Knot: ' + rig.knot.name); }
    else if (e.target.closest('[data-cycle-drag]')) { meta.drag = meta.drag === 'safe22' ? 'strike30' : 'safe22'; saveMeta(); hud(); toast('Drag: ' + rig.drag.name); }
  };
  if ($('cc-cond-pill')) $('cc-cond-pill').onclick = () => { condShift = (condShift + 1) % 6; hud(); toast(cond.regimeName + ' · ' + cond.barometer.short + ' (Ideal: ' + cond.optimalDepthName + ')'); };
  if ($('cc-sonar-btn')) $('cc-sonar-btn').onclick = () => { sonarOn = !sonarOn; hud(); };
  if ($('cc-cad-btn')) $('cc-cad-btn').onclick = e => { e.stopPropagation(); if (phase === 'wait') tapWait(); };
  if ($('cc-cup-btn')) $('cc-cup-btn').onclick = () => openSheet('cc-cup-sheet', renderCup);
  if ($('cc-cup-hud')) $('cc-cup-hud').onclick = () => openSheet('cc-cup-sheet', renderCup);
  if ($('cc-daily-cup')) $('cc-daily-cup').onclick = () => { $('cc-stage').scrollIntoView({ block: 'start', behavior: still() ? 'auto' : 'smooth' }); startCup(); };
  if ($('cc-cup-body')) $('cc-cup-body').onclick = e => {
    const b = e.target.closest('[data-cup-act]'); if (!b) return;
    $('cc-cup-sheet').close();
    if (b.dataset.cupAct === 'start') startCup();
    else if (b.dataset.cupAct === 'next' && cup && cup.active) { cup.lastRound = null; setWater(C.cupRounds[cup.round].water, null); toast('🏅 R' + (cup.round + 1) + ': ' + C.cupRounds[cup.round].name + '!'); }
  };
  if ($('cc-goals-body')) $('cc-goals-body').onclick = e => {
    const b = e.target.closest('[data-act]'); if (!b) return;
    if (b.dataset.act === 'swap') { if (C.questSwap(career, quest, meta, questCtx())) { write(QUEST_KEY, quest); saveMeta(); save(); hud(); renderGoals(); } }
    else if (b.dataset.act === 'session') { $('cc-goals-sheet').close(); startSession(); }
    else if (b.dataset.act === 'derby') { $('cc-goals-sheet').close(); startDerby(); }
    else if (b.dataset.act === 'share-derby') { shareDerby(b); }
  };
  if ($('cc-shop-more')) $('cc-shop-more').onclick = e => {
    const b = e.target.closest('button'); if (!b) return;
    const ok = b.dataset.sup ? C.supply(career, meta, b.dataset.sup) : b.dataset.up ? C.upgrade(career, meta, b.dataset.up) : b.dataset.setup ? (meta.setup = b.dataset.setup, true) : b.dataset.knot ? (meta.knot = b.dataset.knot, true) : b.dataset.drag ? (meta.drag = b.dataset.drag, true) : false;
    if (ok) { saveMeta(); save(); hud(); renderTackle(); tone(880, .08, 'triangle', .08); }
  };
  $('cc-tackle-list').onclick = e => { const b = e.target.closest('[data-g]'); if (!b) return; if (C.buy(career, b.dataset.g)) { save(); hud(); renderTackle(); while (fish.length < fishCount()) fish.push(spawn(true)); tone(880, .08, 'triangle', .08); } };
  $('cc-sound').onclick = () => { sound = !sound; write('castward-sound', sound ? 'on' : 'off'); hud(); if (sound) tone(660, .12, 'triangle', .1); };
  $('cc-full').onclick = () => { const on = !root.classList.contains('cc-fullview'); root.classList.toggle('cc-fullview', on); document.documentElement.classList.toggle('cc-lock', on); $('cc-full').setAttribute('aria-pressed', String(on)); $('cc-full').textContent = on ? 'Exit full view' : 'Full view'; requestAnimationFrame(resize); };
  $('cc-again').onclick = again;
  $('cc-card').addEventListener('click', e => { if (e.target === e.currentTarget && performance.now() - cardAt > 600) again(); });
  if ($('cc-share')) $('cc-share').onclick = shareCatch;
  if ($('cc-challenge')) $('cc-challenge').onclick = challengeBuddy;
  if ($('cc-derby-btn')) $('cc-derby-btn').onclick = startDerby;
  if ($('cc-daily-derby')) $('cc-daily-derby').onclick = () => { $('cc-stage').scrollIntoView({ block: 'start', behavior: still() ? 'auto' : 'smooth' }); startDerby(); };
  if ($('cc-rival-go')) $('cc-rival-go').onclick = startDerby;
  if ($('cc-rival-close')) $('cc-rival-close').onclick = () => { rival = null; renderRival(); };
  $('cc-card-log').onclick = () => openSheet('cc-log-sheet');
  if ($('cc-daily-go')) $('cc-daily-go').onclick = () => { setWater(daily.water, null); renderDaily(); $('cc-stage').scrollIntoView({ block: 'start', behavior: still() ? 'auto' : 'smooth' }); };

  /* ---------- Input: one finger, or Space ---------- */
  const point = e => { const b = canvas.getBoundingClientRect(); return { x: e.clientX - b.left, y: e.clientY - b.top }; };
  function press(p) {
    if (paused) return;
    if (phase === 'wait') tapWait(); else if (phase === 'strike') hook(); else if (phase === 'fight') { if (F.net) netTap(); else hold = true; }
  }
  canvas.addEventListener('pointerdown', e => { if (e.button > 0) return; if (phase === 'lost' && lost.t > .45 && !paused) toReady(); const p = point(e); tapStart = phase === 'ready' ? { ...p, id: e.pointerId, time: performance.now() } : null; if (phase === 'fight') { try { canvas.setPointerCapture(e.pointerId); } catch {} } press(p); });
  canvas.addEventListener('pointerup', e => { hold = false; if (tapStart && tapStart.id === e.pointerId && phase === 'ready' && !paused) { const p = point(e); if (Math.hypot(p.x - tapStart.x, p.y - tapStart.y) < 14) castTo(p.x, p.y); } tapStart = null; });
  canvas.addEventListener('pointercancel', () => { hold = false; tapStart = null; });
  canvas.addEventListener('contextmenu', e => e.preventDefault());
  canvas.addEventListener('keydown', e => {
    if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); if (e.repeat) return; if (phase === 'lost' && lost.t > .45) toReady(); if (phase === 'ready') { if (!aim) aim = { u: fish[0] ? fish[0].u : 0, d: fish[0] ? fish[0].d : .5 }; const p = proj(aim.u, aim.d); castTo(p.x, p.y); } else if (phase === 'landed') again(); else press(); }
    else if ('123'.includes(e.key) && e.key) setDepth(+e.key - 1);
    else if (e.key.startsWith('Arrow') && phase === 'ready') { e.preventDefault(); aim = aim || { u: 0, d: .5 }; keyAim = true; if (e.key === 'ArrowLeft') aim.u -= .08; if (e.key === 'ArrowRight') aim.u += .08; if (e.key === 'ArrowUp') aim.d += .05; if (e.key === 'ArrowDown') aim.d -= .05; aim.u = clamp(aim.u, -1, 1); aim.d = clamp(aim.d, .16, .88); }
  });
  canvas.addEventListener('keyup', e => { if (e.key === ' ' || e.key === 'Enter') hold = false; });
  window.addEventListener('blur', () => { hold = false; });

  /* ---------- Loop ---------- */
  let last = 0, raf = 0;
  function frame(now) {
    raf = 0; if (!visible || document.hidden) return;
    const dt = last ? Math.min(.05, (now - last) / 1000) : 0; last = now;
    if (!paused && W) { step(dt); draw(); }
    raf = requestAnimationFrame(frame);
  }
  const wake = () => { if (!raf && visible && !document.hidden) { last = 0; raf = requestAnimationFrame(frame); } };
  new IntersectionObserver(es => { visible = es[0].isIntersecting; wake(); }).observe(canvas);
  document.addEventListener('visibilitychange', () => { hold = false; wake(); });
  new ResizeObserver(resize).observe(canvas);
  const logSection = document.querySelector('.cc-log-section [data-fish-log]');
  if (logSection) new IntersectionObserver((es, o) => { if (es[0].isIntersecting) { renderLog(); o.disconnect(); } }, { rootMargin: '300px' }).observe(logSection);

  root.addEventListener('click', e => {
    const rb = e.target.closest('[data-copy-rival]');
    if (rb && V5) { V5.copyRivalLink(rivalPayloadFor(rb.dataset.copyRival), rb, toast); return; }
    const gb = e.target.closest('[data-ghost-go]');
    if (gb) { if (gb.dataset.ghostGo === 'cup') startCup(); else if (gb.dataset.ghostGo === 'boss') { addGold(true); } else startDerby(); return; }
    if (e.target.closest('[data-ghost-close]')) { ghost = null; if (V5) V5.renderGhostBanner($('cc-ghost-banner'), null); }
  });
  /* ---------- Start ---------- */
  rival = parseChallengeParams();
  ghost = V5 ? V5.parseGhostParam() : null;
  const startPlace = rival ? null : places.find(p => p.id === career.place);
  let startWater = rival ? rival.water : startPlace ? startPlace.water : (() => { try { return localStorage.getItem('castward-water'); } catch { return null; } })();
  if (!G.waters[startWater]) startWater = 'river';
  resize(); setWater(startWater, startPlace || null); renderLog(); renderDaily(); renderRival();
  if (V5 && ghost) V5.renderGhostBanner($('cc-ghost-banner'), ghost);
  if (!meta.starsSeeded) { let got = 0; for (const w of WATER_ORDER) got += C.starsClaim(career, meta, w, log.collected, book).coins; meta.starsSeeded = true; saveMeta(); if (got) { save(); hud(); setTimeout(() => toast('Stars for your Fish Log: +' + got + ' coins'), 3200); } }
  if (rival) setTimeout(() => toast(rival.kind === 'catch' ? '⚔️ Beat ' + lb(rival.weightKg) + ' to steal the crown!' : '🏆 Beat ' + lb(rival.weightKg) + ' in 90s Daily Derby!'), 700);
  else if (dailyBonus && log.total) setTimeout(() => toast('Welcome back. Day ' + career.streak + ': coins added.'), 900);
  // Test hooks: read the state, or move the clock by hand (browser tests run with a throttled frame clock).
  window.CastwardPlay = { advance(sec, quiet) { for (let left = sec; left > 1e-6; left -= 1 / 60) step(Math.min(1 / 60, left)); if (!quiet) draw(); }, bench(n = 120) { const t0 = performance.now(); for (let i = 0; i < n; i++) { t += 1 / 60; draw(); } return (performance.now() - t0) / n; }, shareCanvas, challengeText, challengeLink, derby: startDerby, cup: startCup, cond: () => cond, shiftFront() { condShift = (condShift + 1) % 6; hud(); return cond; }, toggleSonar() { sonarOn = !sonarOn; hud(); return sonarOn; }, boss() { const f = addGold(true); f.u = .1; f.d = .5; f.alpha = 1; hint(); return f.boss; }, rival: () => rival, light(n) { light = n % LIGHTS.length; lightCasts = 0; bake(); hud(); }, meta: () => JSON.parse(JSON.stringify(meta)), depth: setDepth, session: startSession, grant(n) { career.coins += n; career.xp += 0; save(); hud(); }, buy(kind, id) { const ok = kind === 'gear' ? C.buy(career, id) : kind === 'up' ? C.upgrade(career, meta, id) : kind === 'sup' ? C.supply(career, meta, id) : kind === 'knot' ? (meta.knot = id, true) : kind === 'drag' ? (meta.drag = id, true) : (meta.setup = id, true); saveMeta(); save(); hud(); return ok; }, gold() { const f = addGold(); f.u = .1; f.d = .5; f.alpha = 1; hint(); return f.sp.id; }, quest(id) { quest.id = id; quest.n = 0; quest.ids = []; hud(); }, state: () => ({ net: F && F.net ? { t: F.net.t, good: netGood() } : null, wear: F ? F.wear : 0, loose: F ? F.loose : 0, hard: F ? F.hard : 0, hookGold: !!(hooked && hooked.gold), boss: F && F.boss ? F.boss.id : null, bossPhase: F ? F.bossPhase : 0, cond, sonarOn, cup: cup ? { round: cup.round, cast: cup.cast, active: cup.active, playerBag: cup.playerBag } : null, knot: meta.knot, drag: meta.drag, session: session ? { ...session } : null, depthOpen: depthOpen(), owned: career.owned.slice(), strikeT: wait && wait.seq ? wait.stepT : 0, streak, quest: { id: quest.id, n: quest.n, done: quest.done }, flow: F ? F.flow : 0, gold: fish.filter(f => f.gold).length, lostT: lost ? lost.t : 0, level: C.level(career), xp: career.xp, light: LIGHTS[light].name, rarity: hooked ? hooked.sp.rarity : '', size: hooked ? hooked.spec.size : 0, reason: lost ? lost.reason : '', phase, water, tension: F ? F.tension : 0, mode: F ? F.mode : '', kind: F ? F.kind : '', jump: F ? F.jump : 0, dist: F ? F.dist : 0, fish: fish.map(f => { const p = proj(f.u, f.d); return { x: Math.round(p.x), y: Math.round(p.y), state: f.state, id: f.sp.id, boss: f.boss ? f.boss.id : null }; }), total: log.total, coins: career.coins }) };
  wake();
})();
