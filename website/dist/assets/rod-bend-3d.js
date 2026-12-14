/* Interactive 3D Fishing Rod Power & Action Bend Simulator (zero-dependency Canvas 3D) */
(() => {
  const root = document.querySelector('[data-rod-3d]');
  if (!root) return;
  const stage = root.querySelector('[data-rod-3d-stage]');
  const actionSel = root.querySelector('[data-rod-3d-action]');
  const powerSel = root.querySelector('[data-rod-3d-power]');
  const loadInp = root.querySelector('[data-rod-3d-load]');
  const readout = root.querySelector('[data-rod-3d-readout]');
  const targetSel = document.querySelector('[data-rod-target]');
  if (!stage) return;

  const canvas = document.createElement('canvas');
  stage.appendChild(canvas);
  const ctx = canvas.getContext('2d');

  // Action flex start along blank [0..1] (0 = handle, 1 = tip)
  const ACTIONS = {
    xf: { name: 'Extra-Fast', start: 0.72, exp: 2.8, tipBias: 1.0 },
    f:  { name: 'Fast',       start: 0.60, exp: 2.3, tipBias: 0.92 },
    mf: { name: 'Mod-Fast',   start: 0.48, exp: 1.9, tipBias: 0.85 },
    m:  { name: 'Moderate',   start: 0.34, exp: 1.6, tipBias: 0.78 },
    s:  { name: 'Slow',       start: 0.14, exp: 1.35, tipBias: 0.72 },
  };
  // Power stiffness divisor (higher = stiffer blank, needs more lb to flex)
  const POWERS = {
    ul: { name: 'Ultralight', stiff: 3.2 },
    l:  { name: 'Light',      stiff: 5.0 },
    ml: { name: 'Med-Light',  stiff: 7.2 },
    m:  { name: 'Medium',     stiff: 10.0 },
    mh: { name: 'Med-Heavy',  stiff: 14.5 },
    h:  { name: 'Heavy',      stiff: 20.0 },
    xh: { name: 'Extra-Heavy',stiff: 28.0 },
  };
  const TARGET_PRESETS = {
    'trout-stream':   { power: 'ul', action: 'f',  load: 2.0 },
    'panfish':        { power: 'l',  action: 'mf', load: 2.5 },
    'walleye':        { power: 'm',  action: 'f',  load: 5.0 },
    'bass-allround':  { power: 'mh', action: 'f',  load: 8.0 },
    'bass-crankbait': { power: 'm',  action: 'm',  load: 6.5 },
    'pike':           { power: 'mh', action: 'mf', load: 11.0 },
    'catfish':        { power: 'h',  action: 'm',  load: 15.0 },
    'muskie':         { power: 'xh', action: 'f',  load: 18.0 },
    'inshore':        { power: 'm',  action: 'f',  load: 7.5 },
  };

  let yaw = -0.26, pitch = 0.14, drag = false, lx = 0, ly = 0, t = 0;

  function resize() {
    const r = stage.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.max(300, Math.round(r.width * dpr));
    canvas.height = Math.max(240, Math.round(r.height * dpr));
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  resize();
  window.addEventListener('resize', resize);

  stage.addEventListener('pointerdown', e => { drag = true; lx = e.clientX; ly = e.clientY; stage.setPointerCapture(e.pointerId); });
  stage.addEventListener('pointermove', e => {
    if (!drag) return;
    yaw = Math.max(-0.95, Math.min(0.95, yaw + (e.clientX - lx) * 0.008));
    pitch = Math.max(-0.35, Math.min(0.65, pitch + (e.clientY - ly) * 0.007));
    lx = e.clientX; ly = e.clientY;
  });
  stage.addEventListener('pointerup', () => { drag = false; });
  stage.addEventListener('pointercancel', () => { drag = false; });

  if (targetSel) {
    targetSel.addEventListener('change', () => {
      const p = TARGET_PRESETS[targetSel.value];
      if (!p) return;
      if (powerSel) powerSel.value = p.power;
      if (actionSel) actionSel.value = p.action;
      if (loadInp) loadInp.value = String(p.load);
    });
  }

  function proj(x, y, z, w, h) {
    const cy = Math.cos(yaw), sy = Math.sin(yaw);
    const cp = Math.cos(pitch), sp = Math.sin(pitch);
    const x1 = x * cy - z * sy;
    const z1 = x * sy + z * cy;
    const y2 = y * cp - z1 * sp;
    const z2 = y * sp + z1 * cp;
    const fov = Math.min(w, h) * 1.42;
    const sc = fov / (4.4 + z2);
    return { x: w * 0.5 + x1 * sc, y: h * 0.44 - y2 * sc, s: sc, z: z2 };
  }

  function draw() {
    const w = stage.clientWidth || 360, h = stage.clientHeight || 260;
    const act = ACTIONS[actionSel ? actionSel.value : 'f'] || ACTIONS.f;
    const pow = POWERS[powerSel ? powerSel.value : 'mh'] || POWERS.mh;
    const loadLb = Math.max(0, Math.min(25, Number(loadInp ? loadInp.value : 8) || 0));

    // Normalized bend severity with live fish headshake pulse
    const pulse = loadLb > 0 ? Math.sin(t * 3.8) * 0.045 + Math.sin(t * 7.1) * 0.018 : 0;
    const ratio = Math.min(1.38, (loadLb / pow.stiff) * (1 + pulse));

    if (readout) {
      const pctFlex = Math.round((1 - act.start) * 100);
      readout.textContent = `${pow.name} · ${act.name} (bends top ~${pctFlex}%) · ${loadLb.toFixed(1)} lb pull · Drag to orbit 3D`;
    }

    // Background gradient
    const bg = ctx.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0, '#0c201a');
    bg.addColorStop(0.65, '#133128');
    bg.addColorStop(1, '#091813');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Subtle 3D water reference grid below
    ctx.strokeStyle = 'rgba(214,232,220,0.08)';
    ctx.lineWidth = 1;
    for (let gx = -2.2; gx <= 2.2; gx += 0.55) {
      const a = proj(gx, -1.05, -0.9, w, h);
      const b = proj(gx, -1.05, 0.9, w, h);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }
    for (let gz = -0.9; gz <= 0.91; gz += 0.45) {
      const a = proj(-2.2, -1.05, gz, w, h);
      const b = proj(2.2, -1.05, gz, w, h);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }

    // Unloaded reference dashed line
    const u0 = proj(-1.65, 0.25, 0, w, h);
    const u1 = proj(1.65, 0.72, 0, w, h);
    ctx.save();
    ctx.setLineDash([5, 5]);
    ctx.strokeStyle = 'rgba(240,207,130,0.22)';
    ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(u0.x, u0.y); ctx.lineTo(u1.x, u1.y); ctx.stroke();
    ctx.restore();

    // Compute 3D rod blank centerline (44 segments)
    const N = 44;
    const pts = [];
    let cx = -1.65, cy = 0.25;
    let baseAngle = 0.14; // slight upward hold angle
    const segLen = 3.35 / N;
    for (let i = 0; i <= N; i++) {
      const u = i / N;
      let flex = 0;
      if (u > act.start) {
        const local = (u - act.start) / (1 - act.start);
        flex = Math.pow(local, act.exp) * ratio * 1.42;
      } else {
        flex = Math.pow(u / Math.max(0.05, act.start), 2.2) * ratio * 0.14;
      }
      const ang = baseAngle - flex;
      if (i > 0) {
        cx += Math.cos(ang) * segLen;
        cy += Math.sin(ang) * segLen;
      }
      pts.push({ x: cx, y: cy, z: 0, u, flex });
    }

    // Project rod points
    const ppts = pts.map(p => ({ ...proj(p.x, p.y, p.z, w, h), u: p.u, flex: p.flex }));

    // Draw cork handle + spinning reel
    for (let i = 0; i < 6; i++) {
      const a = ppts[i], b = ppts[i + 1];
      ctx.strokeStyle = i === 3 ? '#2c3d34' : '#c69a63';
      ctx.lineWidth = 11;
      ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }
    const reelPos = proj(pts[4].x + 0.04, pts[4].y - 0.14, 0, w, h);
    ctx.fillStyle = '#d4dde0';
    ctx.strokeStyle = '#1f362d';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(reelPos.x, reelPos.y, Math.max(7, reelPos.s * 0.06), 0, Math.PI * 2); ctx.fill(); ctx.stroke();

    // Draw flexing carbon blank with live stress heatmap
    for (let i = 5; i < N; i++) {
      const a = ppts[i], b = ppts[i + 1];
      const stress = Math.min(1, (b.u > act.start ? ((b.u - act.start) / (1 - act.start)) : 0.1) * Math.min(1.1, ratio));
      const rCol = Math.round(95 + stress * 155);
      const gCol = Math.round(215 - stress * 95);
      const bCol = Math.round(168 - stress * 120);
      ctx.strokeStyle = `rgb(${rCol},${gCol},${bCol})`;
      ctx.lineWidth = Math.max(2.1, 6.2 * (1 - b.u * 0.68));
      ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }

    // Metallic rod guides
    const guideIdx = [11, 17, 23, 29, 34, 39, 44];
    for (const gi of guideIdx) {
      const g = ppts[gi];
      ctx.fillStyle = '#f0cf82';
      ctx.beginPath(); ctx.arc(g.x, g.y + 3, gi === 44 ? 3.2 : 2.3, 0, Math.PI * 2); ctx.fill();
    }

    // Taut catenary fishing line from rod tip to submerged load point
    const tip = pts[N];
    const fishX = tip.x + 0.18 + Math.sin(t * 2.4) * (loadLb > 0 ? 0.08 : 0.01);
    const fishY = -1.02;
    const fishZ = Math.cos(t * 2.1) * (loadLb > 0 ? 0.09 : 0.01);
    ctx.strokeStyle = loadLb > pow.stiff * 1.1 ? '#ff7c5c' : '#7ef2c8';
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    for (let k = 0; k <= 16; k++) {
      const f = k / 16;
      const lx3 = tip.x + (fishX - tip.x) * f;
      const ly3 = tip.y + (fishY - tip.y) * f - Math.sin(f * Math.PI) * (loadLb < 1 ? 0.16 : 0.03);
      const lz3 = tip.z + (fishZ - tip.z) * f;
      const lp = proj(lx3, ly3, lz3, w, h);
      if (k === 0) ctx.moveTo(lp.x, lp.y); else ctx.lineTo(lp.x, lp.y);
    }
    ctx.stroke();

    // Waterline splash ring + tension badge at pull point
    const fp = proj(fishX, fishY, fishZ, w, h);
    ctx.strokeStyle = 'rgba(126,242,200,0.45)';
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.ellipse(fp.x, fp.y, 18 + Math.sin(t * 4) * 3, 5, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.fillStyle = '#f0cf82';
    ctx.font = '700 11px system-ui, sans-serif';
    ctx.fillText(loadLb > pow.stiff * 1.15 ? `${loadLb.toFixed(1)} lb (OVERLOADED!)` : `${loadLb.toFixed(1)} lb pull`, fp.x + 14, fp.y + 4);

    // Flex-start marker label on the blank
    const flexIdx = Math.max(6, Math.min(N - 2, Math.round(act.start * N)));
    const fm = ppts[flexIdx];
    ctx.fillStyle = 'rgba(240,207,130,0.9)';
    ctx.beginPath(); ctx.arc(fm.x, fm.y, 4.5, 0, Math.PI * 2); ctx.fill();
    ctx.font = '600 10.5px system-ui, sans-serif';
    ctx.fillText('Bend starts', fm.x - 24, fm.y - 10);

    t += 0.028;
    requestAnimationFrame(draw);
  }
  requestAnimationFrame(draw);
})();
