/* Cast & Catch 5.0 modular helpers: Live Sonar Scope, Conditions Pill, Active Cadence HUD, Knot/Drag Rigging, 3-Stage Angler Cup & Boss Leviathans. */
(function (scope) {
  'use strict';
  const G = scope.CastwardGame, C = scope.CastwardCareer;
  const esc = x => String(x).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const lb = kg => (kg * 2.20462 >= 10 ? (kg * 2.20462).toFixed(0) : (kg * 2.20462).toFixed(1)) + ' lb';
  const CONTOURS = {
    river: [.74, .7, .78, .86, .82, .72, .76, .84],
    lake: [.66, .7, .75, .88, .92, .85, .78, .72],
    ice: [.72, .74, .82, .86, .84, .8, .85, .88],
    flats: [.58, .6, .64, .74, .78, .72, .66, .62],
    reef: [.68, .62, .78, .64, .84, .7, .88, .76],
    offshore: [.7, .78, .86, .92, .94, .92, .88, .94]
  };
  function drawSonar(cv, st) {
    if (!cv || !st) return;
    const w = 224, h = 122, r = Math.min(window.devicePixelRatio || 1, 2);
    if (cv.width !== w * r || cv.height !== h * r) { cv.width = w * r; cv.height = h * r; }
    const g = cv.getContext('2d');
    g.setTransform(r, 0, 0, r, 0, 0);
    const adv = !!(st.gear && st.gear.sonar);
    const bg = g.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0, '#071b1f'); bg.addColorStop(1, '#041014');
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    // Grid + depth labels.
    g.strokeStyle = 'rgba(98,214,196,.15)'; g.lineWidth = 1;
    for (let i = 1; i <= 3; i++) {
      const y = 22 + (h - 32) * (i / 4);
      g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke();
    }
    g.fillStyle = 'rgba(170,235,222,.72)'; g.font = '700 9px monospace';
    g.fillText('2m', 4, 38); g.fillText('6m', 4, 65); g.fillText('10m', 4, 92);
    // Thermocline / current line.
    const thY = 22 + (h - 38) * (st.cond ? st.cond.thermoclineY : .55);
    g.save(); g.setLineDash([4, 3]); g.strokeStyle = st.cond && st.cond.coastal ? 'rgba(92,208,240,.55)' : 'rgba(243,207,122,.55)';
    g.beginPath(); g.moveTo(22, thY); g.lineTo(w - 4, thY); g.stroke(); g.restore();
    g.fillStyle = st.cond && st.cond.coastal ? '#7adbf7' : '#f3cf7a';
    g.fillText(st.cond && st.cond.coastal ? 'FLOW' : 'THERMO', w - 42, thY - 3);
    // Forward-facing target cone (upgraded with Kayak / Skiff).
    if (adv) {
      g.save();
      const cg = g.createRadialGradient(22, 20, 6, 22, 20, w * .95);
      cg.addColorStop(0, 'rgba(90,235,180,.22)'); cg.addColorStop(1, 'rgba(40,180,150,.02)');
      g.fillStyle = cg; g.beginPath(); g.moveTo(22, 20); g.lineTo(w, 24); g.lineTo(w, h - 10); g.lineTo(36, h - 10); g.closePath(); g.fill();
      const sw = ((st.t || 0) * .55) % 1, ang = .1 + sw * .95;
      g.strokeStyle = 'rgba(130,255,205,.38)'; g.lineWidth = 1.4;
      g.beginPath(); g.moveTo(22, 20); g.lineTo(22 + Math.cos(ang) * w, 20 + Math.sin(ang) * h); g.stroke();
      g.restore();
    }
    // Bottom drop-off structure contour.
    const pts = CONTOURS[st.water] || CONTOURS.river;
    g.beginPath(); g.moveTo(0, h);
    pts.forEach((v, i) => {
      const x = (i / (pts.length - 1)) * w, y = 20 + (h - 24) * v + Math.sin((st.t || 0) * .4 + i) * 1.1;
      g.lineTo(x, y);
    });
    g.lineTo(w, h); g.closePath();
    const bgr = g.createLinearGradient(0, h * .55, 0, h);
    bgr.addColorStop(0, 'rgba(202,158,76,.65)'); bgr.addColorStop(.35, 'rgba(116,84,38,.75)'); bgr.addColorStop(1, '#1d1810');
    g.fillStyle = bgr; g.fill();
    g.strokeStyle = '#f3cf7a'; g.lineWidth = 1.4; g.stroke();
    // Moving fish echo blips in forward-facing mode (plus subtle unmarked echoes in starter mode).
    const fish = st.fish || [];
    for (const f of fish) {
      if (f.state === 'flee' && f.alpha < .2) continue;
      const fx = 28 + ((f.u + 1.1) / 2.2) * (w - 42);
      const dSlot = C.depthOf[f.sp.id] ?? 1;
      const fy = 26 + (h - 46) * (dSlot === 0 ? .2 : dSlot === 1 ? .5 : .78) + (f.d - .5) * 10;
      const isBoss = !!f.boss;
      if (adv) {
        const col = isBoss ? '#ff6b6b' : f.sp.rarity === 'legendary' || f.gold ? '#ffd678' : f.sp.rarity === 'rare' ? '#6cd8ff' : '#8ce8a8';
        g.fillStyle = col;
        g.beginPath(); g.ellipse(fx, fy, isBoss ? 6.5 : 4.2 * Math.min(1.4, f.big), isBoss ? 3.2 : 2.1, 0, 0, Math.PI * 2); g.fill();
        if (isBoss) {
          g.strokeStyle = '#ffd678'; g.lineWidth = 1.2;
          g.beginPath(); g.arc(fx, fy, 7 + Math.sin((st.t || 0) * 6) * 2, 0, Math.PI * 2); g.stroke();
        }
      } else {
        g.fillStyle = 'rgba(140,210,190,.32)';
        g.beginPath(); g.arc(fx, fy, 2.2, 0, Math.PI * 2); g.fill();
      }
    }
    // Live lure depth trace.
    if (st.lure && (st.phase === 'wait' || st.phase === 'strike' || st.phase === 'fight')) {
      const lx = 28 + ((st.lure.u + 1.1) / 2.2) * (w - 42);
      const depthIdx = st.meta ? st.meta.depth : 1;
      const ly = 26 + (h - 46) * (depthIdx === 0 ? .2 : depthIdx === 1 ? .5 : .78) + Math.sin((st.t || 0) * 5) * 2;
      g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 1;
      g.beginPath(); g.moveTo(22, 18); g.quadraticCurveTo((22 + lx) / 2, ly + 8, lx, ly); g.stroke();
      g.fillStyle = '#fff'; g.beginPath(); g.arc(lx, ly, 3, 0, Math.PI * 2); g.fill();
    }
    // Header strip.
    g.fillStyle = 'rgba(6,22,26,.86)'; g.fillRect(0, 0, w, 17);
    g.fillStyle = adv ? '#7ef0b8' : '#b8d8d0'; g.font = '700 9.5px monospace';
    g.fillText(adv ? 'LIVE CONE · FORWARD' : 'DEPTH SCOPE · STARTER', 6, 12);
    if (st.cond) {
      g.fillStyle = '#f3cf7a'; g.textAlign = 'right';
      g.fillText(st.cond.barometer.short, w - 6, 12); g.textAlign = 'left';
    }
    if (!adv) {
      g.fillStyle = 'rgba(247,242,226,.74)'; g.font = '600 8.5px sans-serif';
      g.fillText('Equip Kayak/Skiff for Target Cone echoes', 6, h - 4);
    }
  }

  function renderCondPill(el, cond, meta) {
    if (!el || !cond) return;
    const matched = meta && meta.depth === cond.optimalDepth;
    el.innerHTML = '<span aria-hidden="true">' + cond.regime.icon + '</span> ' + esc(cond.pill)
      + ' <em>· Ideal: ' + esc(cond.optimalDepthName) + (matched ? ' ✓' : '') + '</em>';
    el.title = cond.regimeName + ' | ' + cond.baroName + ' | Moon: ' + cond.moon.name + ' | Optimal hook: ' + cond.optimalDepthName + ' (tap to cycle front)';
    el.dataset.baro = cond.barometer.id;
  }

  function renderCadence(el, wait, phase) {
    if (!el) return;
    const show = phase === 'wait' && wait && wait.cad && !wait.aid;
    el.hidden = !show;
    if (!show) return;
    const fill = el.querySelector('[data-cad-needle]'), name = el.querySelector('[data-cad-name]'), hits = el.querySelector('[data-cad-hits]');
    if (name) name.textContent = wait.cad.name;
    if (hits) hits.textContent = wait.cadHits ? 'Sync x' + wait.cadHits + ' (+' + Math.round(wait.cadHits * 14) + '% bite)' : 'Tap on gold band';
    if (fill) fill.style.left = Math.round(Math.min(1, wait.cadPhase || 0) * 100) + '%';
    el.dataset.hot = wait.cadPhase >= .55 && wait.cadPhase <= .96 ? '1' : '';
  }

  function renderRigPills(host, meta) {
    if (!host || !meta) return;
    const k = C.knots.find(x => x.id === meta.knot) || C.knots[0];
    const d = C.dragPresets.find(x => x.id === meta.drag) || C.dragPresets[0];
    host.innerHTML = '<button type="button" class="cc-v5-pill" data-cycle-knot title="' + esc(k.detail) + '">Knot: <b>' + esc(k.name) + '</b></button>'
      + '<button type="button" class="cc-v5-pill" data-cycle-drag title="' + esc(d.detail) + '">Drag: <b>' + esc(d.name) + '</b></button>';
  }

  function renderTackleRigSection(meta) {
    return '<h3>Knot &amp; Drag Rigging</h3><ul class="cc-tackle">'
      + C.knots.map(k => '<li><div><b>' + esc(k.name) + '</b><span>' + esc(k.detail) + '</span></div><button type="button" data-knot="' + k.id + '"' + (meta.knot === k.id ? ' disabled' : '') + '>' + (meta.knot === k.id ? 'Tied' : 'Tie knot') + '</button></li>').join('')
      + C.dragPresets.map(d => '<li><div><b>' + esc(d.name) + '</b><span>' + esc(d.detail) + '</span></div><button type="button" data-drag="' + d.id + '"' + (meta.drag === d.id ? ' disabled' : '') + '>' + (meta.drag === d.id ? 'Active' : 'Set drag') + '</button></li>').join('')
      + '</ul>';
  }

  function renderCupHud(el, cup) {
    if (!el) return;
    const active = !!(cup && cup.active);
    el.hidden = !active;
    if (!active) return;
    const st = C.cupStandings(cup);
    el.innerHTML = '<b>🏅 R' + st.round.stage + ' · Cast ' + cup.cast + '/' + st.round.casts + '</b><span>#' + st.playerRank + ' of 5 · ' + lb(cup.playerBag) + ' · ' + esc(st.round.name) + '</span>';
  }

  function renderCupSheet(host, cup, meta) {
    if (!host) return;
    const rec = meta && meta.cups ? meta.cups : { wins: 0, medals: [], bestBag: 0 };
    const medals = rec.medals.length ? rec.medals.map(m => m === 'gold' ? '🥇 Gold Cup' : m === 'silver' ? '🥈 Silver Semi' : '🥉 Bronze Qual').join(' · ') : 'No Cup medals yet';
    let html = '<p class="cc-small">3-Stage 5-Cast Tournament: <b>River Qualifier</b> (Top 3 advance) → <b>Flats Semi-Final</b> (Top 2 advance) → <b>Offshore Championship</b> (1st wins Gold Cup). Wins: <b>' + rec.wins + '</b> · ' + medals + (rec.bestBag ? ' · Best 3-stage bag: ' + lb(rec.bestBag) : '') + '</p>';
    if (cup && cup.lastRound) {
      const r = cup.lastRound;
      html += '<div class="cc-derby-card"><h4>' + (r.champion ? '🏆 ANGLER CUP CHAMPION!' : r.advanced ? '🏅 ADVANCED TO ' + esc(r.nextRound.name.toUpperCase()) : '🎣 ' + esc(r.roundName.toUpperCase()) + ' COMPLETE') + '</h4>'
        + '<p>Finished <b>#' + r.rank + ' of 5</b> with <b>' + lb(r.playerBag) + '</b> · Purse: <b>+' + r.purse + ' coins</b>' + (r.medalEarned ? ' · 🏅 ' + esc(r.medalEarned) : '') + '</p></div>'
        + '<ul class="cc-checks">' + r.standings.map((row, idx) => '<li class="' + (row.isPlayer ? 'cc-cup-me' : '') + '"><span>#' + (idx + 1) + ' <b>' + esc(row.name) + '</b> (' + row.catches + ' fish)</span><em>' + lb(row.bag) + '</em></li>').join('') + '</ul>';
      if (r.advanced && cup.active) {
        html += '<div class="cc-row" style="margin-top:12px"><p>Next stage: <b>' + esc(r.nextRound.name) + '</b> (' + esc(G.waters[r.nextRound.water].name) + ' · 5 casts).</p><button type="button" data-cup-act="next">Fish ' + esc(r.nextRound.name) + ' →</button></div>';
      } else {
        html += '<div class="cc-row" style="margin-top:12px"><p>Total tournament bag: <b>' + lb(r.totalBag) + '</b>.</p><button type="button" data-cup-act="start">Start New Angler Cup</button></div>';
      }
      html += '<button type="button" class="cc-rival-copy-btn" data-copy-rival="cup">⚔️ Challenge a Friend (Copy Rival Link)</button>';
    } else if (cup && cup.active) {
      const st = C.cupStandings(cup);
      html += '<h3>Live Standings · ' + esc(st.round.name) + ' (Cast ' + cup.cast + ' of ' + st.round.casts + ')</h3>'
        + '<ul class="cc-checks">' + st.list.map((row, idx) => '<li class="' + (row.isPlayer ? 'cc-cup-me' : '') + '"><span>#' + (idx + 1) + ' <b>' + esc(row.name) + '</b> (' + row.catches + ' fish)</span><em>' + lb(row.bag) + '</em></li>').join('') + '</ul>'
        + '<div class="cc-row" style="margin-top:12px"><p>Top ' + st.round.advanceTop + ' advance after 5 casts.</p><button type="button" data-cup-act="resume">Back to water</button></div>'
        + '<button type="button" class="cc-rival-copy-btn" data-copy-rival="cup">⚔️ Challenge a Friend (Copy Rival Link)</button>';
    } else {
      html += '<div class="cc-row" style="margin-top:12px"><p>Face 4 simulated pro rivals across 3 rounds (5 casts each). Earn Cup medals and coin purses up to +550 coins.</p><button type="button" data-cup-act="start">Start Angler Cup</button></div>'
        + (rec.bestBag ? '<button type="button" class="cc-rival-copy-btn" data-copy-rival="cup">⚔️ Challenge a Friend (Copy Rival Link)</button>' : '');
    }
    host.innerHTML = html;
  }

  function renderBossHall(meta, logBest) {
    const got = new Set(meta && Array.isArray(meta.bosses) ? meta.bosses : []);
    return '<div class="cc-boss-hall"><div class="cc-boss-head"><h3>👑 Named Boss Leviathans · ' + got.size + ' of ' + G.bosses.length + ' crowned</h3>'
      + '<button type="button" class="cc-rival-copy-btn cc-rival-copy-sm" data-copy-rival="boss">⚔️ Challenge a Friend (Copy Rival Link)</button></div><ul class="cc-boss-grid">'
      + G.bosses.map(b => '<li class="' + (got.has(b.id) ? 'got' : '') + '"><b>' + (got.has(b.id) ? '👑 ' : '🔒 ') + esc(b.name) + '</b><span>' + esc(G.waters[b.water].name) + ' · ' + (got.has(b.id) ? 'Boss Crown Earned' : esc(b.lore)) + '</span></li>').join('')
      + '</ul></div>';
  }

  function parseGhostParam() {
    try {
      const raw = new URLSearchParams(window.location.search).get('rival');
      const d = G.decodeRival(raw);
      return d ? { ...d, beaten: false } : null;
    } catch { return null; }
  }

  function renderGhostBanner(el, ghost) {
    if (!el) return;
    if (!ghost) { el.hidden = true; el.innerHTML = ''; return; }
    el.hidden = false;
    el.classList.toggle('won', !!ghost.beaten);
    const modeLabel = ghost.m === 'cup' ? 'Angler Cup' : ghost.m === 'boss' ? 'Boss Catch' : '90s Daily Derby';
    const actLabel = ghost.m === 'cup' ? 'Start Angler Cup' : ghost.m === 'boss' ? 'Hunt Boss' : 'Start 90s Derby';
    if (ghost.beaten) {
      el.innerHTML = '<span class="cc-ghost-badge">🎉 RIVAL BEATEN!</span><span class="cc-ghost-msg">You crushed the <b>' + esc(ghost.s) + ' lb</b> ' + esc(modeLabel) + ' rival (' + esc(ghost.r) + ' · ' + esc(ghost.f) + ')!</span><button type="button" class="cc-ghost-cta" data-copy-rival="' + esc(ghost.m) + '">⚔️ Copy Revenge Link</button><button type="button" class="cc-ghost-x" data-ghost-close aria-label="Dismiss rival banner">×</button>';
    } else {
      el.innerHTML = '<span class="cc-ghost-badge">⚔️ RIVAL CHALLENGE</span><span class="cc-ghost-msg">Beat <b>' + esc(ghost.s) + ' lb</b> in ' + esc(modeLabel) + ' · Rival: <b>' + esc(ghost.r) + '</b> (' + esc(ghost.f) + ')</span><button type="button" class="cc-ghost-cta" data-ghost-go="' + esc(ghost.m) + '">' + actLabel + '</button><button type="button" class="cc-ghost-x" data-ghost-close aria-label="Dismiss rival banner">×</button>';
    }
  }

  function launchConfetti(stage) {
    if (!stage || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
    const cv = document.createElement('canvas');
    cv.className = 'cc-confetti';
    cv.setAttribute('aria-hidden', 'true');
    const w = stage.clientWidth || 640, h = stage.clientHeight || 420, r = Math.min(window.devicePixelRatio || 1, 2);
    cv.width = w * r; cv.height = h * r;
    stage.appendChild(cv);
    const g = cv.getContext('2d');
    const cols = ['#f3cf7a', '#7fd08e', '#ff7b54', '#6cd8ff', '#fff3c4', '#ffd678'];
    const parts = Array.from({ length: 92 }, (_, i) => ({
      x: w * (.2 + Math.random() * .6), y: h * .28 + (Math.random() - .5) * 40,
      vx: (Math.random() - .5) * 340, vy: -140 - Math.random() * 260,
      sz: 5 + Math.random() * 6, rot: Math.random() * 6.28, vr: (Math.random() - .5) * 12,
      col: cols[i % cols.length], life: 1.6 + Math.random() * .9
    }));
    let prev = performance.now(), elapsed = 0;
    function tick(now) {
      const dt = Math.min(.05, (now - prev) / 1000); prev = now; elapsed += dt;
      g.setTransform(r, 0, 0, r, 0, 0); g.clearRect(0, 0, w, h);
      let alive = 0;
      for (const p of parts) {
        p.life -= dt; if (p.life <= 0) continue; alive++;
        p.vy += 420 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.rot += p.vr * dt;
        g.save(); g.globalAlpha = Math.min(1, p.life * 1.4); g.translate(p.x, p.y); g.rotate(p.rot);
        g.fillStyle = p.col; g.fillRect(-p.sz / 2, -p.sz * .32, p.sz, p.sz * .64); g.restore();
      }
      if (alive && elapsed < 2.6) requestAnimationFrame(tick); else cv.remove();
    }
    requestAnimationFrame(tick);
  }

  async function copyRivalLink(payload, btn, onToast) {
    const url = G.rivalUrl(payload, 'https://castward.app');
    const orig = btn ? btn.textContent : '';
    const done = () => {
      if (btn) { btn.textContent = '✓ Rival Link Copied!'; setTimeout(() => { btn.textContent = orig; }, 2400); }
      if (onToast) onToast('⚔️ Rival link copied — send it to a friend to beat!');
    };
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) { await navigator.clipboard.writeText(url); done(); return url; }
    } catch {}
    try {
      const ta = document.createElement('textarea'); ta.value = url; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove(); done();
    } catch {}
    return url;
  }

  function speciesHasBossCrown(spId, meta) {
    const got = meta && Array.isArray(meta.bosses) ? meta.bosses : [];
    return G.bosses.some(b => b.speciesId === spId && got.includes(b.id));
  }

  const TAU = Math.PI * 2;
  const SHAPES = { trout: [12.5, .25], salmon: [13.5, .35], bass: [17, .2], perch: [15, .3], pike: [9, .4], grayling: [12, .4], sturgeon: [9.5, .5], slim: [11, .7], round: [25, .8], billfish: [12.5, .9], sail: [11.5, .9], mahi: [16, .75], tuna: [17.5, .9] };
  function mix(a, b, t) {
    const p = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), x = p(a), y = p(b);
    return 'rgb(' + x.map((v, i) => Math.round(v + (y[i] - v) * t)).join(',') + ')';
  }
  function drawFish(c, sp, len) {
    const [D, fork] = SHAPES[sp.shape] || SHAPES.trout, id = sp.id, shape = sp.shape;
    const col = sp.color, back = mix(col, '#0f1f1b', .6), belly = mix(col, '#f7f2df', .8), fin = mix(col, '#17251f', .38);
    const warm = { 'tigerfish': '#c8603a', 'taimen': '#b5503c', 'arctic-char': '#d2733f', 'brook-trout': '#c9703f', 'yellow-perch': '#d3833a', 'yellowfin-tuna': '#e2c23c', 'peacock-bass': '#d98b2e', 'red-drum': '#b9733f', 'snapper': '#c9604a' }[id];
    const finCol = warm || fin, tx = -36;
    c.save(); c.scale(len / 100, len / 100); c.lineJoin = 'round';
    const poly = (pts, fill, alpha = 1) => { c.globalAlpha = alpha; c.beginPath(); pts.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); c.fillStyle = fill; c.fill(); c.globalAlpha = 1; };
    const th = D * (.78 + fork * .6);
    c.beginPath(); c.moveTo(tx + 3, -D * .3); c.quadraticCurveTo(-43, -D * .55, -50, -th); c.quadraticCurveTo(-50 + fork * 10 + 2, 0, -50, th); c.quadraticCurveTo(-43, D * .55, tx + 3, D * .3); c.closePath(); c.fillStyle = id === 'taimen' ? '#a8452f' : finCol; c.fill();
    if (shape === 'sail') { c.beginPath(); c.moveTo(30, -D * .8); c.bezierCurveTo(24, -44, -6, -48, -24, -D * .7); c.closePath(); c.fillStyle = '#31506b'; c.fill(); }
    else if (shape === 'grayling') { c.beginPath(); c.moveTo(14, -D * .9); c.bezierCurveTo(8, -D - 22, -14, -D - 20, -18, -D * .8); c.closePath(); c.fillStyle = mix(col, '#6a4f7a', .5); c.fill(); }
    else if (shape === 'pike' || shape === 'sturgeon') poly([[-18, -D * .8], [-26, -D - 9], [-33, -D * .5]], finCol);
    else if (shape === 'bass' || shape === 'perch') { poly([[18, -D * .85], [14, -D - 9], [8, -D - 6], [5, -D - 11], [-1, -D - 6], [-3, -D * .95]], finCol); poly([[-5, -D * .95], [-9, -D - 10], [-20, -D - 6], [-24, -D * .6]], finCol); }
    else if (shape === 'mahi') { c.beginPath(); c.moveTo(34, -D * .95); c.bezierCurveTo(20, -D - 12, -18, -D - 7, -33, -D * .35); c.lineTo(-30, -D * .2); c.closePath(); c.fillStyle = '#2f6f7f'; c.fill(); }
    else if (shape === 'tuna' || shape === 'round' || shape === 'billfish') { poly([[10, -D * .9], [4, -D - 16], [-1, -D - 15], [0, -D * .9]], shape === 'tuna' ? '#e2c23c' : finCol); if (shape === 'tuna') for (let i = 0; i < 5; i++) { poly([[-10 - i * 5, -D * (.75 - i * .1)], [-13 - i * 5, -D * (.75 - i * .1) - 3], [-14 - i * 5, -D * (.7 - i * .1)]], '#e2c23c'); poly([[-10 - i * 5, D * (.75 - i * .1)], [-13 - i * 5, D * (.75 - i * .1) + 3], [-14 - i * 5, D * (.7 - i * .1)]], '#e2c23c'); } }
    else { poly([[8, -D * .92], [2, -D - 10], [-8, -D - 7], [-11, -D * .85]], finCol); if (shape !== 'slim') poly([[-24, -D * .55], [-28, -D * .55 - 4], [-30, -D * .45]], finCol); }
    if (shape === 'round' || shape === 'tuna' || shape === 'billfish') poly([[-2, D * .9], [-8, D + 14], [-11, D + 13], [-9, D * .85]], shape === 'tuna' ? '#e2c23c' : finCol);
    else { poly([[4, D * .9], [-1, D + 8], [-6, D * .9]], finCol); poly([[-16, D * .8], [-22, D + 7], [-27, D * .55]], finCol); }
    c.beginPath(); c.moveTo(tx, -D * .3);
    if (shape === 'mahi') c.bezierCurveTo(-14, -D * .85, 34, -D * 1.4, 46, -D * .35); else c.bezierCurveTo(-18, -D * 1.08, 22, -D * 1.14, 44, -D * .24);
    c.quadraticCurveTo(shape === 'pike' || shape === 'sturgeon' ? 56 : 51, D * .05, 43, D * .32);
    c.bezierCurveTo(24, D * 1.06, -16, D * 1.02, tx, D * .3); c.closePath();
    const g = c.createLinearGradient(0, -D, 0, D); g.addColorStop(0, back); g.addColorStop(.42, col); g.addColorStop(.62, mix(col, '#f7f2df', .35)); g.addColorStop(1, id === 'mahi-mahi' ? '#e5d86a' : id === 'arctic-char' || id === 'brook-trout' ? '#e0a36b' : belly);
    c.fillStyle = g; c.fill();
    c.save(); c.clip();
    const spots = (n, color, r, y0, y1, x0 = -34, x1 = 26) => { c.fillStyle = color; for (let i = 0; i < n; i++) { const x = x0 + ((i * 37.7) % (x1 - x0)), y = y0 + ((i * 17.3) % (y1 - y0)); c.beginPath(); c.arc(x, y, r * (.7 + (i % 3) * .25), 0, TAU); c.fill(); } };
    const bars = (n, color, x0, step, wdt, y1 = D) => { c.fillStyle = color; for (let i = 0; i < n; i++) c.fillRect(x0 + i * step, -D * 1.2, wdt, D * 1.2 + y1); };
    if (id === 'rainbow-trout') { c.fillStyle = 'rgba(196,96,110,.5)'; c.fillRect(-36, -2.5, 78, 5); }
    if (shape === 'trout' || shape === 'grayling') spots(id === 'brook-trout' || id === 'lake-trout' || id === 'arctic-char' ? 30 : 44, id === 'brook-trout' || id === 'lake-trout' || id === 'arctic-char' ? 'rgba(246,238,205,.75)' : 'rgba(24,36,32,.62)', .95, -D * .95, D * .3);
    if (id === 'brown-trout') spots(9, 'rgba(180,70,48,.8)', 1, -2, D * .5);
    if (shape === 'salmon' && id !== 'tigerfish') spots(16, 'rgba(24,36,32,.5)', .8, -D * .95, -D * .2);
    if (id === 'tigerfish') { c.fillStyle = 'rgba(20,30,30,.5)'; for (let i = 0; i < 5; i++) c.fillRect(-36, -D * .8 + i * D * .36, 76, 1.1); }
    if (id === 'atlantic-tarpon' || id === 'barramundi' || id === 'giant-trevally' || id === 'permit' || id === 'bonefish') { c.strokeStyle = 'rgba(255,255,255,.22)'; c.lineWidth = .6; for (let x = -32; x < 30; x += 6) for (let y = -D; y < D; y += 5) { c.beginPath(); c.arc(x + ((y / 5) % 2) * 3, y, 3.2, -1.2, 1.2); c.stroke(); } }
    if (id === 'yellow-perch') bars(6, 'rgba(34,50,36,.6)', -30, 10, 4.5, D * .25);
    if (id === 'walleye') bars(5, 'rgba(34,40,30,.22)', -30, 12, 6, 0);
    if (id === 'smallmouth-bass') bars(7, 'rgba(40,36,20,.28)', -30, 8.5, 3, D * .5);
    if (id === 'largemouth-bass') { c.fillStyle = 'rgba(22,34,22,.55)'; for (let i = 0; i < 13; i++) { c.beginPath(); c.ellipse(-33 + i * 5.6, -1 + (i % 2) * 1.6, 3.4, 2.6, 0, 0, TAU); c.fill(); } }
    if (id === 'peacock-bass') { bars(3, 'rgba(18,22,16,.75)', -22, 16, 5, D * .4); c.fillStyle = '#15180f'; c.beginPath(); c.arc(-38, -2, 3, 0, TAU); c.fill(); c.strokeStyle = '#e5c95a'; c.lineWidth = .9; c.stroke(); }
    if (shape === 'pike' && id !== 'wahoo' && id !== 'barracuda') spots(34, id === 'burbot' ? 'rgba(40,36,22,.4)' : 'rgba(240,236,190,.55)', 1.5, -D * .8, D * .5);
    if (id === 'wahoo') bars(13, 'rgba(46,82,120,.55)', -32, 5.5, 2.2, D * .5);
    if (id === 'barracuda') spots(9, 'rgba(26,36,40,.55)', 1.8, 0, D * .6, -32, 10);
    if (id === 'common-snook') { c.fillStyle = '#1c241f'; c.fillRect(-36, -1.2, 70, 1.5); }
    if (id === 'red-drum') { c.fillStyle = '#1b1f18'; c.beginPath(); c.arc(-32, -D * .2, 2.4, 0, TAU); c.fill(); }
    if (id === 'mahi-mahi') spots(26, 'rgba(40,110,150,.7)', .8, -D * .8, D * .7);
    if (shape === 'tuna') { c.fillStyle = 'rgba(226,194,60,.55)'; c.fillRect(-34, -3, 70, 2.2); }
    if (shape === 'billfish' || shape === 'sail') bars(11, 'rgba(190,215,235,.24)', -30, 6, 1.6, D);
    if (id === 'grouper') spots(20, 'rgba(60,44,28,.4)', 2.6, -D * .8, D * .6);
    if (shape === 'sturgeon') { c.fillStyle = 'rgba(235,232,205,.6)'; for (let i = 0; i < 12; i++) poly([[-32 + i * 5.6, -1.6], [-30 + i * 5.6, 0], [-32 + i * 5.6, 1.6], [-34 + i * 5.6, 0]], 'rgba(235,232,205,.55)'); }
    const hi = c.createLinearGradient(0, -D * .75, 0, -D * .1); hi.addColorStop(0, 'rgba(255,255,255,0)'); hi.addColorStop(.5, 'rgba(255,255,255,.3)'); hi.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = hi; c.fillRect(-36, -D, 82, D);
    c.restore();
    if (shape === 'billfish' || shape === 'sail') poly([[44, -D * .2], [76, -1.6], [44, D * .12]], back);
    c.strokeStyle = 'rgba(16,28,24,.4)'; c.lineWidth = 1; c.beginPath(); c.arc(21, 0, D * .78, -1, 1.05); c.stroke();
    poly([[19, D * .22], [8, D * .78], [4, D * .5], [12, D * .16]], finCol, .85);
    c.strokeStyle = 'rgba(16,28,24,.55)'; c.lineWidth = .9; c.beginPath(); c.moveTo(shape === 'pike' ? 53 : 48, D * .1); c.lineTo(shape === 'bass' ? 33 : 39, D * .24); c.stroke();
    const ey = -D * .2, er = Math.max(2, D * .16);
    c.fillStyle = '#e9dfae'; c.beginPath(); c.arc(36, ey, er, 0, TAU); c.fill(); c.fillStyle = '#10201c'; c.beginPath(); c.arc(36.3, ey, er * .58, 0, TAU); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(37, ey - er * .3, er * .2, 0, TAU); c.fill();
    c.restore();
  }
  function drawShadow(c, x, y, len, dir, wig, alpha, tint) {
    const w = len * .21, tail = Math.sin(wig) * len * .09;
    c.save(); c.translate(x, y); c.scale(dir, .5); c.globalAlpha = alpha;
    c.shadowColor = tint; c.shadowBlur = len * .16; c.fillStyle = tint;
    c.beginPath(); c.moveTo(len * .5, 0); c.bezierCurveTo(len * .32, -w, -len * .1, -w * .9, -len * .34, tail * .5);
    c.lineTo(-len * .52, tail - w * .75); c.lineTo(-len * .45, tail); c.lineTo(-len * .52, tail + w * .75); c.lineTo(-len * .34, tail * .5);
    c.bezierCurveTo(-len * .1, w * .9, len * .32, w, len * .5, 0); c.fill();
    c.restore();
  }

  scope.CastwardV5 = { SHAPES, drawFish, drawShadow, drawSonar, renderCondPill, renderCadence, renderRigPills, renderTackleRigSection, renderCupHud, renderCupSheet, renderBossHall, speciesHasBossCrown, parseGhostParam, renderGhostBanner, launchConfetti, copyRivalLink };
  if (typeof document !== 'undefined') {
    const wireFull = () => {
      const topBtn = document.getElementById('cc-top-full');
      const fullBtn = document.getElementById('cc-full');
      const root = document.querySelector('[data-cast-game]');
      if (!topBtn || !fullBtn || !root) return;
      const sync = () => {
        const on = root.classList.contains('cc-fullview');
        topBtn.setAttribute('aria-pressed', String(on));
        topBtn.textContent = on ? '✕ Exit' : '⛶ Full';
      };
      topBtn.addEventListener('click', () => {
        try { if (navigator.vibrate) navigator.vibrate(10); } catch {}
        fullBtn.click();
        sync();
      });
      fullBtn.addEventListener('click', () => setTimeout(sync, 0));
      window.addEventListener('keydown', e => {
        if (e.key === 'Escape' && root.classList.contains('cc-fullview')) { fullBtn.click(); sync(); }
      });
    };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wireFull);
    else wireFull();
  }
})(typeof globalThis !== 'undefined' ? globalThis : this);
