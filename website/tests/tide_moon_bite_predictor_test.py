"""Verify /tools/tide-moon-bite-predictor/ HTML, schema, physics config, and site integration."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
sys.path.insert(0, str(ROOT / 'scripts'))
from index_policy import sitemap_entries

ROUTE = '/tools/tide-moon-bite-predictor/'
ORIGIN = 'https://castward.app'


class TideMoonBitePredictorTests(unittest.TestCase):
    def test_rendered_page_dom_and_schema(self):
        html = (DIST / 'tools/tide-moon-bite-predictor/index.html').read_text(encoding='utf-8')
        self.assertIn('<title>Tide, Moon &amp; Current Bite Predictor — When Fish Actually Turn On</title>', html)
        self.assertIn('<h1>Tide, Moon &amp; Current Bite Predictor — When Fish Actually Turn On</h1>', html)
        self.assertIn('data-tide-moon-predictor', html)
        self.assertIn('data-tmbp-download', html)
        self.assertIn('Download 1200×630 PNG Bite Card', html)
        self.assertIn('data-tmbp-copy', html)
        self.assertIn('Copy Fishing Group-Chat / Reddit Verdict', html)
        self.assertIn('id="tmbp-card-canvas" width="1200" height="630"', html)

        # Verify all 4 one-click presets
        for preset in (
            'Full Moon Outgoing Blitz',
            'Dead Slack Noon Grind',
            'Pre-Storm Barometer Drop',
            'Cold-Front Bluebird Lockjaw',
        ):
            self.assertIn(preset, html)

        # Verify all 5 funny verdicts
        for verdict in (
            'Ocean Drive-Thru Open — Cancel Work',
            'Dinner Bell Ringing — Tie On Moving Bait',
            'Picky Biter Window — Slow Down &amp; Match Hatch',
            'Grind Mode — Finesse or Stay Home',
            'Swimming Pool Mode — Bring Extra Snacks',
        ):
            self.assertIn(verdict, html)

        # Verify cross-links to live existing tools
        for link in (
            '/tools/angler-iq-quiz/',
            '/tools/fishing-calendar/',
            '/tools/fishing-drag-calculator/',
        ):
            self.assertIn(f'href="{link}"', html)

        # Verify JSON-LD schemas
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        nodes = []
        for b in blocks:
            data = json.loads(b.replace('<\\/', '</'))
            if isinstance(data, dict) and '@graph' in data:
                nodes.extend(data['@graph'])
            elif isinstance(data, dict):
                nodes.append(data)

        types = {n.get('@type') for n in nodes}
        self.assertIn('WebApplication', types)
        self.assertIn('Article', types)
        self.assertIn('WebPage', types)
        self.assertIn('FAQPage', types)
        self.assertNotIn('HowTo', types)

        speakable_pages = [
            n for n in nodes
            if n.get('@type') == 'WebPage' and n.get('speakable', {}).get('@type') == 'SpeakableSpecification'
        ]
        self.assertTrue(speakable_pages, 'Missing WebPage SpeakableSpecification')

        faq_nodes = [n for n in nodes if n.get('@type') == 'FAQPage']
        self.assertEqual(len(faq_nodes[0]['mainEntity']), 6)

    def test_site_integrations_and_protected_tools_hub(self):
        self.assertTrue((DIST / 'assets/tide-moon-bite-predictor.js').exists())

        # /tools/ hub keeps protected <title> and <h1> while indexing the new tool
        tools_html = (DIST / 'tools/index.html').read_text(encoding='utf-8')
        self.assertIn('<title>Fishing Calculators, Charts &amp; Field Tools | Castward</title>', tools_html)
        self.assertIn('<h1 style="margin:10px 0 12px">Free Fishing Calculators, Charts &amp; Field Tools</h1>', tools_html)
        self.assertIn(ROUTE, tools_html)

        # Sitemap, RSS, llms.txt, llms-full.txt
        urls = sitemap_entries(DIST)
        self.assertIn(ORIGIN + ROUTE, urls)
        self.assertIn(ORIGIN + ROUTE, (DIST / 'rss.xml').read_text(encoding='utf-8'))
        self.assertIn(ORIGIN + ROUTE, (DIST / 'llms.txt').read_text(encoding='utf-8'))
        self.assertIn(ORIGIN + ROUTE, (DIST / 'llms-full.txt').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
