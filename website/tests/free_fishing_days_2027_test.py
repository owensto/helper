"""Verify /tools/free-fishing-days-2027/, /tools/tide-moon-bite-predictor/embed/, cross-links, and SEO/GEO wiring."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
sys.path.insert(0, str(ROOT / 'scripts'))
from index_policy import sitemap_entries

ROUTE = '/tools/free-fishing-days-2027/'
TIDE_ROUTE = '/tools/tide-moon-bite-predictor/'
TIDE_EMBED_ROUTE = '/tools/tide-moon-bite-predictor/embed/'
TIMELINE_ROUTE = '/data/2026-2030-fishing-and-marine-timeline/'
ORIGIN = 'https://castward.app'


class FreeFishingDays2027Tests(unittest.TestCase):
    def test_50_state_license_finder_dom_schema_and_og(self):
        html = (DIST / 'tools/free-fishing-days-2027/index.html').read_text(encoding='utf-8')
        self.assertIn('<h1>2027 US Non-Resident Fishing License &amp; Free-Fishing-Day Finder</h1>', html)
        self.assertIn('id="weekend-estimator"', html)
        self.assertIn('Calculate Weekend Trip License Cost', html)
        self.assertIn('id="ffd-search"', html)
        self.assertIn('id="ffd-jump-state"', html)
        self.assertIn('id="ffd-region"', html)
        for water in ('all', 'freshwater', 'saltwater', 'both'):
            self.assertIn(f'data-ffd-water="{water}"', html)
        for n in range(1, 7):
            self.assertIn(f'data-ffd-anglers="{n}"', html)

        # Canonical, OG 1200x630 image, twitter card
        self.assertIn(f'<link rel="canonical" href="{ORIGIN + ROUTE}">', html)
        self.assertIn('<meta property="og:image" content="https://castward.app/media/tools/free-fishing-days-2027-og.png">', html)
        self.assertIn('<meta name="twitter:card" content="summary_large_image">', html)
        self.assertTrue((DIST / 'media/tools/free-fishing-days-2027-og.png').is_file())
        self.assertTrue((DIST / 'assets/free-fishing-days-2027.js').is_file())

        # All 50 US states in JSON payload & HTML table
        data_match = re.search(r'<script type="application/json" id="ffd-data">(.*?)</script>', html, re.S)
        self.assertIsNotNone(data_match)
        states = json.loads(data_match.group(1).replace('<\\/', '</'))
        self.assertEqual(len(states), 50)
        for s in states:
            self.assertIsNotNone(s['resAnnual'], s['id'])
            self.assertIsNotNone(s['nrAnnual'], s['id'])
            self.assertIsNotNone(s['nr3Day'], s['id'])
            self.assertTrue(s['authorityUrl'].startswith('https://'), s['id'])
            self.assertTrue(s['buyUrl'].startswith('https://'), s['id'])
            self.assertTrue(s['exemptions'], s['id'])
            self.assertIn(f'data-ffd-row="{s["id"]}"', html)

        # Cross-links to tide predictor & 2026-2030 marine timeline
        self.assertIn(f'href="{TIDE_ROUTE}"', html)
        self.assertIn(f'href="{TIMELINE_ROUTE}"', html)

        # JSON-LD schemas: WebApplication + Dataset + FAQPage + SpeakableSpecification + BreadcrumbList
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        nodes = []
        for b in blocks:
            data = json.loads(b.replace('<\\/', '</'))
            if isinstance(data, dict) and '@graph' in data:
                nodes.extend(data['@graph'])
            elif isinstance(data, dict):
                nodes.append(data)
        types = {n.get('@type') for n in nodes}
        for req in ('WebApplication', 'Dataset', 'FAQPage', 'WebPage', 'BreadcrumbList'):
            self.assertIn(req, types)
        speakable = [
            n for n in nodes
            if n.get('@type') == 'WebPage' and n.get('speakable', {}).get('@type') == 'SpeakableSpecification'
        ]
        self.assertTrue(speakable)

    def test_tide_embed_widget_dofollow_and_cross_links(self):
        tide_html = (DIST / 'tools/tide-moon-bite-predictor/index.html').read_text(encoding='utf-8')
        # Protected title & H1 untouched
        self.assertIn('<title>Tide, Moon &amp; Current Bite Predictor — When Fish Actually Turn On</title>', tide_html)
        self.assertIn('<h1>Tide, Moon &amp; Current Bite Predictor — When Fish Actually Turn On</h1>', tide_html)
        # Embed widget section with dofollow attribution
        self.assertIn('id="embed-widget"', tide_html)
        self.assertIn('Embed Free Tide &amp; Moon Bite Widget on Your Fishing Blog or Club Site', tide_html)
        self.assertIn('data-tmbp-embed-copy', tide_html)
        self.assertIn(ORIGIN + TIDE_EMBED_ROUTE, tide_html)
        embed_section = tide_html.split('id="embed-widget"', 1)[1].split('</section>', 1)[0]
        self.assertIn(ORIGIN + TIDE_ROUTE, embed_section)
        self.assertNotIn('rel="nofollow"', embed_section)
        # Cross-links from tide predictor
        self.assertIn(f'href="{ROUTE}"', tide_html)
        self.assertIn(f'href="{TIMELINE_ROUTE}"', tide_html)

        # Standalone embed route exists, is noindex (not diluting canonical), and has dofollow link back
        embed_html = (DIST / 'tools/tide-moon-bite-predictor/embed/index.html').read_text(encoding='utf-8')
        self.assertIn('content="noindex,follow"', embed_html)
        self.assertIn('data-tide-moon-predictor', embed_html)
        self.assertIn(f'href="{ORIGIN + TIDE_ROUTE}"', embed_html)
        self.assertNotIn('rel="nofollow"', embed_html)

        # Cross-link from 2026-2030 marine timeline
        timeline_html = (DIST / 'data/2026-2030-fishing-and-marine-timeline/index.html').read_text(encoding='utf-8')
        self.assertIn(f'href="{ROUTE}"', timeline_html)

    def test_discovery_sitemap_rss_llms_and_ga4(self):
        urls = sitemap_entries(DIST)
        self.assertIn(ORIGIN + ROUTE, urls)
        self.assertNotIn(ORIGIN + TIDE_EMBED_ROUTE, urls)
        self.assertIn(ORIGIN + ROUTE, (DIST / 'rss.xml').read_text(encoding='utf-8'))

        llms_path = DIST / 'llms.txt'
        llms_bytes = llms_path.read_bytes()
        self.assertLess(len(llms_bytes), 48 * 1024, f'llms.txt exceeded 48 KB: {len(llms_bytes)} bytes')
        llms = llms_bytes.decode('utf-8')
        self.assertIn(ORIGIN + ROUTE, llms)
        self.assertIn(ORIGIN + ROUTE, (DIST / 'llms-full.txt').read_text(encoding='utf-8'))

        # /tools/ keeps protected title & H1 and links to new finder
        tools_html = (DIST / 'tools/index.html').read_text(encoding='utf-8')
        self.assertIn('<title>Fishing Calculators, Charts &amp; Field Tools | Castward</title>', tools_html)
        self.assertIn('<h1 style="margin:10px 0 12px">Free Fishing Calculators, Charts &amp; Field Tools</h1>', tools_html)
        self.assertIn(f'href="{ROUTE}"', tools_html)

        # GA4 non-blocking trust.js intact
        trust_js = (DIST / 'assets/trust.js').read_text(encoding='utf-8')
        self.assertIn('G-4NYGJ2BF32', trust_js)


if __name__ == '__main__':
    unittest.main()
