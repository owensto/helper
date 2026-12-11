"""Render a chart comparison from the guide's visible, sourced table."""
import json
import re


def render(rows):
    data = []
    for name, girth, inseam, foot in rows:
        ranges = [list(map(float, re.findall(r'\d+(?:\.\d+)?', value)))
                  for value in (girth, inseam, foot)]
        assert all(len(r) == 2 for r in ranges)
        data.append(dict(name=name, maker=name.split()[0], girth=ranges[0],
                         inseam=ranges[1], foot=ranges[2]))
    fields = ''.join('<label for="wf-'+key+'">'+label+'<input id="wf-'+key+'" name="'+key+'" type="number" min="0.01" step="any" inputmode="decimal" required></label>'
                     for key, label in [('chest', 'Chest'), ('waist', 'Waist'), ('hips', 'Hips'), ('inseam', 'Inseam'), ('foot', 'US men’s shoe size')])
    return '''<div class="wader-fit" id="wader-fit">
<link rel="stylesheet" href="/assets/wader-fit.css">
<form id="wader-fit-form"><div class="wf-grid">
<label for="wf-maker">Maker<select id="wf-maker" name="maker"><option>Simms</option><option>Orvis</option></select></label>
<label for="wf-unit">Body measurement unit<select id="wf-unit" name="unit"><option value="in">Inches</option><option value="cm">Centimeters</option></select></label>
'''+fields+'''</div><p id="wf-method">Simms inseam: measure from crotch to floor. Foot size always uses US men’s shoe sizing.</p>
<button class="btn" type="submit">Check selected rows</button> <button class="btn" type="reset">Clear measurements</button></form>
<div id="wf-result" role="status" aria-live="polite"><p>Enter all five measurements to compare the selected rows.</p></div>
<p>Largest girth = the greatest of chest, waist and hips. Centimeters ÷ 2.54 = inches. Values stay on this page and clear on reload. No size is selected automatically.</p>
<noscript><p>JavaScript is off. Use your largest girth and compare all three columns in the table below.</p></noscript>
<script id="wf-rows" type="application/json">'''+json.dumps(data).replace('<', '\\u003c')+'''</script>
<script src="/assets/wader-fit.js" defer></script>
<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebApplication","name":"Wader measurement checker","applicationCategory":"UtilitiesApplication","operatingSystem":"Any","isAccessibleForFree":true,"description":"Compare largest girth, inseam and US men's shoe size with six selected men's stockingfoot wader chart rows. Body measurements accept inches or centimeters."}</script></div>'''
