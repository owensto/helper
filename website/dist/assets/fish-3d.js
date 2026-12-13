/* Lightweight, zero-dependency 60fps interactive 3D Fish Proportions Visualizer for Castward */
(() => {
  const wrap = document.querySelector('[data-fish-3d]');
  if (!wrap) return;
  const canvas = wrap.querySelector('canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const lenInput = document.querySelector('[data-fw-length]');
  const girthInput = document.querySelector('[data-fw-girth]');
  const unitSel = document.querySelector('[data-fw-unit]');
  const specSel = document.querySelector('[data-fw-species]');
  const readout = wrap.querySelector('[data-fish-3d-readout]');

  let rotY = -0.42;
  let rotX = 0.22;
  let autoSpin = true;
  let dragging = false;
  let lastX = 0, lastY = 0;

  const SPECIES_PALETTE = {
    general: { top: [26, 78, 66], mid: [72, 134, 114], belly: [228, 224, 206], fin: [166, 112, 54], accent: '#d89b44' },
    trout:   { top: [34, 72, 58], mid: [106, 148, 120], belly: [236, 226, 212], fin: [190, 96, 86], accent: '#c9685b' },
    bass:    { top: [36, 68, 42], mid: [86, 124, 72], belly: [232, 232, 212], fin: [78, 104, 62], accent: '#628a4f' },
    walleye: { top: [64, 72, 36], mid: [148, 136, 66], belly: [238, 234, 210], fin: [184, 152, 60], accent: '#c6a23e' },
    pike:    { top: [28, 64, 48], mid: [74, 114, 82], belly: [226, 232, 212], fin: [168, 86, 56], accent: '#b35a38' },
    sunfish: { top: [34, 66, 74], mid: [82, 132, 134], belly: [236, 186, 88], fin: [196, 136, 52], accent: '#d29338' },
  };

  function getParams() {
    const u = unitSel ? unitSel.value : 'in';
    const rawL = Math.max(4, Number(lenInput?.value) || 26);
    const rawG = Math.max(2, Number(girthInput?.value) || 18);
    const lenIn = u === 'cm' ? rawL / 2.54 : rawL;
    const girthIn = u === 'cm' ? rawG / 2.54 : rawG;
    const sp = specSel ? specSel.value : 'general';
    // Realistic aspect ratio: girth / length drives cross-section depth & width
    const ratio = Math.max(0.28, Math.min(0.95, girthIn / Math.max(1, lenIn)));
    return { lenIn, girthIn, rawL, rawG, u, sp, ratio };
  }

  function project(x, y, z, w, h, scale) {
    // Rotate around Y then X
    const cy = Math.cos(rotY), sy = Math.sin(rotY);
    const cx = Math.cos(rotX), sx = Math.sin(rotX);
    const x1 = x * cy + z * sy;
    const z1 = -x * sy + z * cy;
    const y2 = y * cx - z1 * sx;
    const z2 = y * sx + z1 * cx;
    const dist = 5.4;
    const p = dist / (dist + z2);
    return { x: w * 0.5 + x1 * scale * p, y: h * 0.52 + y2 * scale * p, z: z2, p };
  }

  function bodyProfile(t, ratio) {
    // t in [-1..1]: -1 = nose, +1 = tail fork
    const u = (t + 1) * 0.5; // 0..1
    let ry, rz;
    if (u < 0.78) {
      const k = u / 0.78;
      ry = Math.sin(Math.pow(k, 0.72) * Math.PI) * (0.34 + ratio * 0.52);
      rz = ry * 0.44;
    } else {
      // Forked caudal tail flare
      const k = (u - 0.78) / 0.22;
      ry = 0.09 + k * (0.28 + ratio * 0.12);
      rz = 0.035 * (1 - k * 0.7);
    }
    return { ry: Math.max(0.02, ry), rz: Math.max(0.012, rz) };
  }

  function shadeColor(rgb, light) {
    const k = Math.max(0.28, Math.min(1.25, light));
    return `rgb(${Math.round(Math.min(255, rgb[0] * k))},${Math.round(Math.min(255, rgb[1] * k))},${Math.round(Math.min(255, rgb[2] * k))})`;
  }

  function draw() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(300, Math.round(rect.width));
    const h = Math.max(220, Math.round(rect.height));
    if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
      canvas.width = w * dpr;
      canvas.height = h * dpr;
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const { rawL, rawG, u, sp, ratio } = getParams();
    const pal = SPECIES_PALETTE[sp] || SPECIES_PALETTE.general;

    // Deep studio aquatic backdrop
    const bg = ctx.createRadialGradient(w * 0.48, h * 0.42, 20, w * 0.5, h * 0.5, Math.max(w, h) * 0.72);
    bg.addColorStop(0, '#1e4a3d');
    bg.addColorStop(0.65, '#112c24');
    bg.addColorStop(1, '#0a1b16');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Subtle measurement grid floor
    ctx.strokeStyle = 'rgba(224,190,120,0.08)';
    ctx.lineWidth = 1;
    for (let i = -3; i <= 3; i++) {
      const a = project(i * 0.55, 0.72, -1.2, w, h, Math.min(w, h) * 0.46);
      const b = project(i * 0.55, 0.72, 1.2, w, h, Math.min(w, h) * 0.46);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }

    const scale = Math.min(w * 0.34, h * 0.62);
    const lenScale = 1.45;
    const rings = 22;
    const segs = 14;
    const verts = [];

    for (let i = 0; i <= rings; i++) {
      const t = -1 + (2 * i) / rings;
      const x = t * lenScale;
      const { ry, rz } = bodyProfile(t, ratio);
      const ring = [];
      for (let j = 0; j < segs; j++) {
        const ang = (j / segs) * Math.PI * 2;
        const y = -Math.cos(ang) * ry; // -ry = dorsal top, +ry = belly bottom
        const z = Math.sin(ang) * rz;
        ring.push({ x, y, z, ang, t, p: project(x, y, z, w, h, scale) });
      }
      verts.push(ring);
    }

    const quads = [];
    for (let i = 0; i < rings; i++) {
      for (let j = 0; j < segs; j++) {
        const jn = (j + 1) % segs;
        const a = verts[i][j], b = verts[i + 1][j], c = verts[i + 1][jn], d = verts[i][jn];
        const avgZ = (a.p.z + b.p.z + c.p.z + d.p.z) * 0.25;
        const ny = (a.y + b.y + c.y + d.y) * 0.25;
        const nz = (a.z + b.z + c.z + d.z) * 0.25;
        const nLen = Math.hypot(ny, nz) || 1;
        const light = 0.62 + (-ny / nLen) * 0.42 + (nz / nLen) * 0.18;
        const baseRgb = ny < -0.05 ? pal.top : ny > 0.12 ? pal.belly : pal.mid;
        quads.push({ pts: [a.p, b.p, c.p, d.p], z: avgZ, fill: shadeColor(baseRgb, light) });
      }
    }

    // Dorsal fin
    const dPts = [
      project(-0.35, -bodyProfile(-0.24, ratio).ry * 0.94, 0, w, h, scale),
      project(0.05, -bodyProfile(-0.02, ratio).ry - 0.34, 0, w, h, scale),
      project(0.55, -bodyProfile(0.36, ratio).ry - 0.14, 0, w, h, scale),
      project(0.52, -bodyProfile(0.36, ratio).ry * 0.92, 0, w, h, scale),
    ];
    quads.push({ pts: dPts, z: dPts.reduce((s, p) => s + p.z, 0) / 4, fill: shadeColor(pal.fin, 0.95) });

    // Pectoral fins (left & right)
    for (const side of [-1, 1]) {
      const fPts = [
        project(-0.52, 0.12, side * bodyProfile(-0.36, ratio).rz * 0.95, w, h, scale),
        project(-0.24, 0.34, side * (bodyProfile(-0.2, ratio).rz + 0.32), w, h, scale),
        project(0.04, 0.26, side * (bodyProfile(0, ratio).rz + 0.24), w, h, scale),
        project(-0.22, 0.14, side * bodyProfile(-0.18, ratio).rz * 0.9, w, h, scale),
      ];
      quads.push({ pts: fPts, z: fPts.reduce((s, p) => s + p.z, 0) / 4, fill: shadeColor(pal.fin, 0.85) });
    }

    // Painter's algorithm sort (back to front)
    quads.sort((p1, p2) => p2.z - p1.z);
    for (const q of quads) {
      ctx.beginPath();
      ctx.moveTo(q.pts[0].x, q.pts[0].y);
      for (let k = 1; k < q.pts.length; k++) ctx.lineTo(q.pts[k].x, q.pts[k].y);
      ctx.closePath();
      ctx.fillStyle = q.fill;
      ctx.fill();
    }

    // Eyes (both sides)
    for (const side of [-1, 1]) {
      const eyeP = project(-1.05, -0.07, side * (bodyProfile(-0.72, ratio).rz + 0.015), w, h, scale);
      if (eyeP.z < 0.35) {
        ctx.beginPath();
        ctx.arc(eyeP.x, eyeP.y, 4.5 * eyeP.p, 0, Math.PI * 2);
        ctx.fillStyle = '#f2d98b';
        ctx.fill();
        ctx.beginPath();
        ctx.arc(eyeP.x, eyeP.y, 2.4 * eyeP.p, 0, Math.PI * 2);
        ctx.fillStyle = '#0e1915';
        ctx.fill();
      }
    }

    // Glowing 3D Girth measurement ring at widest cross-section (t = -0.15)
    const gProf = bodyProfile(-0.15, ratio);
    ctx.beginPath();
    for (let j = 0; j <= 32; j++) {
      const ang = (j / 32) * Math.PI * 2;
      const gp = project(-0.15 * lenScale, -Math.cos(ang) * (gProf.ry + 0.03), Math.sin(ang) * (gProf.rz + 0.03), w, h, scale);
      if (j === 0) ctx.moveTo(gp.x, gp.y); else ctx.lineTo(gp.x, gp.y);
    }
    ctx.strokeStyle = '#f1c76b';
    ctx.lineWidth = 2.2;
    ctx.setLineDash([5, 4]);
    ctx.stroke();
    ctx.setLineDash([]);

    // Length axis bar underneath fish
    const nose = project(-lenScale, 0.62, 0, w, h, scale);
    const tail = project(lenScale, 0.62, 0, w, h, scale);
    ctx.strokeStyle = 'rgba(135, 224, 198, 0.85)';
    ctx.lineWidth = 1.8;
    ctx.beginPath(); ctx.moveTo(nose.x, nose.y); ctx.lineTo(tail.x, tail.y); ctx.stroke();

    if (readout) {
      readout.textContent = `3D Preview: ${rawL} ${u} length · ${rawG} ${u} girth · Drag to rotate 360°`;
    }
  }

  let raf;
  function tick() {
    if (autoSpin && !dragging) rotY += 0.0055;
    draw();
    raf = requestAnimationFrame(tick);
  }
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced) { autoSpin = false; draw(); } else { tick(); }

  canvas.addEventListener('pointerdown', e => {
    dragging = true; autoSpin = false;
    lastX = e.clientX; lastY = e.clientY;
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener('pointermove', e => {
    if (!dragging) return;
    rotY += (e.clientX - lastX) * 0.012;
    rotX = Math.max(-0.75, Math.min(0.75, rotX + (e.clientY - lastY) * 0.01));
    lastX = e.clientX; lastY = e.clientY;
    if (reduced) draw();
  });
  const stop = () => { dragging = false; };
  canvas.addEventListener('pointerup', stop);
  canvas.addEventListener('pointercancel', stop);

  for (const el of [lenInput, girthInput, unitSel, specSel]) {
    if (el) el.addEventListener('input', () => { if (reduced) draw(); });
    if (el) el.addEventListener('change', () => { if (reduced) draw(); });
  }
  window.addEventListener('resize', () => { if (reduced) draw(); });
})();
