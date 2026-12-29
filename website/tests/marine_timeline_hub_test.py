"""Verify /data/2026-2030-fishing-and-marine-timeline/ HTML hub, JSON/CSV static datasets, schemas, and site integration."""
import csv
import io
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
sys.path.insert(0, str(ROOT / 'scripts'))
from index_policy import sitemap_entries

ORIGIN = 'https://castward.app'
ROUTE = '/data/2026-2030-fishing-and-marine-timeline/'
JSON_ROUTE = '/data/2026-2030-fishing-and-marine-timeline.json'
CSV_ROUTE = '/data/2026-2030-fishing-and-marine-timeline.csv'
EXPECTED_TITLE = '2026–2030 U.S. Fishing, Marine & Water-Telemetry Timeline (Open Dataset)'
EXPECTED_TITLE_HTML = '2026–2030 U.S. Fishing, Marine &amp; Water-Telemetry Timeline (Open Dataset)'


class MarineTimelineHubTests(unittest.TestCase):
    def test_html_hub_dom_content_and_bridges(self):
        html = (DIST / 'data/2026-2030-fishing-and-marine-timeline/index.html').read_text(encoding='utf-8')
        self.assertIn(f'<title>{EXPECTED_TITLE_HTML}</title>', html)
        self.assertIn(f'<h1>{EXPECTED_TITLE_HTML}</h1>', html)

        # Zero inline affiliate disclosures
        self.assertNotIn('cw-gear-disclosure', html)
        self.assertNotIn('As an Amazon Associate', html)

        # Core 2026-2030 timeline milestones
        for phrase in (
            'Dec 31, 2026',
            'Take Me Fishing',
            'American Sportfishing Association (ASA)',
            'Forward-Facing Sonar (FFS)',
            '55-inch',
            '1-transducer',
            'Hoot-Owl',
            '&gt;68°F',
            'NOAA CO-OPS',
            'NDBC',
            '13,500',
        ):
            self.assertIn(phrase, html)

        # Interactive 20-species matrix controls and all 20 iconic gamefish
        self.assertIn('data-mt-matrix', html)
        self.assertIn('data-mt-temp', html)
        self.assertIn('data-mt-water="freshwater"', html)
        self.assertIn('data-mt-water="saltwater"', html)
        for species_name in (
            'Largemouth Bass',
            'Smallmouth Bass',
            'Walleye',
            'Rainbow Trout',
            'Brown Trout',
            'Black Crappie',
            'Channel Catfish',
            'Blue Catfish',
            'Striped Bass',
            'Redfish (Red Drum)',
            'Speckled Trout (Spotted Seatrout)',
            'Common Snook',
            'Tarpon',
            'Summer Flounder (Fluke)',
            'Mahi-Mahi (Dolphinfish)',
            'Red Snapper',
            'Chinook Salmon (King)',
            'Northern Pike',
            'Muskellunge (Muskie)',
            'Black Sea Bass',
        ):
            self.assertIn(species_name, html)

        # 1-Click Cite This Dataset box (Markdown, HTML <a>, APA) + JSON/CSV download links
        self.assertIn('data-mt-cite', html)
        self.assertIn('data-mt-cite-fmt="markdown"', html)
        self.assertIn('data-mt-cite-fmt="html"', html)
        self.assertIn('data-mt-cite-fmt="apa"', html)
        self.assertIn('data-mt-copy-cite', html)
        self.assertIn(f'href="{JSON_ROUTE}"', html)
        self.assertIn(f'href="{CSV_ROUTE}"', html)

        # Direct bridges to /tools/tide-moon-bite-predictor/, /tools/angler-iq-quiz/, /tools/
        for link in (
            '/tools/tide-moon-bite-predictor/',
            '/tools/angler-iq-quiz/',
            '/tools/',
        ):
            self.assertIn(f'href="{link}"', html)

        # Client JS asset exists
        self.assertTrue((DIST / 'assets/marine-timeline-hub.js').exists())

    def test_structured_data_json_ld(self):
        html = (DIST / 'data/2026-2030-fishing-and-marine-timeline/index.html').read_text(encoding='utf-8')
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        nodes = []
        for b in blocks:
            data = json.loads(b.replace('<\\/', '</'))
            if isinstance(data, dict) and '@graph' in data:
                nodes.extend(data['@graph'])
            elif isinstance(data, dict):
                nodes.append(data)

        types = {n.get('@type') for n in nodes}
        self.assertIn('DataCatalog', types)
        self.assertIn('Dataset', types)
        self.assertIn('WebPage', types)
        self.assertIn('BreadcrumbList', types)
        self.assertIn('FAQPage', types)
        self.assertNotIn('HowTo', types)

        ds = next(n for n in nodes if n.get('@type') == 'Dataset')
        self.assertEqual(ds.get('license'), 'https://creativecommons.org/licenses/by/4.0/')
        self.assertEqual(ds.get('temporalCoverage'), '2026/2030')
        dists = {d.get('encodingFormat'): d.get('contentUrl') for d in ds.get('distribution', [])}
        self.assertEqual(dists.get('application/json'), ORIGIN + JSON_ROUTE)
        self.assertEqual(dists.get('text/csv'), ORIGIN + CSV_ROUTE)

        speakable_pages = [
            n for n in nodes
            if n.get('@type') == 'WebPage' and n.get('speakable', {}).get('@type') == 'SpeakableSpecification'
        ]
        self.assertTrue(speakable_pages, 'Missing WebPage SpeakableSpecification')

        faq_nodes = [n for n in nodes if n.get('@type') == 'FAQPage']
        self.assertEqual(len(faq_nodes), 1)
        self.assertEqual(len(faq_nodes[0]['mainEntity']), 6)

    def test_machine_readable_json_and_csv_files(self):
        json_file = DIST / 'data/2026-2030-fishing-and-marine-timeline.json'
        csv_file = DIST / 'data/2026-2030-fishing-and-marine-timeline.csv'
        self.assertTrue(json_file.is_file())
        self.assertTrue(csv_file.is_file())

        payload = json.loads(json_file.read_text(encoding='utf-8'))
        meta = payload['metadata']
        self.assertEqual(meta['temporal_coverage'], '2026/2030')
        self.assertEqual(meta['license'], 'https://creativecommons.org/licenses/by/4.0/')
        self.assertEqual(meta['canonical_hub_url'], ORIGIN + ROUTE)
        self.assertEqual(meta['json_url'], ORIGIN + JSON_ROUTE)
        self.assertEqual(meta['csv_url'], ORIGIN + CSV_ROUTE)
        self.assertGreaterEqual(len(payload['timeline_milestones']), 8)
        self.assertGreaterEqual(len(payload['species_thermal_current_barometric_matrix']), 18)

        rows = list(csv.DictReader(io.StringIO(csv_file.read_text(encoding='utf-8'))))
        timeline_rows = [r for r in rows if r['record_type'] == 'timeline_milestone']
        species_rows = [r for r in rows if r['record_type'] == 'species_thermal_matrix']
        self.assertEqual(len(timeline_rows), len(payload['timeline_milestones']))
        self.assertEqual(len(species_rows), len(payload['species_thermal_current_barometric_matrix']))
        for r in rows:
            self.assertTrue(r['source_url'].startswith('https://'), r)

    def test_site_discovery_and_protected_chrome(self):
        # Sitemap, RSS, llms.txt, llms-full.txt
        urls = sitemap_entries(DIST)
        self.assertIn(ORIGIN + ROUTE, urls)
        self.assertIn(ORIGIN + ROUTE, (DIST / 'rss.xml').read_text(encoding='utf-8'))
        llms = (DIST / 'llms.txt').read_text(encoding='utf-8')
        llms_full = (DIST / 'llms-full.txt').read_text(encoding='utf-8')
        for u in (ORIGIN + ROUTE, ORIGIN + JSON_ROUTE, ORIGIN + CSV_ROUTE):
            self.assertIn(u, llms)
            self.assertIn(u, llms_full)

        # /tools/ keeps protected title & H1 while linking to the new timeline hub
        tools_html = (DIST / 'tools/index.html').read_text(encoding='utf-8')
        self.assertIn('<title>Fishing Calculators, Charts &amp; Field Tools | Castward</title>', tools_html)
        self.assertIn('<h1 style="margin:10px 0 12px">Free Fishing Calculators, Charts &amp; Field Tools</h1>', tools_html)
        self.assertIn(ROUTE, tools_html)

        # Top-level nav and footer link counts stay identical (7 header, 23 footer)
        home_html = (DIST / 'index.html').read_text(encoding='utf-8')
        header = re.search(r'<header.*?</header>', home_html, re.S).group(0)
        footer = re.search(r'<footer.*?</footer>', home_html, re.S).group(0)
        self.assertEqual(len(re.findall(r'<a\b', header)), 7)
        self.assertEqual(len(re.findall(r'<a\b', footer)), 23)


if __name__ == '__main__':
    unittest.main()
