"""Editorial illustrations for individual guides. Keep generated navigation unchanged."""
import json
from pathlib import Path
from shutil import copyfile

# Insert before a known section so a template change cannot silently drop a plate.
SPECIES = '<section id="where-to-fish">'
REGION = '<section class="section library-section">'
PLATES = {
    '/species/striped-bonito/': (
        SPECIES, 'striped-bonito', 'Striped bonito with dark stripes above the lateral line and small finlets ahead of the tail.',
        'Photograph the whole flank. Compare the long stripes on this bonito with the broken lines and spots on a <a href="/species/little-tunny/">little tunny</a>.'),
    '/species/starry-smooth-hound/': (
        SPECIES, 'starry-smooth-hound', 'Starry smooth-hound with pale spots on the back and two prominent dorsal fins.',
        'The white spots can be faint. Include both dorsal fins in your photo so you can compare their relative sizes with those of a <a href="/species/copper-shark/">copper shark</a>.'),
    '/north-america/united-states/regions/alaska/': (
        REGION, 'alaska', 'Alaska fishing waters from an inland salmon river to a coastal reef and the open shelf.',
        'For a Bering Sea catch, record the depth and photograph the dorsal fin. The <a href="/species/gray-rockfish/">gray rockfish identification guide</a> shows which spines to count.'),
    '/continents/europe/regions/alpine-adriatic/': (
        REGION, 'alpine-adriatic', 'Alpine headwaters, a valley lake and the Adriatic coast shown as three distinct fishing settings.',
        'Choose a water first. Use the <a href="/tools/fishing-calendar/">fishing calendar</a> to compare dates, then check the open season with the local permit office.'),
    '/tools/tide-moon-bite-predictor/': (
        '<section id="embed-widget"', 'tidal-cycle', 'A tide height curve rises on a flood tide and falls on an ebb tide. Current reversals can occur at different times.',
        'The curve shows water height. For current speed and slack water, check a current prediction for the channel you plan to fish.'),
}


def install(pages, root, dist, origin):
    folder = Path('media/field')
    (dist / folder).mkdir(parents=True, exist_ok=True)
    for route, (marker, slug, alt, caption) in PLATES.items():
        asset = folder / (slug + '.svg')
        copyfile(root / asset, dist / asset)
        url = (origin or 'https://castward.app') + '/' + str(asset)
        schema = {'@context': 'https://schema.org', '@type': 'ImageObject',
                  'name': pages[route]['title'], 'description': alt, 'url': url,
                  'contentUrl': url, 'encodingFormat': 'image/svg+xml',
                  'width': 960, 'height': 360}
        figure = (
            '<figure style="max-width:960px;margin:1.5rem auto;padding:0 1rem">'
            f'<img src="/{asset}" width="960" height="360" loading="lazy" alt="{alt}" '
            'style="display:block;width:100%;height:auto;border-radius:14px">'
            f'<figcaption style="margin-top:.6rem">{caption}</figcaption></figure>'
            f'<script type="application/ld+json">{json.dumps(schema)}</script>'
        )
        insert(pages[route], marker, figure)

    insert(pages['/species/blue-rockfish/'], SPECIES,
           '<p>Before a trip to the California coast, check the '
           '<a href="/fishing-licenses/us-california/">California fishing licence guide</a> '
           'for the licence and ocean validation that apply to your launch area.</p>')


def insert(page, marker, fragment):
    before, found, after = page['body'].partition(marker)
    if not found:
        raise ValueError('Missing field guide section in ' + page['title'])
    page['body'] = before + fragment + found + after
