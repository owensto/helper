/* Interactive 3D Step-by-Step Fishing Knot Tier (zero-dependency Canvas 3D) */
(() => {
  const root = document.querySelector('[data-knot-3d]');
  if (!root) return;
  const stage = root.querySelector('[data-knot-3d-stage]');
  const knotSel = root.querySelector('[data-knot-3d-select]');
  const stepInp = root.querySelector('[data-knot-3d-step]');
  const playBtn = root.querySelector('[data-knot-3d-play]');
  const caption = root.querySelector('[data-knot-3d-caption]');
  if (!stage) return;

  const canvas = document.createElement('canvas');
  stage.appendChild(canvas);
  const ctx = canvas.getContext('2d');

  const KNOTS = {
    palomar: {
      name: 'Palomar Knot',
      steps: [
        'Step 1: Double 5 inches of line and pass the loop cleanly through the hook eye.',
        'Step 2: Tie a loose overhand knot with the doubled line, keeping the hook hanging below.',
        'Step 3: Open the end loop and pass it completely over the entire hook or lure.',
        'Step 4: Wet the line, pull standing line + tag end tight against the eye, and trim tag.',
      ],
    },
    clinch: {
      name: 'Improved Clinch Knot',
      steps: [
        'Step 1: Thread tag end through hook eye and pull 6 inches parallel to standing line.',
        'Step 2: Wrap the tag end 5 to 6 clean spiral turns around the standing line.',
        'Step 3: Tuck the tag end through the small tear-drop loop right above the hook eye.',
        'Step 4: Pass tag back through the large loop, wet the coils, and slide tight to the eye.',
      ],
    },
    uni: {
      name: 'Uni Knot',
      steps: [
        'Step 1: Run line through hook eye and lay 6 inches back parallel to the standing line.',
        'Step 2: Fold the tag end back to form an open circle loop along the doubled line.',
        'Step 3: Wrap the tag end 5 to 6 times around both lines inside the loop.',
        'Step 4: Moisten coils, snug the tag gently, then pull standing line to slide down to eye.',
      ],
    },
    doubleuni: {
      name: 'Double Uni (Line-to-Leader)',
      steps: [
        'Step 1: Overlap 6–8 inches of mainline (teal) and leader (gold) pointing opposite ways.',
        'Step 2: Form a Uni loop on the left side and wrap 5–6 turns around both lines.',
        'Step 3: Repeat on the right side with 5–6 turns around both lines and snug each knot.',
        'Step 4: Wet both knots and pull standing lines apart until the two knots lock together.',
      ],
    },
  };

  let yaw = 0.25, pitch = 0.22, drag = false, lx = 0, ly = 0;
  let playing = true, prog = 0.0;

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
    yaw += (e.clientX - lx) * 0.009;
    pitch = Math.max(-0.8, Math.min(0.85, pitch + (e.clientY - ly) * 0.008));
    lx = e.clientX; ly = e.clientY;
  });
  stage.addEventListener('pointerup', () => { drag = false; });
  stage.addEventListener('pointercancel', () => { drag = false; });

  if (playBtn) {
    playBtn.addEventListener('click', () => {
      playing = !playing;
      playBtn.textContent = playing ? 'Pause animation' : 'Play steps';
    });
  }
  if (stepInp) {
    stepInp.addEventListener('input', () => {
      playing = false;
      if (playBtn) playBtn.textContent = 'Play steps';
      prog = Number(stepInp.value) / 100;
    });
  }
  if (knotSel) {
    knotSel.addEventListener('change', () => { prog = 0; if (stepInp) stepInp.value = '0'; });
  }

  function proj(x, y, z, w, h) {
    const cy = Math.cos(yaw), sy = Math.sin(yaw);
    const cp = Math.cos(pitch), sp = Math.sin(pitch);
    const x1 = x * cy - z * sy;
    const z1 = x * sy + z * cy;
    const y2 = y * cp - z1 * sp;
    const z2 = y * sp + z1 * cp;
    const fov = Math.min(w, h) * 1.48;
    const sc = fov / (4.1 + z2);
    return { x: w * 0.5 + x1 * sc, y: h * 0.5 - y2 * sc, s: sc, z: z2 };
  }

  function drawTube(pts, w, h, color, width) {
    if (pts.length < 2) return;
    const pp = pts.map(p => proj(p[0], p[1], p[2], w, h));
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    // Dark outline for 3D depth separation at crossings
    ctx.strokeStyle = 'rgba(7,18,14,0.75)';
    ctx.lineWidth = width + 3.2;
    ctx.beginPath();
    pp.forEach((p, i) => i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y));
    ctx.stroke();
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.beginPath();
    pp.forEach((p, i) => i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y));
    ctx.stroke();
  }

  function drawHook(w, h, offsetX = -1.25) {
    const eye = [];
    for (let i = 0; i <= 24; i++) {
      const a = (i / 24) * Math.PI * 2;
      eye.push([offsetX + Math.cos(a) * 0.16, Math.sin(a) * 0.16, 0]);
    }
    drawTube(eye, w, h, '#cfd9de', 4.2);
    const shank = [
      [offsetX - 0.16, 0, 0],
      [offsetX - 0.72, -0.05, 0],
      [offsetX - 0.92, -0.26, 0],
      [offsetX - 0.78, -0.52, 0],
      [offsetX - 0.48, -0.46, 0],
      [offsetX - 0.42, -0.32, 0],
    ];
    drawTube(shank, w, h, '#b6c4cb', 4.6);
  }

  function buildKnot(kind, p) {
    const cinch = Math.max(0, (p - 0.72) / 0.28);
    const standing = [];
    const tag = [];

    if (kind === 'doubleuni') {
      const gap = 0.65 * (1 - cinch * 0.88);
      for (let i = 0; i <= 24; i++) {
        const u = i / 24;
        standing.push([-1.7 + u * (1.7 + gap + 0.65), 0.05, 0]);
      }
      for (let i = 0; i <= 24; i++) {
        const u = i / 24;
        tag.push([1.7 - u * (1.7 + gap + 0.65), -0.05, 0]);
      }
      // Left & right helical wraps
      const turns = Math.min(5, Math.max(0, (p - 0.2) * 8.5));
      const leftCoils = [], rightCoils = [];
      const steps = Math.max(2, Math.round(turns * 14));
      for (let i = 0; i <= steps; i++) {
        const u = i / Math.max(1, steps);
        const ang = u * turns * Math.PI * 2;
        const rad = 0.14 * (1 - cinch * 0.35);
        leftCoils.push([-gap - 0.55 + u * 0.55, Math.sin(ang) * rad, Math.cos(ang) * rad]);
        if (p > 0.45) {
          rightCoils.push([gap + 0.55 - u * 0.55, Math.sin(ang) * rad, -Math.cos(ang) * rad]);
        }
      }
      return { standing, tag, extras: [[leftCoils, '#5ce6b8'], [rightCoils, '#f0b85b']], hook: false };
    }

    // Hook-attached knots
    const slideX = -1.02 + (1 - cinch) * 0.28;
    for (let i = 0; i <= 20; i++) {
      const u = i / 20;
      standing.push([-1.14 + u * 2.85, 0.04, 0]);
    }

    if (kind === 'palomar') {
      const loopR = 0.42 * (1 - cinch * 0.72);
      const overhand = [];
      const n = 36;
      const frac = Math.min(1, Math.max(0.15, p * 1.35));
      for (let i = 0; i <= Math.round(n * frac); i++) {
        const u = i / n;
        const a = u * Math.PI * 2;
        const x = slideX + 0.35 + Math.cos(a) * loopR;
        const y = Math.sin(a) * loopR * 0.75 + (p > 0.52 ? -0.25 * Math.min(1, (p - 0.52) / 0.25) : 0);
        const z = Math.sin(a * 2) * 0.18 * (1 - cinch * 0.5);
        overhand.push([x, y, z]);
      }
      for (let i = 0; i <= 18; i++) {
        const u = i / 18;
        tag.push([-1.14 + u * 2.2, -0.06, 0.04]);
      }
      return { standing, tag, extras: [[overhand, '#f0b85b']], hook: true };
    }

    // Improved Clinch & Uni helical coils
    const maxTurns = 5.5;
    const turns = Math.min(maxTurns, Math.max(0.2, (p - 0.12) * 9.0));
    const coils = [];
    const n = Math.max(4, Math.round(turns * 14));
    for (let i = 0; i <= n; i++) {
      const u = i / Math.max(1, n);
      const ang = u * turns * Math.PI * 2;
      const rad = (kind === 'uni' ? 0.18 : 0.14) * (1 - cinch * 0.35);
      const x = slideX + u * (0.92 * (1 - cinch * 0.45));
      coils.push([x, Math.sin(ang) * rad, Math.cos(ang) * rad]);
    }
    if (p > 0.55) {
      // Tag tuck back through eye loop
      const tFrac = Math.min(1, (p - 0.55) / 0.25);
      const endX = coils[coils.length - 1][0];
      for (let k = 0; k <= 12; k++) {
        const f = (k / 12) * tFrac;
        tag.push([endX - f * (endX - (slideX - 0.06)), 0.26 * Math.sin(f * Math.PI), 0.16 * Math.sin(f * Math.PI)]);
      }
    }
    return { standing, tag: coils, extras: [[tag, '#ff9854']], hook: true };
  }

  function frame() {
    const w = stage.clientWidth || 360, h = stage.clientHeight || 260;
    const kind = knotSel ? knotSel.value : 'palomar';
    const meta = KNOTS[kind] || KNOTS.palomar;

    if (playing) {
      prog = (prog + 0.0032) % 1.0;
      if (stepInp) stepInp.value = String(Math.round(prog * 100));
      if (!drag) yaw += 0.0022;
    }

    const stepIdx = Math.min(3, Math.floor(prog * 4));
    if (caption) caption.textContent = meta.steps[stepIdx];

    const bg = ctx.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0, '#0d221c');
    bg.addColorStop(1, '#091713');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Subtle workbench grid
    ctx.strokeStyle = 'rgba(214,232,220,0.06)';
    ctx.lineWidth = 1;
    for (let gx = -2; gx <= 2; gx += 0.5) {
      const a = proj(gx, -0.85, -0.8, w, h), b = proj(gx, -0.85, 0.8, w, h);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }

    const g = buildKnot(kind, prog);
    if (g.hook) drawHook(w, h);
    drawTube(g.standing, w, h, '#5ce6b8', 4.4);
    drawTube(g.tag, w, h, '#f0b85b', 3.8);
    for (const [pts, col] of g.extras) {
      if (pts.length > 1) drawTube(pts, w, h, col, 3.6);
    }

    // Legend pill
    ctx.fillStyle = 'rgba(255,255,255,0.75)';
    ctx.font = '600 11px system-ui, sans-serif';
    ctx.fillText('● Standing line (teal)   ● Tag end (amber)   ·   Drag to rotate 360°', 14, h - 12);

    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
