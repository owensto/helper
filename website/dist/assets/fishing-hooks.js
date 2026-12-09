(function () {
  var root = document.querySelector('[data-hook-tool]');
  if (!root) return;
  var fishEl = root.querySelector('[data-hook-fish]');
  var baitEl = root.querySelector('[data-hook-bait]');
  var outEl = root.querySelector('[data-hook-output]');
  var printBtn = root.querySelector('[data-hook-print]');

  var DATA = {
    panfish: {
      natural: { sizes: '#10 to #6', style: 'Light-wire Aberdeen or small octopus hook', gap: '4–6 mm', note: 'Small, thin-wire hooks match small panfish mouths and keep live worms, waxworms, or minnows lively without tearing.' },
      lure:    { sizes: '#10 to #6 (1/32–1/16 oz jighead)', style: 'Light-wire round-bend jig hook', gap: '4–6 mm', note: 'Pair small 1–2 inch plastics or marabou jigs with 2–6 lb line.' }
    },
    trout: {
      natural: { sizes: '#12 to #8', style: 'Baitholder or small non-offset circle hook', gap: '4–5 mm', note: 'Check local special-regulation reaches: many tailwaters and spring creeks restrict gear to artificial lures only or single barbless hooks.' },
      lure:    { sizes: '#16 to #8 (flies) · #8 to #6 (inline single)', style: 'Barbless single fly or inline spoon/spinner hook', gap: '3–6 mm', note: 'Pinching barbs or swapping treble hooks for single inline hooks speeds release and meets barbless water rules.' }
    },
    walleye: {
      natural: { sizes: '#6 to #2', style: 'Octopus, live-bait, or small inline circle hook', gap: '6–9 mm', note: 'Use #6–#4 for leeches and crawlers on slip-bobbers or spinner rigs; step up to #2 for larger minnows.' },
      lure:    { sizes: '#2 to 1/0 (1/8–3/8 oz jighead)', style: 'Long-shank jig hook or crankbait treble', gap: '8–11 mm', note: 'Match jig weight to current and depth so you stay close to bottom.' }
    },
    bass: {
      natural: { sizes: '1/0 to 3/0', style: 'Inline circle hook or wide-gap live-bait hook', gap: '10–14 mm', note: 'For live shiners or shad, a non-offset circle hook reduces deep gut-hooking on released bass.' },
      lure:    { sizes: '2/0 to 5/0', style: 'Extra-Wide Gap (EWG) offset worm hook or wacky hook', gap: '12–18 mm', note: 'Use 1/0–2/0 for finesse wacky/drop-shot rigs and 3/0–5/0 EWG for Texas-rigged soft plastics.' }
    },
    catfish: {
      natural: { sizes: '1/0 to 8/0', style: 'Non-offset circle hook (1/0–3/0 channel; 5/0–8/0 blue/flathead)', gap: '11–24 mm', note: 'Match hook gap to bait chunk size so the point stays clear; steady rod pressure sets a circle hook in the jaw corner.' },
      lure:    { sizes: '2/0 to 4/0', style: 'Heavy-wire single hook on jig or spoon', gap: '12–16 mm', note: 'Most catfish anglers rely on natural cut or live bait, where circle hooks outperform J-hooks for clean corner hooksets.' }
    },
    inshore: {
      natural: { sizes: '2/0 to 7/0', style: 'Non-offset (inline) corrodible circle hook', gap: '12–22 mm', note: 'MANDATORY RULE CHECK: ASMFC Addendum VI and Virginia VMRC (4 VAC 20-252-50) mandate non-offset circle hooks when targeting Atlantic striped bass with natural bait. Use 2/0–4/0 for shrimp/crabs on red drum and 5/0–7/0 for cut bunker/live mullet.' },
      lure:    { sizes: '2/0 to 5/0', style: 'Weighted swimbait hook, jighead, or inline single', gap: '12–18 mm', note: 'Artificial lures are generally exempt from natural-bait circle hook mandates, but check state rules for trailer hooks and baited jigs.' }
    },
    reef: {
      natural: { sizes: '4/0 to 8/0', style: 'Non-stainless, non-offset circle hook', gap: '16–24 mm', note: 'MANDATORY RULE CHECK: Florida FWC requires non-stainless, non-offset circle hooks with natural bait for reef fish in Gulf state waters and Atlantic state/federal waters north of 28°N, plus a dehooking device and rigged descending device or venting tool on board.' },
      lure:    { sizes: '3/0 to 7/0', style: 'Assist hook or heavy saltwater jighead', gap: '14–22 mm', note: 'Even when jigging reef fish with artificials, keep a dehooking tool and rigged descending device or venting tool on board where required.' }
    },
    offshore: {
      natural: { sizes: '6/0 to 10/0', style: 'Non-offset, non-stainless circle hook', gap: '20–32 mm', note: 'MANDATORY RULE CHECK: NOAA Fisheries Atlantic HMS rules mandate non-offset circle hooks with natural bait in registered billfish tournaments and non-offset, non-stainless circle hooks for recreational shark endorsement fishing, except with flies or artificial lures.' },
      lure:    { sizes: '7/0 to 10/0', style: 'Heavy stainless or forged trolling hook (artificials only)', gap: '22–32 mm', note: 'Artificial trolling lures without natural bait are exempt from natural-bait circle hook requirements, but confirm current NOAA HMS compliance guides before departure.' }
    }
  };

  function render() {
    var rec = (DATA[fishEl.value] || DATA.bass)[baitEl.value] || DATA.bass.natural;
    outEl.innerHTML =
      '<div class="fw-res-main"><strong>Recommended hook size: ' + rec.sizes + '</strong> <span>(approx. gap ' + rec.gap + ')</span></div>' +
      '<p class="small"><strong>Best hook style:</strong> ' + rec.style + '.</p>' +
      '<p class="small">' + rec.note + '</p>';
  }

  fishEl.addEventListener('change', render);
  baitEl.addEventListener('change', render);
  if (printBtn) {
    printBtn.addEventListener('click', function () { window.print(); });
  }
  render();
})();
