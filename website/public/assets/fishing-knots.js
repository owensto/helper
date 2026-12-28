/* Offline Fishing Knot Selector backed by Utah DWR, NJDEP, Iowa DNR, USFWS, and NYSDEC guides. */
(function () {
  var root = document.querySelector('[data-fk-selector]');
  if (!root) return;

  var lineSel = root.querySelector('[data-fk-line]');
  var jobSel = root.querySelector('[data-fk-job]');
  var outBox = root.querySelector('[data-fk-output]');

  var PICKS = {
    'mono:hook': {
      primary: 'Improved Clinch Knot (or Palomar Knot)',
      anchor: '#knot-improved-clinch',
      wraps: '5 to 6 turns around the standing line (more turns for very light line)',
      why: 'Utah DWR, NJDEP Fish & Wildlife and Iowa DNR teach the Improved Clinch and Palomar knots for hooks, lures and swivels. USFWS also shows the Improved Clinch.',
      tip: 'Moisten the coils before tightening so friction heat does not weaken monofilament, then trim the tag end cleanly about 1/4 inch from the knot.'
    },
    'fluoro:hook': {
      primary: 'Palomar Knot or Uni Knot',
      anchor: '#knot-palomar',
      wraps: 'Palomar: doubled loop + overhand knot; Uni: 5 to 6 turns inside the loop',
      why: 'Utah DWR recommends the Uni knot for monofilament or fluorocarbon and highlights the Palomar for high strength on hooks, lures and swivels.',
      tip: 'Wet fluorocarbon thoroughly and seat the knot smoothly before trimming the tag end.'
    },
    'braid:hook': {
      primary: 'Palomar Knot',
      anchor: '#knot-palomar',
      wraps: 'Doubled line through eye, loose overhand knot, pass hook/lure through loop',
      why: 'Utah DWR notes that the Palomar knot works especially well with braided fishing line and large hooks.',
      tip: 'Keep the two parallel strands flat (uncrossed) as you pull the standing line and tag end tight together.'
    },
    'mono:join': {
      primary: 'Blood Knot or Double Uni Knot',
      anchor: '#knot-blood',
      wraps: 'Blood knot: 5 to 6 turns on each side; Double Uni: 5 to 6 turns per side',
      why: 'Iowa DNR teaches the Blood knot for joining two lines, and Utah DWR names the Double Uni for line-to-line or line-to-leader connections.',
      tip: 'Moisten both sets of coils before pulling the standing lines together so the knot seats cleanly.'
    },
    'fluoro:join': {
      primary: 'Double Uni Knot or Blood Knot',
      anchor: '#knot-double-uni',
      wraps: '5 to 6 turns on each side',
      why: 'Utah DWR highlights the Double Uni for line-to-leader connections, and Iowa DNR teaches the Blood knot for joining two lines.',
      tip: 'Test the finished join with a firm pull before casting and trim both tag ends neatly.'
    },
    'braid:join': {
      primary: 'Double Uni Knot',
      anchor: '#knot-double-uni',
      wraps: '6 turns on each side (use extra turns on slick thin braid)',
      why: 'Utah DWR names the Double Uni knot for line-to-line and line-to-leader joins, a common way of connecting braided main line to a monofilament or fluorocarbon leader.',
      tip: 'Wet the fluorocarbon or mono side well before sliding the two uni knots tightly together.'
    },
    'mono:loop': {
      primary: "Surgeon's End Loop",
      anchor: '#knot-surgeons-loop',
      wraps: 'Double 4 inches of line, tie an overhand knot, pass the doubled end through the loop a second time',
      why: "NJDEP Fish & Wildlife teaches the Surgeon's End Loop as a fast, dependable loop at the end of a fishing line.",
      tip: 'Hold both the standing end and tag end while pulling the loop tight, then trim the tag end about 1/4 inch from the knot.'
    },
    'fluoro:loop': {
      primary: "Surgeon's End Loop",
      anchor: '#knot-surgeons-loop',
      wraps: 'Double 4 inches of line, tie an overhand knot, pass doubled end through once more',
      why: "NJDEP Fish & Wildlife teaches the Surgeon's End Loop for creating a clean end loop for rigs and droppers.",
      tip: 'Moisten before cinching evenly on both ends.'
    },
    'braid:loop': {
      primary: "Surgeon's End Loop",
      anchor: '#knot-surgeons-loop',
      wraps: 'Double 4 inches of line and pass the doubled loop through twice',
      why: "A double-pass Surgeon's End Loop holds reliably at the end of a line without complex tucking.",
      tip: 'Pull the loop and both standing/tag ends firmly so braided fibers lock down.'
    },
    'mono:spool': {
      primary: 'Uni Knot (Arbor Loop)',
      anchor: '#knot-uni',
      wraps: 'Loop around reel arbor, then tie a 5-to-6-turn Uni knot around the standing line and cinch onto the spool',
      why: 'Iowa DNR specifically highlights the Uni knot for attaching fishing line directly to the arbor of a reel.',
      tip: 'Cinched tight against the spool arbor, the slip-loop grips firmly as you wind on line under light tension.'
    },
    'fluoro:spool': {
      primary: 'Uni Knot (Arbor Loop)',
      anchor: '#knot-uni',
      wraps: 'Loop around reel arbor and tie a 5-to-6-turn Uni knot',
      why: 'Iowa DNR recommends the Uni knot as an all-purpose reel arbor connection.',
      tip: 'Moisten the knot before sliding it snugly down onto the reel spool.'
    },
    'braid:spool': {
      primary: 'Uni Knot over Monofilament Backing',
      anchor: '#knot-uni',
      wraps: 'Attach short mono backing to spool with a Uni knot, then join braid to mono with a Double Uni knot',
      why: 'Slick braided line can spin on a bare metal spool; starting with a few wraps of monofilament via a Uni knot and joining braid with a Double Uni prevents spool slip.',
      tip: 'Pull the Double Uni tight and check that the backing grips the arbor before filling the spool.'
    }
  };

  var GEAR_MATCH = {
    braid: { label: 'Braided Mainline + Braid Nippers', q1: 'PowerPro Spectra braided fishing line 20 lb 300 yard', b1: 'Shop Braided Line ↗', q2: 'stainless braid fishing line nippers cutter', b2: 'Shop Braid Cutters ↗' },
    fluoro: { label: '100% Fluorocarbon Leader + Pliers', q1: 'Seaguar Blue Label fluorocarbon fishing leader', b1: 'Shop Fluoro Leader ↗', q2: 'aluminum fishing pliers line cutter', b2: 'Shop Fishing Pliers ↗' },
    mono: { label: 'Monofilament Line + Line Clippers', q1: 'Trilene monofilament fishing line spool', b1: 'Shop Mono Line ↗', q2: 'fishing line clippers knot tying tool', b2: 'Shop Knot Tool ↗' }
  };

  function update() {
    var key = lineSel.value + ':' + jobSel.value;
    var p = PICKS[key] || PICKS['mono:hook'];
    var g = GEAR_MATCH[lineSel.value] || GEAR_MATCH.mono;
    var ctaHtml =
      '<div class="cw-calc-cta-inline">' +
      '<div class="cw-calc-cta-inline-copy">' +
      '<small>MATCHED TACKLE FOR THIS KNOT</small>' +
      '<strong>' + g.label + '</strong>' +
      '<span>Pair clean wraps with fresh line and sharp flush cutters so tag ends seat cleanly without fraying.</span>' +
      '</div>' +
      '<div class="cw-calc-cta-actions">' +
      '<a class="cw-calc-cta-btn" href="https://www.amazon.com/s?k=' + encodeURIComponent(g.q1) + '&tag=mediaatlas08-20&ascsubtag=castward_knots_' + lineSel.value + '" target="_blank" rel="sponsored nofollow noopener noreferrer" data-outbound="shopping">' + g.b1 + '</a>' +
      '<a class="cw-calc-cta-btn secondary" href="https://www.amazon.com/s?k=' + encodeURIComponent(g.q2) + '&tag=mediaatlas08-20&ascsubtag=castward_knots_tool" target="_blank" rel="sponsored nofollow noopener noreferrer" data-outbound="shopping">' + g.b2 + '</a>' +
      '</div></div>';
    outBox.innerHTML =
      '<div class="fk-res-main"><strong>Recommended knot: ' + p.primary + '</strong> · <a href="' + p.anchor + '">Jump to steps ↓</a></div>' +
      '<p class="small"><strong>Turns / structure:</strong> ' + p.wraps + '</p>' +
      '<p class="small">' + p.why + '</p>' +
      '<p class="small"><strong>Cinching tip:</strong> ' + p.tip + '</p>' +
      ctaHtml;
  }

  lineSel.addEventListener('change', update);
  jobSel.addEventListener('change', update);
  update();
})();
