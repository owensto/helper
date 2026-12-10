(function(){
  const root = document.querySelector('[data-fly-tool]');
  if (!root) return;

  const GRAIN_TO_G = 0.06479891;

  // Standard AFFTA/AFTMA first-30-ft grain weight specification (single-hand fly lines)
  const WEIGHTS = {
    1: { target: 60, low: 54, high: 66, tippet: '6X to 7X', flies: '#18 to #24 tiny midges & dry flies', use: 'Tiny headwater creeks, brook trout, panfish in calm air.' },
    2: { target: 80, low: 74, high: 86, tippet: '5X to 7X', flies: '#16 to #22 small dry flies & nymphs', use: 'Small brushy streams, delicate brook and brown trout presentations.' },
    3: { target: 100, low: 94, high: 106, tippet: '5X to 6X', flies: '#14 to #20 dry flies, light nymphs', use: 'Mountain streams, spring creeks, light panfish and trout.' },
    4: { target: 120, low: 114, high: 126, tippet: '4X to 6X', flies: '#12 to #18 dry flies, small nymphs', use: 'Small-to-medium trout rivers and spring creeks (PA Fish & Boat lists 4–6 wt for trout).' },
    5: { target: 140, low: 134, high: 146, tippet: '4X to 5X', flies: '#10 to #18 dry flies, nymphs, small streamers', use: 'All-around trout standard on rivers, tailwaters, and lakes (PA Fish & Boat lists 4–6 wt for trout).' },
    6: { target: 160, low: 152, high: 168, tippet: '3X to 5X', flies: '#6 to #14 streamers, hoppers, weighted nymphs', use: 'Larger windy trout rivers, river smallmouth bass, light warmwater bugs.' },
    7: { target: 185, low: 177, high: 193, tippet: '1X to 3X', flies: '#2 to #10 streamers, bass poppers, bonefish flies', use: 'Heavy streamers, largemouth/smallmouth bass, lake steelhead, light bonefish flats.' },
    8: { target: 210, low: 202, high: 218, tippet: '0X to 2X (or 12–20 lb leader)', flies: '#2/0 to #6 saltwater & salmon flies', use: 'All-around coastal flats (bonefish, redfish, seatrout), coho salmon, steelhead, bass.' },
    9: { target: 240, low: 230, high: 250, tippet: '15–20 lb saltwater / bite leader', flies: '#3/0 to #2 crab, baitfish & pike flies', use: 'Windy coastal flats (permit, striped bass, redfish), northern pike, chum & coho salmon.' },
    10: { target: 280, low: 270, high: 290, tippet: '20–40 lb leader / bite tippet', flies: '#4/0 to #1/0 large baitfish & crab patterns', use: 'Permit, juvenile tarpon, big striped bass, Chinook salmon, northern pike.' },
    11: { target: 330, low: 318, high: 342, tippet: '40–60 lb shock tippet', flies: '#4/0 to #2/0 large saltwater streamers', use: 'Adult tarpon, big coastal jacks, heavy wind saltwater flats.' },
    12: { target: 380, low: 368, high: 392, tippet: '60–80+ lb shock tippet', flies: '#5/0 to #3/0 offshore & tarpon flies', use: 'Giant tarpon, giant trevally (GT), offshore sailfish and mahi-mahi.' }
  };

  const wtSel = root.querySelector('[data-fl-wt]');
  const xSel = root.querySelector('[data-fl-x]');
  const out = root.querySelector('[data-fl-output]');
  const printBtn = root.querySelector('[data-fl-print]');

  function render() {
    const wt = parseInt(wtSel.value, 10) || 5;
    const x = parseInt(xSel.value, 10);
    const w = WEIGHTS[wt] || WEIGHTS[5];
    const targetG = (w.target * GRAIN_TO_G).toFixed(2);
    const lowG = (w.low * GRAIN_TO_G).toFixed(2);
    const highG = (w.high * GRAIN_TO_G).toFixed(2);

    // X-scale tippet diameter standard: diameter_in = 0.011 - 0.001 * X
    const diaIn = (0.011 - 0.001 * x);
    const diaMm = (diaIn * 25.4);
    const hookMin = Math.max(2, x * 3);
    const hookMax = Math.max(6, x * 4);

    out.innerHTML =
      '<div class="fw-res-main"><strong>' + wt + '-wt Fly Line:</strong> ' + w.target + ' grains <span>(' + targetG + ' g) · Tolerance ' + w.low + '–' + w.high + ' gr (' + lowG + '–' + highG + ' g)</span></div>' +
      '<p><strong>Typical fishery:</strong> ' + w.use + '</p>' +
      '<p><strong>Suggested flies &amp; tippet range:</strong> ' + w.flies + ' · ' + w.tippet + '</p>' +
      '<hr style="border:none;border-top:1px solid #d7dccb;margin:.65rem 0">' +
      '<p><strong>Selected tippet (' + x + 'X):</strong> Standard diameter <strong>' + diaIn.toFixed(3) + ' in (' + diaMm.toFixed(3) + ' mm)</strong> · General hook-size guide (X × 3 to X × 4): <strong>#' + hookMin + ' to #' + hookMax + '</strong> flies (check your spool for exact nylon vs fluorocarbon lb-test).</p>';
  }

  wtSel.addEventListener('change', render);
  xSel.addEventListener('change', render);
  if (printBtn) printBtn.addEventListener('click', () => window.print());
  render();
})();
