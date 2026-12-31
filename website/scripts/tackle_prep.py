"""Extend two existing tools without adding routes or changing page headings."""

def install(pages):
    for path, mode, marker in (
        ('/tools/fishing-knots/', 'knots', '<section id="comparison"'),
        ('/tools/fishing-line-spool-calculator/', 'spool', '<section id="comparison"'),
    ):
        page = pages[path]
        panel = ('<section id="tackle-prep"><h2>' +
                 ('Inspect a failed line or knot' if mode == 'knots' else 'Check the 2 mm rim-clearance target') +
                 '</h2><div data-tackle-prep="' + mode + '"></div>'
                 '<noscript><p>Inspect the line for abrasion, the tag for slip, and the hook eye for burrs. '
                 'For a spinning reel, subtract the filled line diameter from the rim diameter, then divide by two. '
                 'Compare this gap with the reel maker’s fill instructions.</p></noscript></section>')
        if marker not in page['body']:
            raise ValueError('Missing tackle tool insertion point: ' + path)
        page['body'] = page['body'].replace(marker, panel + marker, 1)
        page['atlasAssets'] += ('<link rel="stylesheet" href="/assets/tackle-prep.css">'
                                '<script src="/assets/tackle-prep.js" defer></script>')
