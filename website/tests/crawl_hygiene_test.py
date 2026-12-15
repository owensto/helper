"""Excluded pages must not perpetuate excluded discovery paths."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from crawl_hygiene import install, planner_controls


class CrawlHygieneTests(unittest.TestCase):
    def test_excluded_page_keeps_valid_routes_and_drops_held_cards(self):
        pages = {
            '/held/': {'noindex': True, 'modified': '2026-11-01', 'body':
                '<body><h1>Existing trip</h1><main>'
                '<article class="trip-card"><a href="/other/">Other</a></article>'
                '<a href="/species/">Species</a>'
                '<a href="/trips/?q=trout">Find trout</a>'
                '<a href="/plan/?destination=held">Plan this trip</a>'
                '</main></body>'},
            '/other/': {'noindex': True, 'body': ''},
            '/plan/': {'noindex': True, 'body': ''},
            '/species/': {'body': '<h1>Species</h1>'},
        }
        install(pages)
        page = pages['/held/']
        body = planner_controls(page['body'])
        self.assertNotIn('href="/other/"', body)
        self.assertNotIn('trip-card', body)
        self.assertIn('href="/species/"', body)
        self.assertIn('href="/trips/#q=trout"', body)
        self.assertIn('formaction="/plan/#destination=held"', body)
        self.assertIn('Plan this trip</button>', body)
        self.assertTrue(page['noindex'])
        self.assertEqual(page['modified'], '2026-11-01')
        self.assertEqual(pages['/species/']['body'], '<h1>Species</h1>')

    def test_redirect_body_remains_intact(self):
        pages = {'/old/': {'redirectTo': '/new/', 'body': '<a href="/new/">Continue</a>'}}
        original = pages['/old/']['body']
        install(pages)
        self.assertEqual(pages['/old/']['body'], original)

    def test_species_instruction_requires_a_remaining_trip_link(self):
        instruction = ' Open a trip for its species sources, access and season details.'
        for held in (True, False):
            with self.subTest(trip_held=held):
                pages = {
                    '/species/test/': {'noindex': True, 'body':
                        '<p>Find this fish at the waters below.' + instruction + '</p>'
                        '<a href="/trips/test/">Test water</a>'},
                    '/trips/test/': {'noindex': held, 'body': ''},
                }
                install(pages)
                self.assertEqual(instruction in pages['/species/test/']['body'], not held)


if __name__ == '__main__':
    unittest.main()
