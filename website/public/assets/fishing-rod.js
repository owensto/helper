(function(){
  const root = document.querySelector('[data-rod-tool]');
  if (!root) return;

  const PRESETS = {
    'trout-stream': {
      fish: 'Stream trout (rainbow, brook, brown)',
      power: 'Ultralight (UL) to Light (L)',
      action: 'Fast',
      length: '4 ft 6 in to 6 ft 6 in',
      line: '4 to 6 lb monofilament or fluorocarbon',
      lure: '1/32 to 1/4 oz (small spinners, jigs, split-shot bait rigs)',
      why: 'Minnesota DNR notes that a 4- to 5-foot ultra-light, fast-action spinning rod with 4- to 6-pound line casts light trout baits cleanly in streams and absorbs headshakes without snapping thin tippets or light mono.'
    },
    'panfish': {
      fish: 'Sunfish, bluegill & crappie',
      power: 'Ultralight (UL) to Light (L)',
      action: 'Moderate to Fast',
      length: '5 ft 6 in to 7 ft',
      line: '4 to 6 lb monofilament',
      lure: '1/32 to 1/8 oz (tiny jigs, bobber rigs, No. 6–10 hooks)',
      why: 'Minnesota DNR recommends a light spinning rod loaded with 4-pound monofilament for sunfish; on crappie, a forgiving tip prevents tearing soft paper-like crappie mouths.'
    },
    'walleye': {
      fish: 'Walleye & sauger',
      power: 'Medium-Light (ML) to Medium (M)',
      action: 'Fast',
      length: '6 ft 6 in to 7 ft',
      line: '6 to 10 lb mono or 10–15 lb braid with mono/fluoro leader',
      lure: '1/8 to 1/2 oz (jigs, live-bait rigs, shallow crankbaits)',
      why: 'Minnesota DNR recommends a medium-action spinning rod and reel spooled with 6- to 10-pound line so you can feel subtle bottom-jig taps and drive a single jig hook home.'
    },
    'bass-allround': {
      fish: 'Largemouth & smallmouth bass (all-around)',
      power: 'Medium (M) to Medium-Heavy (MH)',
      action: 'Fast',
      length: '6 ft 6 in to 7 ft 6 in',
      line: '8 to 14 lb mono/fluoro (spinning) or 12–20 lb (casting)',
      lure: '1/4 to 3/4 oz (Texas rigs, jigs, spinnerbaits, topwaters)',
      why: 'Minnesota DNR notes that 7- to 7.5-foot graphite rods hit the sweet spot for bass casting accuracy, bite sensitivity, and hook-setting stiffness; Virginia DWR lists 4- to 8-pound line for river smallmouth on lighter setups.'
    },
    'bass-crankbait': {
      fish: 'Treble-hook moving baits (crankbaits & topwaters)',
      power: 'Medium (M)',
      action: 'Moderate to Moderate-Fast',
      length: '6 ft 8 in to 7 ft 3 in',
      line: '10 to 14 lb monofilament or fluorocarbon',
      lure: '1/4 to 5/8 oz (lipless, squarebill, mid-diving crankbaits)',
      why: 'A deeper moderate bend loads smoothly on the cast and cushions violent runs so small treble hooks stay pinned rather than ripping free.'
    },
    'pike': {
      fish: 'Northern pike',
      power: 'Medium-Heavy (MH)',
      action: 'Moderate to Fast',
      length: '7 ft to 7 ft 6 in',
      line: '15 to 30 lb braided line with 12-inch steel or heavy fluoro leader',
      lure: '3/8 to 1-1/2 oz (spoons, inline spinners, large swimbaits)',
      why: 'Minnesota DNR describes typical northern pike rods as roughly 7 feet long in moderate or medium-heavy action paired with at least 15-pound braid and a 12-inch bite leader for sharp teeth.'
    },
    'catfish': {
      fish: 'Channel, blue & flathead catfish',
      power: 'Medium-Heavy (MH) to Heavy (H)',
      action: 'Moderate to Moderate-Fast',
      length: '7 ft to 8 ft',
      line: '15 to 30+ lb monofilament or 30–50 lb braid',
      lure: '1/2 to 3 oz (cut bait, stink bait, Carolina or Santee rigs)',
      why: 'Minnesota DNR notes catfish rods at 7 feet or slightly longer combine casting distance, bite sensitivity, and backbone; Virginia DWR says to use heavy tackle with cut bait or peeler crabs for blue catfish.'
    },
    'muskie': {
      fish: 'Muskellunge (muskie)',
      power: 'Heavy (H) to Extra-Heavy (XH)',
      action: 'Fast to Moderate-Fast',
      length: '7 ft 6 in to 9 ft',
      line: '50 to 80 lb braided line with heavy wire or fluoro leader',
      lure: '1-1/2 to 6+ oz (bucktails, gliders, large rubber baits)',
      why: 'Minnesota DNR recommends a stout 7- to 9-foot rod paired with a baitcasting reel and heavy braided line of 50-pound test or more to cast heavy baits and execute figure-eights boatside.'
    },
    'inshore': {
      fish: 'Inshore saltwater (red drum, spotted seatrout, snook)',
      power: 'Medium (M) to Medium-Heavy (MH)',
      action: 'Fast',
      length: '7 ft to 7 ft 6 in',
      line: '10 to 20 lb braided mainline with 15–30 lb fluorocarbon leader',
      lure: '1/4 to 1 oz (jigheads, twitchbaits, popping corks, live shrimp)',
      why: 'A 7-foot medium to medium-heavy fast-action spinning rod gives long flat casts, quick jig hooksets, and enough butt strength to turn redfish away from oyster bars and pilings.'
    }
  };

  const sel = root.querySelector('[data-rod-target]');
  const out = root.querySelector('[data-rod-output]');
  const printBtn = root.querySelector('[data-rod-print]');

  function render() {
    const p = PRESETS[sel.value] || PRESETS['bass-allround'];
    out.innerHTML =
      '<div class="fw-res-main"><strong>' + p.power + '</strong> · <span>' + p.action + ' action</span></div>' +
      '<p><strong>Typical length:</strong> ' + p.length + ' &nbsp;|&nbsp; <strong>Line range:</strong> ' + p.line + '</p>' +
      '<p><strong>Lure / rig range:</strong> ' + p.lure + '</p>' +
      '<p class="small">' + p.why + '</p>';
  }

  sel.addEventListener('change', render);
  if (printBtn) printBtn.addEventListener('click', () => window.print());
  render();
})();
