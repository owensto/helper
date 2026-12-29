(function () {
  var root = document.querySelector('[data-tide-moon-predictor]');
  var cfgEl = document.getElementById('tmbp-config');
  if (!root || !cfgEl) return;

  var CFG;
  try {
    CFG = JSON.parse(cfgEl.textContent);
  } catch (e) {
    return;
  }

  var SHARE_URL = CFG.shareUrl || 'https://castward.app/tools/tide-moon-bite-predictor/';
  var moonSel = document.getElementById('tmbp-moon');
  var tideSel = document.getElementById('tmbp-tide');
  var pressSel = document.getElementById('tmbp-pressure');
  var tempRange = document.getElementById('tmbp-temp');
  var tempReadout = document.getElementById('tmbp-temp-readout');
  var waterSel = document.getElementById('tmbp-water');

  var scoreEl = root.querySelector('[data-tmbp-score]');
  var gradeEl = root.querySelector('[data-tmbp-grade]');
  var verdictEl = root.querySelector('[data-tmbp-verdict]');
  var quipEl = root.querySelector('[data-tmbp-quip]');
  var meterEl = root.querySelector('[data-tmbp-meter]');
  var physicsEl = root.querySelector('[data-tmbp-physics]');
  var playbookEl = root.querySelector('[data-tmbp-playbook]');
  var embedTipEl = root.querySelector('[data-tmbp-embed-tip]');
  var statusEl = root.querySelector('[data-tmbp-status]');
  var canvas = document.getElementById('tmbp-card-canvas');
  var dlBtn = root.querySelector('[data-tmbp-download]');
  var copyBtn = root.querySelector('[data-tmbp-copy]');
  var nativeShareBtn = root.querySelector('[data-tmbp-native-share]');
  var presetBtns = root.querySelectorAll('[data-tmbp-preset]');

  if (nativeShareBtn && typeof navigator.share === 'function') {
    nativeShareBtn.hidden = false;
  }

  function esc(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function fToC(f) {
    return ((f - 32) * 5) / 9;
  }

  function tempPhysics(tempF, isFresh) {
    var maxPts = isFresh ? 26 : 20;
    var pts;
    var why;
    if (isFresh) {
      if (tempF >= 63 && tempF <= 77) {
        pts = 26;
        why = 'Prime warm-water metabolic zone (63–77°F): digestion runs fast, oxygen stays solid, and bass actively patrol points and shallow flats.';
      } else if (tempF >= 55 && tempF < 63) {
        pts = Math.round(13 + ((tempF - 55) * 13) / 8);
        why = 'Cool-water transition (55–62°F): metabolism is waking up—fish eat solidly during midday warming or pre-front drops, preferring moderate retrieves.';
      } else if (tempF < 55) {
        pts = Math.round(4 + ((tempF - 45) * 9) / 10);
        why = 'Cold-water sluggish zone (<55°F): ectothermic metabolism drops sharply; bass conserve calories and favor slow vertical or tight bottom-contact lures.';
      } else if (tempF <= 82) {
        pts = Math.round(26 - (tempF - 77) * 2.0);
        why = 'Warm summer water (78–82°F): surface dissolved oxygen starts tightening; gamefish feed sharply at dawn/dusk or slide to shaded ledges and current.';
      } else {
        pts = Math.round(16 - (tempF - 82) * 2.5);
        why = 'Hot summer stress (>82°F): low shallow oxygen compresses fish into deeper thermoclines, spring vents, or heavily shaded main-lake drops.';
      }
    } else {
      if (tempF >= 62 && tempF <= 76) {
        pts = 20;
        why = 'Optimal coastal metabolic window (62–76°F): high prey activity and rapid predator digestion keep redfish, trout, snook, and stripers chasing moving water.';
      } else if (tempF >= 55 && tempF < 62) {
        pts = Math.round(10 + ((tempF - 55) * 10) / 7);
        why = 'Cool transitional surf/estuary (55–61°F): fish conserve effort on dark mud bottoms and warming afternoon incoming tides—slow down retrieve cadence.';
      } else if (tempF < 55) {
        pts = Math.round(3 + ((tempF - 45) * 7) / 10);
        why = 'Cold coastal slowdown (<55°F): sluggish cold-blooded metabolism limits long chases; concentrate on deeper channel edges and slow bottom drags.';
      } else if (tempF <= 81) {
        pts = Math.round(20 - (tempF - 76) * 1.6);
        why = 'Warm coastal water (77–81°F): shallow flats lose oxygen fast by midday; prioritize cooler incoming ocean water, deep pilings, and oxygenated inlet rips.';
      } else {
        pts = Math.round(12 - (tempF - 81) * 1.75);
        why = 'Overheated shallows (>81°F): warm-water oxygen drop pushes predators off skinny midday flats into deeper inlet channels, shaded docks, and surf troughs.';
      }
    }
    return { pts: Math.max(0, Math.min(maxPts, pts)), max: maxPts, why: why };
  }

  function scoreToGrade(score) {
    if (score >= 95) return 'A+';
    if (score >= 90) return 'A';
    if (score >= 85) return 'A-';
    if (score >= 80) return 'B+';
    if (score >= 75) return 'B';
    if (score >= 68) return 'B-';
    if (score >= 60) return 'C+';
    if (score >= 55) return 'C';
    if (score >= 45) return 'C-';
    if (score >= 35) return 'D';
    return 'F';
  }

  function getVerdict(score) {
    var list = CFG.verdicts || [];
    for (var i = 0; i < list.length; i++) {
      if (score >= list[i].min && score <= list[i].max) return list[i];
    }
    return list[list.length - 1];
  }

  function compute(state) {
    var moon = CFG.moons[state.moon] || CFG.moons.transition;
    var tide = CFG.tides[state.tide] || CFG.tides.outgoing_prime;
    var press = CFG.pressures[state.pressure] || CFG.pressures.steady;
    var water = CFG.waters[state.water] || CFG.waters.inshore_dock;
    var isFresh = Boolean(water.isFresh);
    var tempF = Math.max(45, Math.min(85, parseInt(state.tempF, 10) || 68));
    var tempC = fToC(tempF);

    var moonMax = isFresh ? 18 : 22;
    var tideMax = isFresh ? 26 : 34;
    var pressMax = isFresh ? 28 : 24;

    var moonPts = isFresh ? moon.freshPts : moon.saltPts;
    var tidePts = isFresh ? tide.freshPts : tide.saltPts;
    var pressPts = isFresh ? press.freshPts : press.saltPts;
    var tempObj = tempPhysics(tempF, isFresh);

    var synergy = 0;
    var synergyNote = '';
    if (state.water === 'jetty_inlet' && (state.tide === 'outgoing_prime' || state.tide === 'mid_peak') && (state.moon === 'new_moon' || state.moon === 'full_moon')) {
      synergy = 2;
      synergyNote = 'Spring-tide jetty seam bonus (+2): fast outflow stacks bait cleanly along inlet rips.';
    } else if (state.water === 'inshore_dock' && state.tide === 'incoming_flood' && (state.moon === 'new_moon' || state.moon === 'full_moon')) {
      synergy = 2;
      synergyNote = 'Flooding spring piling bonus (+2): extra tidal height pushes shrimp tight under shaded docks.';
    } else if (state.water === 'freshwater_bass' && state.pressure === 'falling_fast' && tempF >= 60 && tempF <= 78) {
      synergy = 2;
      synergyNote = 'Pre-front bass lake bonus (+2): falling barometer + active water temp supercharge windblown points.';
    } else if (state.water === 'surf_beach' && state.tide === 'dead_slack') {
      synergy = -2;
      synergyNote = 'Slack surf trough penalty (-2): zero lateral sweep pauses sand-flea and mullet movement.';
    }

    var rawScore = moonPts + tidePts + pressPts + tempObj.pts + synergy;
    var score = Math.max(0, Math.min(100, Math.round(rawScore)));
    var grade = scoreToGrade(score);
    var verdict = getVerdict(score);

    var retrieve;
    if (score >= 88) {
      retrieve = 'Fast & Aggressive (Reaction Burn)';
    } else if (score >= 75) {
      retrieve = 'Steady Moderate Sweep w/ Occasional Twitch';
    } else if (score >= 55) {
      retrieve = 'Controlled Cadence — Pause 3–5 Seconds Between Twitches';
    } else if (score >= 35) {
      retrieve = 'Slow Bottom Contact — Drag & Dead-Stick 5–8 Seconds';
    } else {
      retrieve = 'Ultra-Slow Finesse Creep (Barely Move the Bait)';
    }

    var depthZone;
    if (state.pressure === 'rising_rapid' || tempF < 54 || tempF > 81) {
      depthZone = isFresh
        ? 'Deep Breaklines & Shaded Structure (12–24 ft)'
        : 'Channel Edges, Deep Piling Bases & Trough Bowls (8–18 ft)';
    } else if (score >= 75 && state.tide !== 'dead_slack') {
      depthZone = isFresh
        ? 'Shallow-to-Mid Ambush Points & Grass Edges (2–9 ft)'
        : 'Active Upper-Column Seams, Flats & Rip Edges (2–8 ft)';
    } else {
      depthZone = isFresh
        ? 'Mid-Depth Transitions & Secondary Ledges (6–14 ft)'
        : 'Mid-Column Eddies & Trough Drops (5–12 ft)';
    }

    var structure = (water.structure && water.structure[state.tide]) || 'Primary current edges and depth breaks';
    var lures = (water.lures && water.lures[verdict.tier]) || ['Paddle-Tail Jig', 'Suspending Twitchbait'];

    return {
      state: { moon: state.moon, tide: state.tide, pressure: state.pressure, tempF: tempF, water: state.water },
      tempC: tempC,
      score: score,
      grade: grade,
      verdict: verdict,
      moon: moon,
      tide: tide,
      press: press,
      water: water,
      synergy: synergy,
      synergyNote: synergyNote,
      breakdown: [
        {
          id: 'current',
          label: isFresh ? 'Current / Wind-Driven Flow' : 'Tide & Current Velocity',
          short: 'CURRENT',
          pts: tidePts,
          max: tideMax,
          why: isFresh ? tide.freshWhy : tide.saltWhy,
        },
        {
          id: 'pressure',
          label: 'Barometric Pressure & Swim Bladder',
          short: 'BAROMETER',
          pts: pressPts,
          max: pressMax,
          why: press.why,
        },
        {
          id: 'moon',
          label: isFresh ? 'Lunar Phase & Night Illumination' : 'Moon Phase (Spring vs. Neap Pull)',
          short: 'MOON PULL',
          pts: moonPts,
          max: moonMax,
          why: isFresh ? moon.freshWhy : moon.saltWhy,
        },
        {
          id: 'temp',
          label: 'Water Temp Metabolism (' + tempF + '°F / ' + tempC.toFixed(1) + '°C)',
          short: 'WATER TEMP',
          pts: tempObj.pts,
          max: tempObj.max,
          why: tempObj.why,
        },
      ],
      playbook: {
        retrieve: retrieve,
        depth: depthZone,
        structure: structure,
        lures: lures,
      },
    };
  }

  function roundRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }

  function wrapLines(ctx, text, maxWidth, maxLines) {
    var words = String(text).split(/\s+/);
    var lines = [];
    var line = '';
    for (var i = 0; i < words.length; i++) {
      var test = line ? line + ' ' + words[i] : words[i];
      if (ctx.measureText(test).width > maxWidth && line) {
        lines.push(line);
        line = words[i];
        if (lines.length === maxLines - 1) break;
      } else {
        line = test;
      }
    }
    if (line && lines.length < maxLines) lines.push(line);
    return lines;
  }

  function drawBiteCard(result) {
    if (!canvas) return;
    var ctx = canvas.getContext('2d');
    if (!ctx) return;

    var W = 1200;
    var H = 630;
    canvas.width = W;
    canvas.height = H;

    // Ocean-navy deep gradient backdrop
    var bg = ctx.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, '#051422');
    bg.addColorStop(0.55, '#0B253A');
    bg.addColorStop(1, '#0F3642');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Subtle tidal sine waves in background
    ctx.save();
    for (var wv = 0; wv < 4; wv++) {
      ctx.beginPath();
      ctx.strokeStyle = wv % 2 === 0 ? 'rgba(16, 185, 129, 0.14)' : 'rgba(251, 191, 36, 0.10)';
      ctx.lineWidth = 2;
      var baseY = 420 + wv * 34;
      for (var x = 0; x <= W; x += 24) {
        var y = baseY + Math.sin(x * 0.01 + wv * 1.1) * (14 + wv * 3);
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
    ctx.restore();

    // Outer frame border
    ctx.strokeStyle = 'rgba(247, 245, 239, 0.16)';
    ctx.lineWidth = 2;
    roundRect(ctx, 22, 22, W - 44, H - 44, 22);
    ctx.stroke();

    // Header bar: Castward emerald mark + URL pill
    ctx.fillStyle = '#10B981';
    roundRect(ctx, 54, 48, 28, 28, 14);
    ctx.fill();
    ctx.fillStyle = '#051422';
    ctx.beginPath();
    ctx.arc(68, 62, 6, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#F7F5EF';
    ctx.font = '800 22px "Plus Jakarta Sans", system-ui, -apple-system, sans-serif';
    ctx.fillText('CASTWARD', 96, 70);
    ctx.fillStyle = '#94A3B8';
    ctx.font = '600 17px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText('·  TIDE, MOON & CURRENT BITE PREDICTOR', 236, 70);

    ctx.fillStyle = 'rgba(255, 255, 255, 0.08)';
    roundRect(ctx, 738, 42, 408, 40, 20);
    ctx.fill();
    ctx.fillStyle = '#E2E8F0';
    ctx.font = '600 14px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText('castward.app/tools/tide-moon-bite-predictor/', 758, 67);

    // Left hero score & funny verdict
    ctx.fillStyle = '#FBBF24';
    ctx.font = '700 16px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText('REAL-PHYSICS BITE-WINDOW SCORE', 54, 134);

    ctx.fillStyle = '#FFFEF9';
    ctx.font = '800 124px "JetBrains Mono", ui-monospace, monospace';
    var scoreStr = String(result.score);
    ctx.fillText(scoreStr, 50, 252);
    var scoreW = ctx.measureText(scoreStr).width;

    ctx.fillStyle = '#94A3B8';
    ctx.font = '700 40px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText('/100', 58 + scoreW, 248);

    // Grade pill next to score
    var gradeX = 58 + scoreW + 124;
    ctx.fillStyle = result.verdict.accent || '#10B981';
    roundRect(ctx, gradeX, 156, 128, 92, 18);
    ctx.fill();
    ctx.fillStyle = result.verdict.pillText || '#062019';
    ctx.textAlign = 'center';
    ctx.font = '700 14px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText('GRADE', gradeX + 64, 182);
    ctx.font = '800 48px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText(result.grade, gradeX + 64, 234);
    ctx.textAlign = 'left';

    // Verdict headline
    ctx.fillStyle = '#FFFEF9';
    ctx.font = '800 34px "Fraunces", Georgia, serif';
    var vLines = wrapLines(ctx, '“' + result.verdict.headline + '”', 640, 2);
    for (var vi = 0; vi < vLines.length; vi++) {
      ctx.fillText(vLines[vi], 54, 310 + vi * 42);
    }

    // Condition chips line
    var condY = vLines.length > 1 ? 390 : 356;
    ctx.fillStyle = '#5EEAD4';
    ctx.font = '700 17px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText(
      result.moon.short.toUpperCase() + '  ·  ' +
      result.tide.short.toUpperCase() + '  ·  ' +
      result.state.tempF + '°F (' + result.tempC.toFixed(1) + '°C)',
      54,
      condY
    );
    ctx.fillStyle = '#CBD5E1';
    ctx.font = '600 17px "Plus Jakarta Sans", system-ui, sans-serif';
    ctx.fillText(result.press.label + '  ·  ' + result.water.label, 54, condY + 30);

    // Right panel: 4 Physics Bars + Moon Glyph
    var rpX = 738;
    var rpY = 110;
    var rpW = 408;
    var rpH = 336;
    ctx.fillStyle = 'rgba(255, 255, 255, 0.06)';
    roundRect(ctx, rpX, rpY, rpW, rpH, 18);
    ctx.fill();
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.14)';
    ctx.lineWidth = 1.5;
    roundRect(ctx, rpX, rpY, rpW, rpH, 18);
    ctx.stroke();

    // Moon phase visual icon in top-right of panel
    ctx.save();
    ctx.translate(rpX + rpW - 42, rpY + 38);
    ctx.beginPath();
    ctx.arc(0, 0, 18, 0, Math.PI * 2);
    ctx.fillStyle = result.state.moon === 'new_moon' ? '#1E293B' : '#FBBF24';
    ctx.fill();
    ctx.strokeStyle = '#FBBF24';
    ctx.lineWidth = 2;
    ctx.stroke();
    if (result.state.moon === 'quarter_neap') {
      ctx.beginPath();
      ctx.arc(0, 0, 17, -Math.PI / 2, Math.PI / 2, true);
      ctx.fillStyle = '#0B253A';
      ctx.fill();
    } else if (result.state.moon === 'transition') {
      ctx.beginPath();
      ctx.arc(7, 0, 15, 0, Math.PI * 2);
      ctx.fillStyle = '#0B253A';
      ctx.fill();
    }
    ctx.restore();

    ctx.fillStyle = '#FBBF24';
    ctx.font = '700 15px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText('FEEDING PHYSICS BREAKDOWN', rpX + 24, rpY + 42);

    for (var bi = 0; bi < result.breakdown.length; bi++) {
      var item = result.breakdown[bi];
      var by = rpY + 84 + bi * 62;
      var pct = item.max > 0 ? item.pts / item.max : 0;

      ctx.fillStyle = '#E2E8F0';
      ctx.font = '700 15px "JetBrains Mono", ui-monospace, monospace';
      ctx.fillText(item.short, rpX + 24, by);

      ctx.fillStyle = '#5EEAD4';
      ctx.textAlign = 'right';
      ctx.fillText(item.pts + '/' + item.max + ' pts', rpX + rpW - 24, by);
      ctx.textAlign = 'left';

      ctx.fillStyle = 'rgba(255, 255, 255, 0.14)';
      roundRect(ctx, rpX + 24, by + 12, rpW - 48, 14, 7);
      ctx.fill();

      ctx.fillStyle = pct >= 0.75 ? '#10B981' : pct >= 0.45 ? '#FBBF24' : '#F87171';
      roundRect(ctx, rpX + 24, by + 12, Math.max(12, (rpW - 48) * pct), 14, 7);
      ctx.fill();
    }

    // Bottom Playbook Strip
    var stripY = 470;
    ctx.fillStyle = 'rgba(15, 118, 110, 0.24)';
    roundRect(ctx, 54, stripY, W - 108, 86, 14);
    ctx.fill();
    ctx.strokeStyle = 'rgba(16, 185, 129, 0.48)';
    ctx.lineWidth = 1.5;
    roundRect(ctx, 54, stripY, W - 108, 86, 14);
    ctx.stroke();

    ctx.fillStyle = '#FBBF24';
    ctx.font = '700 14px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText('TACTICAL PLAYBOOK  ·  ' + result.playbook.retrieve.toUpperCase(), 76, stripY + 28);

    ctx.fillStyle = '#FFFEF9';
    ctx.font = '700 18px "Plus Jakarta Sans", system-ui, sans-serif';
    var lureLine = 'Top Lures: ' + result.playbook.lures[0] + '  +  ' + result.playbook.lures[1];
    ctx.fillText(lureLine.length > 94 ? lureLine.slice(0, 91) + '…' : lureLine, 76, stripY + 54);

    ctx.fillStyle = '#CBD5E1';
    ctx.font = '500 15px "Plus Jakarta Sans", system-ui, sans-serif';
    var structLine = 'Target Structure: ' + result.playbook.structure;
    ctx.fillText(structLine.length > 106 ? structLine.slice(0, 103) + '…' : structLine, 76, stripY + 76);

    // Footer attribution
    ctx.fillStyle = '#94A3B8';
    ctx.font = '600 15px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText('NOAA TIDES & BAROMETER PHYSICS  ·  castward.app/tools/tide-moon-bite-predictor/', 54, 588);
  }

  function buildShareText(result) {
    return (
      'Castward Bite Forecast: ' + result.score + '/100 (Grade ' + result.grade + ') — "' + result.verdict.headline + '"\n' +
      'Conditions: ' + result.moon.short + ' · ' + result.tide.short + ' · ' + result.press.short + ' · ' +
      result.state.tempF + '°F (' + result.tempC.toFixed(1) + '°C) · ' + result.water.short + '\n' +
      'Playbook: ' + result.playbook.retrieve + ' on ' + result.playbook.structure +
      ' | Lures: ' + result.playbook.lures[0] + ' / ' + result.playbook.lures[1] + '\n' +
      'Score your water: ' + SHARE_URL
    );
  }

  function copyText(text, onDone) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(onDone).catch(function () {
        fallbackCopy(text, onDone);
      });
    } else {
      fallbackCopy(text, onDone);
    }
  }

  function fallbackCopy(text, onDone) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand('copy');
    } catch (e) {}
    document.body.removeChild(ta);
    onDone();
  }

  var lastResult = null;

  function readState() {
    return {
      moon: moonSel ? moonSel.value : CFG.defaults.moon,
      tide: tideSel ? tideSel.value : CFG.defaults.tide,
      pressure: pressSel ? pressSel.value : CFG.defaults.pressure,
      tempF: tempRange ? parseInt(tempRange.value, 10) : CFG.defaults.tempF,
      water: waterSel ? waterSel.value : CFG.defaults.water,
    };
  }

  function syncPresetHighlight(state) {
    for (var i = 0; i < presetBtns.length; i++) {
      var pid = presetBtns[i].getAttribute('data-tmbp-preset');
      var match = false;
      for (var j = 0; j < CFG.presets.length; j++) {
        var p = CFG.presets[j];
        if (
          p.id === pid &&
          p.moon === state.moon &&
          p.tide === state.tide &&
          p.pressure === state.pressure &&
          p.tempF === state.tempF &&
          p.water === state.water
        ) {
          match = true;
          break;
        }
      }
      presetBtns[i].classList.toggle('is-active', match);
      presetBtns[i].setAttribute('aria-pressed', String(match));
    }
  }

  function render() {
    var state = readState();
    var res = compute(state);
    lastResult = res;

    if (tempReadout) {
      tempReadout.textContent = res.state.tempF + '°F (' + res.tempC.toFixed(1) + '°C)';
    }
    if (scoreEl) scoreEl.textContent = String(res.score);
    if (gradeEl) {
      gradeEl.textContent = res.grade;
      gradeEl.style.background = res.verdict.accent;
      gradeEl.style.color = res.verdict.pillText;
    }
    if (verdictEl) verdictEl.textContent = res.verdict.headline;
    if (quipEl) quipEl.textContent = res.verdict.quip;
    if (meterEl) meterEl.style.width = Math.max(4, res.score) + '%';

    if (physicsEl) {
      var html = res.breakdown.map(function (b) {
        var pct = b.max > 0 ? Math.round((b.pts / b.max) * 100) : 0;
        var barColor = pct >= 75 ? '#0f766e' : pct >= 45 ? '#d97706' : '#b91c1c';
        return (
          '<article class="tmbp-phys-item">' +
          '<div class="tmbp-phys-head">' +
          '<span class="tmbp-phys-name">' + esc(b.label) + '</span>' +
          '<span class="tmbp-phys-pts">' + b.pts + ' / ' + b.max + ' pts</span>' +
          '</div>' +
          '<div class="tmbp-phys-bar" aria-hidden="true"><div class="tmbp-phys-bar-fill" style="width:' + pct + '%;background:' + barColor + '"></div></div>' +
          '<p class="tmbp-phys-why">' + esc(b.why) + '</p>' +
          '</article>'
        );
      }).join('');
      if (res.synergyNote) {
        html += '<p class="small" style="margin:.2rem 0 0;color:#0f766e;font-weight:700">' + esc(res.synergyNote) + '</p>';
      }
      physicsEl.innerHTML = html;
    }

    if (playbookEl) {
      playbookEl.innerHTML =
        '<div class="tmbp-play-row"><span>Retrieve Cadence</span><strong>' + esc(res.playbook.retrieve) + '</strong><p>Matched to current flow, swim-bladder pressure comfort, and water-temp strike speed.</p></div>' +
        '<div class="tmbp-play-row"><span>Target Structure</span><strong>' + esc(res.playbook.structure) + '</strong><p>Focus casts on edges where ambush predators hold without burning calories.</p></div>' +
        '<div class="tmbp-play-row"><span>Target Depth Zone</span><strong>' + esc(res.playbook.depth) + '</strong><p>Adjusted for barometric UV penetration and thermal/oxygen comfort.</p></div>' +
        '<div class="tmbp-play-row"><span>Top 2 Lure Profiles</span><strong>1. ' + esc(res.playbook.lures[0]) + '<br>2. ' + esc(res.playbook.lures[1]) + '</strong><p>Rig with 25%–30% strike drag and fresh leader knots before the peak window opens.</p></div>';
    }

    if (embedTipEl) {
      embedTipEl.innerHTML =
        '<strong>Top Play:</strong> ' + esc(res.playbook.retrieve) +
        ' · <strong>Lure:</strong> ' + esc(res.playbook.lures[0]) +
        ' · <strong>Target:</strong> ' + esc(res.playbook.structure);
    }

    syncPresetHighlight(res.state);
    drawBiteCard(res);
  }

  for (var i = 0; i < presetBtns.length; i++) {
    presetBtns[i].addEventListener('click', function (ev) {
      var pid = ev.currentTarget.getAttribute('data-tmbp-preset');
      for (var j = 0; j < CFG.presets.length; j++) {
        var p = CFG.presets[j];
        if (p.id === pid) {
          if (moonSel) moonSel.value = p.moon;
          if (tideSel) tideSel.value = p.tide;
          if (pressSel) pressSel.value = p.pressure;
          if (tempRange) tempRange.value = String(p.tempF);
          if (waterSel) waterSel.value = p.water;
          render();
          if (statusEl) {
            statusEl.textContent = 'Loaded preset "' + p.label + '" — ' + lastResult.score + '/100 (Grade ' + lastResult.grade + '): ' + lastResult.verdict.headline + '.';
          }
          break;
        }
      }
    });
  }

  [moonSel, tideSel, pressSel, waterSel].forEach(function (el) {
    if (el) el.addEventListener('change', render);
  });
  if (tempRange) {
    tempRange.addEventListener('input', render);
    tempRange.addEventListener('change', render);
  }

  if (dlBtn) {
    dlBtn.addEventListener('click', function () {
      if (!canvas || !lastResult) return;
      drawBiteCard(lastResult);
      var gradeSlug = lastResult.grade.toLowerCase().replace('+', 'plus').replace('-', 'minus');
      var filename = 'castward-bite-predictor-' + lastResult.score + '-' + gradeSlug + '.png';
      var a = document.createElement('a');
      a.download = filename;
      a.href = canvas.toDataURL('image/png');
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      if (statusEl) {
        statusEl.textContent = 'Downloaded 1200×630 PNG Bite Card (' + filename + ') — drop it into your fishing group chat, Discord, or r/Fishing!';
      }
    });
  }

  if (copyBtn) {
    copyBtn.addEventListener('click', function () {
      if (!lastResult) return;
      var text = buildShareText(lastResult);
      copyText(text, function () {
        copyBtn.textContent = 'Copied Group-Chat Verdict ✓';
        if (statusEl) {
          statusEl.textContent = 'Copied verdict to clipboard! Paste it into your fishing group chat, Reddit r/Fishing, or YouTube Shorts comments.';
        }
        window.setTimeout(function () {
          copyBtn.textContent = 'Copy Fishing Group-Chat / Reddit Verdict';
        }, 2500);
      });
    });
  }

  if (nativeShareBtn && typeof navigator.share === 'function') {
    nativeShareBtn.addEventListener('click', function () {
      if (!lastResult) return;
      navigator.share({
        title: 'Castward Bite Forecast: ' + lastResult.score + '/100 (' + lastResult.grade + ') — ' + lastResult.verdict.headline,
        text: buildShareText(lastResult),
        url: SHARE_URL,
      }).catch(function () {});
    });
  }

  render();

  // 1-click dofollow embed widget mode switcher & copy button
  var embedCodeEl = document.getElementById('tmbp-embed-snippet');
  var embedCopyBtn = document.querySelector('[data-tmbp-embed-copy]');
  var embedStatusEl = document.querySelector('[data-tmbp-embed-status]');
  var embedModeBtns = document.querySelectorAll('[data-tmbp-embed-mode]');
  var EMBED_SNIPPETS = {
    compact:
      '<iframe src="https://castward.app/tools/tide-moon-bite-predictor/embed/" width="100%" height="540" ' +
      'style="border:1px solid #d7dccb;border-radius:14px;max-width:760px;" loading="lazy" ' +
      'title="Castward Tide, Moon & Current Bite Predictor Widget"></iframe>' +
      '<p style="font-size:12px;margin-top:6px;">Powered by ' +
      '<a href="https://castward.app/tools/tide-moon-bite-predictor/">Free Tide &amp; Moon Bite Predictor — Castward</a></p>',
    full:
      '<iframe src="https://castward.app/tools/tide-moon-bite-predictor/" width="100%" height="760" ' +
      'style="border:1px solid #d7dccb;border-radius:14px;" loading="lazy" ' +
      'title="Tide, Moon & Current Bite Predictor — Castward"></iframe>' +
      '<p style="font-size:12px;margin-top:6px;">Powered by ' +
      '<a href="https://castward.app/tools/tide-moon-bite-predictor/">Free Tide &amp; Moon Bite Predictor — Castward</a></p>',
  };

  for (var em = 0; em < embedModeBtns.length; em++) {
    embedModeBtns[em].addEventListener('click', function (ev) {
      var mode = ev.currentTarget.getAttribute('data-tmbp-embed-mode') || 'compact';
      for (var k = 0; k < embedModeBtns.length; k++) {
        var active = embedModeBtns[k].getAttribute('data-tmbp-embed-mode') === mode;
        embedModeBtns[k].classList.toggle('is-active', active);
        embedModeBtns[k].setAttribute('aria-pressed', String(active));
      }
      if (embedCodeEl && EMBED_SNIPPETS[mode]) {
        embedCodeEl.textContent = EMBED_SNIPPETS[mode];
      }
      if (embedStatusEl) {
        embedStatusEl.textContent = mode === 'compact'
          ? 'Switched to Compact Bite Widget (540px iframe).'
          : 'Switched to Full Predictor + Bite Card (760px iframe).';
      }
    });
  }

  if (embedCopyBtn && embedCodeEl) {
    embedCopyBtn.addEventListener('click', function () {
      var snippet = embedCodeEl.textContent || '';
      copyText(snippet, function () {
        embedCopyBtn.textContent = 'Copied Embed HTML ✓';
        if (embedStatusEl) {
          embedStatusEl.textContent = 'Embed HTML copied! Paste into WordPress Custom HTML, Webflow, Ghost, or any club webpage.';
        }
        window.setTimeout(function () {
          embedCopyBtn.textContent = 'Copy Embed HTML';
        }, 2500);
      });
    });
  }
})();
