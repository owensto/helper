(function () {
  var root = document.querySelector('[data-angler-iq-quiz]');
  var dataEl = document.getElementById('aiq-data');
  if (!root || !dataEl) return;

  var DATA;
  try {
    DATA = JSON.parse(dataEl.textContent);
  } catch (e) {
    return;
  }

  var QUESTIONS = DATA.questions || [];
  var RANKS = DATA.ranks || [];
  var SHARE_URL = DATA.shareUrl || 'https://castward.app/tools/angler-iq-quiz/';
  if (!QUESTIONS.length) return;

  var stage = root.querySelector('[data-aiq-stage]');
  var progText = root.querySelector('[data-aiq-progress-text]');
  var progFill = root.querySelector('[data-aiq-progress-fill]');
  var timerEl = root.querySelector('[data-aiq-timer]');
  var streakEl = root.querySelector('[data-aiq-streak]');

  var current = 0;
  var answers = [];
  var locked = false;
  var startedAt = null;
  var finishedSeconds = 0;
  var timerHandle = null;

  function esc(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function formatTime(sec) {
    var s = Math.max(0, Math.floor(sec));
    var m = Math.floor(s / 60);
    var rem = s % 60;
    return (m < 10 ? '0' : '') + m + ':' + (rem < 10 ? '0' : '') + rem;
  }

  function startTimer() {
    if (startedAt !== null) return;
    startedAt = Date.now();
    timerHandle = window.setInterval(function () {
      if (timerEl && startedAt !== null) {
        timerEl.textContent = formatTime((Date.now() - startedAt) / 1000);
      }
    }, 500);
  }

  function stopTimer() {
    if (timerHandle) {
      window.clearInterval(timerHandle);
      timerHandle = null;
    }
    if (startedAt !== null) {
      finishedSeconds = Math.max(1, Math.round((Date.now() - startedAt) / 1000));
      if (timerEl) timerEl.textContent = formatTime(finishedSeconds);
    }
  }

  function getRank(score) {
    for (var i = 0; i < RANKS.length; i++) {
      if (score >= RANKS[i].min && score <= RANKS[i].max) return RANKS[i];
    }
    return RANKS[0] || { name: 'Bank Beginner', color: '#475569', summary: '' };
  }

  function getVerdict(score) {
    if (score >= 87) return { label: 'LANDED — 10.4 LB TROPHY IN THE NET', short: 'LANDED THE 10-LB BASS', tone: 'win' };
    if (score >= 71) return { label: 'LANDED — CLEAN BOAT-SIDE NET JOB', short: 'LANDED THE 10-LB BASS', tone: 'win' };
    if (score >= 43) return { label: 'HEARTBREAKER — THREW THE HOOK AT THE BOAT', short: 'HOOK THROWN AT THE BOAT', tone: 'close' };
    return { label: 'SNAPPED OFF — PHYSICS CLAIMED YOUR LURE', short: 'LINE SNAPPED MID-FIGHT', tone: 'loss' };
  }

  function updateHud() {
    var total = QUESTIONS.length;
    var doneCount = answers.length;
    var pct = Math.round((Math.min(doneCount, total) / total) * 100);
    if (progText) {
      progText.textContent = current < total ? 'Question ' + (current + 1) + ' of ' + total : 'Completed ' + total + ' of ' + total;
    }
    if (progFill) {
      progFill.style.width = (current < total ? Math.max(10, Math.round(((current + (locked ? 1 : 0)) / total) * 100)) : 100) + '%';
    }
    if (streakEl) {
      var correctCount = answers.filter(function (a) { return a.correct; }).length;
      streakEl.textContent = correctCount + '/' + doneCount + ' correct';
    }
  }

  function renderQuestion() {
    locked = false;
    var q = QUESTIONS[current];
    var letters = ['A', 'B', 'C', 'D'];
    updateHud();

    var choicesHtml = q.choices.map(function (choice, idx) {
      return (
        '<button type="button" class="aiq-choice" data-aiq-choice="' + idx + '">' +
        '<span class="aiq-letter" aria-hidden="true">' + letters[idx] + '</span>' +
        '<span class="aiq-choice-text">' + esc(choice) + '</span>' +
        '</button>'
      );
    }).join('');

    stage.innerHTML =
      '<div class="aiq-q-head">' +
      '<span class="aiq-tag">' + esc(q.code + ' · ' + q.topic) + '</span>' +
      '<span class="aiq-meta">' + esc(q.stat) + '</span>' +
      '</div>' +
      '<h3 class="aiq-prompt">' + esc(q.prompt) + '</h3>' +
      '<div class="aiq-choices" role="group" aria-label="Answer choices for ' + esc(q.code) + '">' +
      choicesHtml +
      '</div>' +
      '<div class="aiq-feedback" data-aiq-feedback hidden aria-live="polite"></div>';

    var btns = stage.querySelectorAll('[data-aiq-choice]');
    for (var i = 0; i < btns.length; i++) {
      btns[i].addEventListener('click', onPick);
    }
  }

  function onPick(ev) {
    if (locked) return;
    startTimer();
    locked = true;
    var btn = ev.currentTarget;
    var picked = parseInt(btn.getAttribute('data-aiq-choice'), 10);
    var q = QUESTIONS[current];
    var isCorrect = picked === q.answer;

    answers.push({
      code: q.code,
      picked: picked,
      answer: q.answer,
      correct: isCorrect
    });

    var btns = stage.querySelectorAll('[data-aiq-choice]');
    for (var i = 0; i < btns.length; i++) {
      var idx = parseInt(btns[i].getAttribute('data-aiq-choice'), 10);
      btns[i].disabled = true;
      if (idx === q.answer) {
        btns[i].classList.add('is-correct');
      } else if (idx === picked && !isCorrect) {
        btns[i].classList.add('is-wrong');
      } else {
        btns[i].classList.add('is-muted');
      }
    }

    updateHud();

    var fb = stage.querySelector('[data-aiq-feedback]');
    var isLast = current === QUESTIONS.length - 1;
    if (fb) {
      fb.hidden = false;
      fb.className = 'aiq-feedback ' + (isCorrect ? 'is-ok' : 'is-miss');
      fb.innerHTML =
        '<div class="aiq-fb-title">' +
        (isCorrect ? '✓ Spot-on physics! ' : '✗ Missed this one — ') +
        '<span>' + esc(q.headline) + '</span>' +
        '</div>' +
        '<p class="aiq-fb-body">' + esc(q.explanation) + '</p>' +
        '<div class="aiq-fb-actions">' +
        '<button type="button" class="btn cw-cta-coral aiq-next-btn" data-aiq-next>' +
        (isLast ? 'Reveal My Angler IQ &amp; Rank Badge →' : 'Next Scenario (' + QUESTIONS[current + 1].code + ') →') +
        '</button>' +
        '<a class="link small" href="' + esc(q.calcUrl) + '" target="_blank" rel="noopener">' + esc(q.calcLabel) + ' ↗</a>' +
        '</div>';
      var nextBtn = fb.querySelector('[data-aiq-next]');
      if (nextBtn) {
        nextBtn.addEventListener('click', function () {
          current += 1;
          if (current < QUESTIONS.length) {
            renderQuestion();
          } else {
            stopTimer();
            renderResults();
          }
        });
        nextBtn.focus();
      }
    }
  }

  function buildChallengeText(score, rankName) {
    var missed = answers
      .filter(function (a) { return !a.correct; })
      .map(function (a) { return a.code; });
    var callout = 'Q3 & Q7';
    if (missed.length >= 2) {
      callout = missed[0] + ' & ' + missed[1];
    } else if (missed.length === 1) {
      var second = missed[0] === 'Q7' ? 'Q3' : 'Q7';
      callout = missed[0] < second ? missed[0] + ' & ' + second : second + ' & ' + missed[0];
    }
    return (
      'I scored ' + score + '/100 (' + rankName + ') on the Castward Angler IQ Physics Challenge — bet you miss ' +
      callout + ': ' + SHARE_URL
    );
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

  function drawBadgeCanvas(canvas, score, correctCount, rank, verdict, seconds) {
    var ctx = canvas.getContext('2d');
    if (!ctx) return;
    var W = 1200;
    var H = 630;
    canvas.width = W;
    canvas.height = H;

    // Deep coastal navy backdrop
    var grad = ctx.createLinearGradient(0, 0, W, H);
    grad.addColorStop(0, '#071B2B');
    grad.addColorStop(0.55, '#0B253A');
    grad.addColorStop(1, '#103744');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, W, H);

    // Subtle topographic sonar rings (right side)
    ctx.save();
    ctx.strokeStyle = 'rgba(15, 118, 110, 0.24)';
    ctx.lineWidth = 2;
    for (var i = 1; i <= 7; i++) {
      ctx.beginPath();
      ctx.arc(980, 290, 70 + i * 52, 0, Math.PI * 2);
      ctx.stroke();
    }
    // Subtle chart grid crosshairs
    ctx.strokeStyle = 'rgba(247, 245, 239, 0.08)';
    ctx.lineWidth = 1;
    for (var gx = 80; gx < W; gx += 120) {
      for (var gy = 70; gy < H; gy += 120) {
        ctx.beginPath();
        ctx.moveTo(gx - 6, gy);
        ctx.lineTo(gx + 6, gy);
        ctx.moveTo(gx, gy - 6);
        ctx.lineTo(gx, gy + 6);
        ctx.stroke();
      }
    }
    ctx.restore();

    // Outer double border
    ctx.strokeStyle = 'rgba(247, 245, 239, 0.18)';
    ctx.lineWidth = 2;
    roundRect(ctx, 24, 24, W - 48, H - 48, 22);
    ctx.stroke();

    // Top bar: Brand + live badge
    ctx.fillStyle = '#0F766E';
    roundRect(ctx, 56, 52, 26, 26, 13);
    ctx.fill();
    ctx.fillStyle = '#F7F5EF';
    ctx.beginPath();
    ctx.arc(69, 65, 5, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#F7F5EF';
    ctx.font = '700 22px "Plus Jakarta Sans", system-ui, -apple-system, sans-serif';
    ctx.fillText('CASTWARD', 96, 73);
    ctx.fillStyle = '#94A3B8';
    ctx.font = '600 18px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText('·  ANGLER IQ PHYSICS CHALLENGE', 236, 73);

    // Top-right URL pill
    ctx.fillStyle = 'rgba(247, 245, 239, 0.09)';
    roundRect(ctx, 792, 46, 352, 40, 20);
    ctx.fill();
    ctx.fillStyle = '#E2E8F0';
    ctx.font = '600 16px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText('castward.app/tools/angler-iq-quiz/', 814, 72);

    // Left column: Score & Rank
    ctx.fillStyle = '#94A3B8';
    ctx.font = '700 17px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText('VERIFIED ANGLER IQ SCORE', 58, 146);

    ctx.fillStyle = '#FFFEF9';
    ctx.font = '800 132px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText(String(score), 54, 272);

    var scoreW = ctx.measureText(String(score)).width;
    ctx.fillStyle = '#94A3B8';
    ctx.font = '700 44px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText('/100', 64 + scoreW, 270);

    // Rank pill
    var badgeFill = rank.badgeBg || '#0F766E';
    ctx.fillStyle = badgeFill;
    roundRect(ctx, 58, 304, 410, 66, 14);
    ctx.fill();
    ctx.fillStyle = '#FFFEF9';
    ctx.font = '800 30px "Plus Jakarta Sans", system-ui, -apple-system, sans-serif';
    ctx.fillText('RANK: ' + rank.name.toUpperCase(), 82, 348);

    // Verdict + Stats row
    ctx.fillStyle = verdict.tone === 'win' ? '#5EEAD4' : verdict.tone === 'close' ? '#FBBF24' : '#FCA5A5';
    ctx.font = '700 21px "Plus Jakarta Sans", system-ui, -apple-system, sans-serif';
    ctx.fillText(verdict.label, 58, 414);

    ctx.fillStyle = '#CBD5E1';
    ctx.font = '600 19px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText(correctCount + '/7 PHYSICS SCENARIOS   ·   TIME ' + seconds + 's', 58, 452);

    // Right column: Rank Crest Card
    ctx.fillStyle = 'rgba(255, 255, 255, 0.06)';
    roundRect(ctx, 736, 128, 408, 336, 20);
    ctx.fill();
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.16)';
    ctx.lineWidth = 1.5;
    roundRect(ctx, 736, 128, 408, 336, 20);
    ctx.stroke();

    // Bass silhouette crest inside right card
    ctx.save();
    ctx.translate(940, 242);
    ctx.beginPath();
    ctx.arc(0, 0, 74, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(15, 118, 110, 0.25)';
    ctx.fill();
    ctx.strokeStyle = badgeFill;
    ctx.lineWidth = 4;
    ctx.stroke();

    // Stylized bass vector
    ctx.fillStyle = '#F7F5EF';
    ctx.beginPath();
    ctx.moveTo(-46, 4);
    ctx.quadraticCurveTo(-8, -32, 42, -2);
    ctx.quadraticCurveTo(-4, 30, -46, 4);
    ctx.fill();
    // Tail fin
    ctx.beginPath();
    ctx.moveTo(-42, 4);
    ctx.lineTo(-64, -16);
    ctx.lineTo(-58, 4);
    ctx.lineTo(-65, 22);
    ctx.closePath();
    ctx.fill();
    // Dorsal fin
    ctx.beginPath();
    ctx.moveTo(-16, -15);
    ctx.lineTo(4, -29);
    ctx.lineTo(18, -14);
    ctx.closePath();
    ctx.fill();
    // Eye
    ctx.fillStyle = '#0B253A';
    ctx.beginPath();
    ctx.arc(24, -4, 3.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    ctx.fillStyle = '#FFFEF9';
    ctx.textAlign = 'center';
    ctx.font = '700 22px "Fraunces", Georgia, serif';
    ctx.fillText('Can You Land a 10-lb Bass?', 940, 356);
    ctx.fillStyle = '#94A3B8';
    ctx.font = '500 16px "Plus Jakarta Sans", system-ui, sans-serif';
    ctx.fillText('Drag · Rod Angle · Optics · Knots · Spool Torque', 940, 386);
    ctx.fillStyle = '#C2410C';
    roundRect(ctx, 804, 406, 272, 38, 19);
    ctx.fill();
    ctx.fillStyle = '#FFFEF9';
    ctx.font = '700 15px "Plus Jakarta Sans", system-ui, sans-serif';
    ctx.fillText('BEAT MY SCORE ON CASTWARD', 940, 430);
    ctx.textAlign = 'left';

    // Bottom 7-question scorecard strip
    var startX = 58;
    var pillY = 492;
    var pillW = 148;
    var pillGap = 11;
    for (var qIdx = 0; qIdx < QUESTIONS.length; qIdx++) {
      var ans = answers[qIdx];
      var ok = ans && ans.correct;
      var px = startX + qIdx * (pillW + pillGap);
      ctx.fillStyle = ok ? 'rgba(15, 118, 110, 0.34)' : 'rgba(194, 65, 12, 0.34)';
      roundRect(ctx, px, pillY, pillW, 50, 10);
      ctx.fill();
      ctx.strokeStyle = ok ? '#14B8A6' : '#F97316';
      ctx.lineWidth = 1.5;
      roundRect(ctx, px, pillY, pillW, 50, 10);
      ctx.stroke();

      ctx.fillStyle = '#FFFEF9';
      ctx.font = '700 18px "JetBrains Mono", ui-monospace, monospace';
      ctx.fillText(QUESTIONS[qIdx].code + (ok ? '  ✓' : '  ✗'), px + 14, pillY + 25);
      ctx.fillStyle = '#CBD5E1';
      ctx.font = '500 12px "Plus Jakarta Sans", system-ui, sans-serif';
      ctx.fillText(QUESTIONS[qIdx].shortTopic, px + 14, pillY + 42);
    }

    // Bottom attribution line
    ctx.fillStyle = '#94A3B8';
    ctx.font = '600 15px "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText('FREE 60-SECOND QUIZ + PHYSICS CALCULATORS  ·  castward.app/tools/angler-iq-quiz/', 58, 584);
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

  function renderResults() {
    updateHud();
    var correctCount = answers.filter(function (a) { return a.correct; }).length;
    var score = Math.round((correctCount / QUESTIONS.length) * 100);
    var rank = getRank(score);
    var verdict = getVerdict(score);
    var seconds = finishedSeconds || 1;
    var shareText = buildChallengeText(score, rank.name);

    var breakdownHtml = QUESTIONS.map(function (q, idx) {
      var ans = answers[idx];
      var ok = ans && ans.correct;
      var yourChoice = ans ? q.choices[ans.picked] : 'Not answered';
      var rightChoice = q.choices[q.answer];
      return (
        '<article class="aiq-review-card ' + (ok ? 'is-ok' : 'is-miss') + '">' +
        '<div class="aiq-review-head">' +
        '<span class="aiq-review-pill">' + (ok ? '✓ ' : '✗ ') + esc(q.code + ' · ' + q.topic) + '</span>' +
        '<a class="link small" href="' + esc(q.calcUrl) + '">' + esc(q.calcLabel) + ' ↗</a>' +
        '</div>' +
        '<h4>' + esc(q.prompt) + '</h4>' +
        '<p class="aiq-review-ans"><strong>Your answer:</strong> ' + esc(yourChoice) +
        (ok ? '' : '<br><strong>Physics answer:</strong> ' + esc(rightChoice)) +
        '</p>' +
        '<p class="aiq-review-why">' + esc(q.explanation) + '</p>' +
        '</article>'
      );
    }).join('');

    var nativeShareBtn = (typeof navigator.share === 'function')
      ? '<button type="button" class="btn outline" data-aiq-native-share>Share Score</button>'
      : '';

    stage.innerHTML =
      '<div class="aiq-result-top">' +
      '<div class="aiq-score-block">' +
      '<span class="eyebrow">YOUR VERIFIED ANGLER IQ</span>' +
      '<div class="aiq-score-num">' + score + '<span>/100</span></div>' +
      '<div class="aiq-rank-pill" style="background:' + esc(rank.badgeBg || '#0F766E') + '">' + esc(rank.name) + '</div>' +
      '<p class="aiq-verdict ' + verdict.tone + '"><strong>' + esc(verdict.label) + '</strong></p>' +
      '<p class="aiq-rank-desc">' + esc(rank.summary) + ' (' + correctCount + '/7 correct in ' + seconds + 's.)</p>' +
      '</div>' +
      '<div class="aiq-canvas-wrap">' +
      '<canvas id="aiq-badge-canvas" width="1200" height="630" aria-label="Shareable ' + score + ' out of 100 ' + esc(rank.name) + ' Angler IQ rank badge"></canvas>' +
      '</div>' +
      '</div>' +
      '<div class="aiq-share-bar">' +
      '<button type="button" class="btn cw-cta-coral" data-aiq-download>Download PNG Rank Badge (1200×630) ↓</button>' +
      '<button type="button" class="btn" data-aiq-copy>Copy Challenge Link</button>' +
      nativeShareBtn +
      '<button type="button" class="btn outline" data-aiq-retake>Retake Quiz</button>' +
      '</div>' +
      '<p class="aiq-share-preview" data-aiq-share-status role="status" aria-live="polite"><strong>Ready to challenge a buddy:</strong> “' + esc(shareText) + '”</p>' +
      '<div class="aiq-review-wrap">' +
      '<h3>Your 7-Scenario Physics Breakdown &amp; Calculators</h3>' +
      '<div class="aiq-review-grid">' + breakdownHtml + '</div>' +
      '</div>';

    var canvas = stage.querySelector('#aiq-badge-canvas');
    if (canvas) {
      drawBadgeCanvas(canvas, score, correctCount, rank, verdict, seconds);
    }

    var dlBtn = stage.querySelector('[data-aiq-download]');
    if (dlBtn && canvas) {
      dlBtn.addEventListener('click', function () {
        var slug = rank.name.toLowerCase().replace(/[^a-z0-9]+/g, '-');
        var a = document.createElement('a');
        a.download = 'castward-angler-iq-' + score + '-' + slug + '.png';
        a.href = canvas.toDataURL('image/png');
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        var st = stage.querySelector('[data-aiq-share-status]');
        if (st) st.textContent = 'Downloaded 1200×630 PNG Rank Badge (' + a.download + ') — drop it into Reddit, Facebook, Discord, or group chat!';
      });
    }

    var cpBtn = stage.querySelector('[data-aiq-copy]');
    if (cpBtn) {
      cpBtn.addEventListener('click', function () {
        copyText(shareText, function () {
          cpBtn.textContent = 'Copied Challenge Link ✓';
          var st = stage.querySelector('[data-aiq-share-status]');
          if (st) st.textContent = 'Copied challenge message & link! Paste it in YouTube comments, Reddit, or your fishing group chat.';
          window.setTimeout(function () {
            cpBtn.textContent = 'Copy Challenge Link';
          }, 2600);
        });
      });
    }

    var nsBtn = stage.querySelector('[data-aiq-native-share]');
    if (nsBtn && typeof navigator.share === 'function') {
      nsBtn.addEventListener('click', function () {
        navigator.share({
          title: 'I scored ' + score + '/100 (' + rank.name + ') on the Castward Angler IQ Quiz',
          text: shareText,
          url: SHARE_URL
        }).catch(function () {});
      });
    }

    var retakeBtn = stage.querySelector('[data-aiq-retake]');
    if (retakeBtn) {
      retakeBtn.addEventListener('click', function () {
        current = 0;
        answers = [];
        locked = false;
        startedAt = null;
        finishedSeconds = 0;
        stopTimer();
        if (timerEl) timerEl.textContent = '00:00';
        renderQuestion();
      });
    }
  }

  // Keyboard shortcuts (1-4 to pick, Enter to continue) when focus is inside the quiz
  root.addEventListener('keydown', function (ev) {
    if (current >= QUESTIONS.length) return;
    if (!locked && ev.key >= '1' && ev.key <= '4') {
      var idx = parseInt(ev.key, 10) - 1;
      var btn = stage.querySelector('[data-aiq-choice="' + idx + '"]');
      if (btn) btn.click();
    } else if (locked && ev.key === 'Enter') {
      var nxt = stage.querySelector('[data-aiq-next]');
      if (nxt && document.activeElement !== nxt) nxt.click();
    }
  });

  renderQuestion();
})();
