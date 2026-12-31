/* Shared, local-only tackle inspection tools. Beacon owns outbound click events. */
(function (host) {
  const gear = {
    leader: ['Fluorocarbon leader spools', 'fluorocarbon fishing leader spool'],
    scissors: ['Tungsten-carbide braid scissors', 'tungsten carbide fishing braid scissors'],
    pliers: ['Hook sharpener and pliers', 'fishing hook sharpener pliers'],
    scale: ['Digital fish scale', 'digital fishing scale'],
    station: ['Line spooling station / tensioner', 'fishing line spooling station tensioner'],
    braid: ['Braided main line', 'braided fishing main line'],
    backing: ['Backing mono', 'monofilament fishing backing line'],
    counter: ['Line counter', 'fishing line counter']
  };
  const failures = [
    ['abrasion', 'Intact knot + frayed line 1–3 inches above', 'Likely structure or shell abrasion. Inspect the leader and rod guides. Cut back beyond all damage, then retie.', ['leader', 'scissors']],
    ['slip', 'Slipped curl at the line end', 'Check for an unseated tag or poor lubrication. Retie with the correct tag length. Wet the knot, seat it slowly, then test it.', ['scissors', 'scale']],
    ['eye', 'Clean break at the hook eye', 'Inspect for a burred hook eye. Replace a rough or damaged hook. A sharpener is for the hook point; it does not repair an eye.', ['pliers', 'leader']]
  ];
  function clearance(rim, fill, target) {
    if ([rim, fill, target].some(v => v === '' || v === null || !Number.isFinite(Number(v)))) return null;
    rim = Number(rim); fill = Number(fill); target = Number(target);
    if (rim <= 0 || fill <= 0 || target <= 0 || target >= rim / 2) return null;
    const gap = (rim - fill) / 2;
    return {gap, remove: Math.max(0, target - gap), overfilled: gap < target};
  }
  function link(id, placement) {
    const [label, query] = gear[id];
    const product = placement + '-' + id;
    const params = new URLSearchParams({k: query, tag: 'mediaatlas08-20', ascsubtag: 'castward_' + product});
    return `<a href="https://www.amazon.com/s?${params}" target="_blank" rel="sponsored nofollow noopener noreferrer" data-amz-product="${product}" data-track-src="amz:${product}" data-outbound="shopping">${label} — Amazon ↗</a>`;
  }
  function mount(root, mode = 'both', affiliate = true) {
    root.classList.add('tackle-prep');
    root.innerHTML = `${mode !== 'spool' ? `<section class="tp-diagnosis"><h3>Line failure diagnosis</h3><p>Select each sign you can see. These signs guide an inspection; they do not prove the cause.</p><div class="tp-signs">${failures.map(([id, label]) => `<label><input type="checkbox" value="${id}"> ${label}</label>`).join('')}</div><div class="tp-diagnosis-result" role="status"></div></section>` : ''}
      ${mode !== 'knots' ? `<section class="tp-clearance"><h3>Spinning-reel rim clearance</h3><p>A 2 mm gap is a starting check. Use the reel maker’s fill mark or specified gap if it differs. Excess fill can release coils.</p><div class="tp-measures"><label>Spool rim diameter (mm)<input data-rim type="number" min="1" step="any" placeholder="50"></label><label>Filled line diameter (mm)<input data-fill type="number" min="1" step="any" placeholder="48"></label><label>Target gap (mm)<input data-target type="number" min="0.1" step="any" value="2"></label></div><p data-clearance-result role="status">Enter both measured diameters. Measure across the spool, not around it.</p></section>` : ''}
      ${affiliate ? `<h3>Tackle for this check</h3><ul class="tp-gear">${(mode === 'spool' ? ['station', 'braid', 'backing', 'counter'] : ['leader', 'scissors', 'pliers', 'scale']).map(id => `<li>${link(id, mode)}</li>`).join('')}</ul>` : ''}`;
    const update = () => {
      const result = root.querySelector('.tp-diagnosis-result');
      if (result) {
        const selected = [...root.querySelectorAll('.tp-signs input:checked')].map(el => el.value);
        const rows = failures.filter(([id]) => selected.includes(id));
        result.replaceChildren(...rows.map(([, , advice]) => {
          const p = document.createElement('p'); p.textContent = advice; return p;
        }));
        if (!rows.length) result.textContent = 'Select a visible sign. If none matches, inspect the full line and connection before reuse.';
      }
      const output = root.querySelector('[data-clearance-result]');
      if (output) {
        const result = clearance(...['rim', 'fill', 'target'].map(k => root.querySelector(`[data-${k}]`).value));
        output.textContent = !result ? 'Enter valid, positive diameters and a target smaller than the spool radius.'
          : `Measured gap: ${result.gap.toFixed(2)} mm. ` + (result.overfilled
            ? `Overfill warning: remove ${result.remove.toFixed(2)} mm of radial line depth to reach the target. Recheck the gap under even tension.`
            : 'No overfill against this target. Check the reel instructions, line twist, and tension before use.');
      }
    };
    root.addEventListener('input', update);
    root.addEventListener('change', update);
    const diagnosis = root.querySelector('.tp-diagnosis-result');
    if (diagnosis) diagnosis.textContent = 'Select a visible sign to see the inspection steps.';
    return () => [...root.querySelectorAll('.tp-diagnosis-result, [data-clearance-result]')].map(el => el.textContent).join('\n');
  }
  const api = {clearance, link, mount, gear, failures};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else {
    host.CastwardTackle = api;
    document.querySelectorAll('[data-tackle-prep]').forEach(root => mount(root, root.dataset.tacklePrep));
  }
})(typeof window === 'undefined' ? globalThis : window);
