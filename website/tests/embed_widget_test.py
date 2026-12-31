"""Verify 1-click embeddable HTML widgets on unprotected Castward tool pages."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from affiliate_expansion import install, EXTRA_EMBED_PATHS


class EmbedWidgetTests(unittest.TestCase):
    def test_unprotected_tool_gets_one_click_copy_and_dofollow_embed(self):
        pages = {
            '/tools/': {'title': 'Fishing tools | Castward', 'body': '<main><h1>Tools</h1></main>'},
            '/tools/fishing-drag-calculator/': {
                'title': 'Fishing Reel Drag Calculator | Castward',
                'body': '<main><h1>Drag</h1></main>',
            },
            '/fishing-licenses/non-resident-prices/': {
                'title': 'Non-Resident Fishing License Prices | Castward',
                'body': '<main><h1>Non-Resident Prices</h1></main>',
            },
            '/fishing-licenses/free-fishing-days/': {
                'title': 'Free Fishing Days 2027 by State | Castward',
                'body': '<main><h1>Free Fishing Days</h1></main>',
            },
            '/tools/fishing-calendar/': {
                'title': 'Fishing Calendar | Castward',
                'body': '<main><h1>Calendar</h1></main>',
            },
            '/tools/held-tool/': {
                'title': 'Held Tool | Castward',
                'noindex': True,
                'body': '<main><h1>Held</h1></main>',
            },
        }
        install(pages, 'mediaatlas08-20')
        drag = pages['/tools/fishing-drag-calculator/']['body']
        self.assertIn('cw-embed-box', drag)
        self.assertIn('cw-embed-copy', drag)
        self.assertIn('Copy embed HTML', drag)
        self.assertIn('https://castward.app/tools/fishing-drag-calculator/', drag)
        self.assertNotIn('rel="nofollow"', drag.split('cw-embed-box', 1)[1])
        self.assertNotIn('cw-embed-box', pages['/tools/']['body'])
        for extra in EXTRA_EMBED_PATHS:
            body = pages[extra]['body']
            self.assertIn('cw-embed-box', body)
            self.assertIn('https://castward.app' + extra, body)
            self.assertNotIn('rel="nofollow"', body.split('cw-embed-box', 1)[1])
        calendar = pages['/tools/fishing-calendar/']['body']
        self.assertIn('cw-embed-box', calendar)
        self.assertIn('cw-share-bar', calendar)
        self.assertIn('Share result / Copy link', calendar)
        self.assertIn('Share on Reddit', calendar)
        self.assertIn('Share on X', calendar)
        self.assertIn('Copy citation', calendar)
        share_chunk = calendar.split('cw-share-bar', 1)[1].split('cw-embed-box', 1)[0]
        self.assertNotIn('<a ', share_chunk)
        self.assertNotIn('href=', share_chunk)
        self.assertIn('https://castward.app/tools/fishing-calendar/', calendar)
        self.assertNotIn('cw-embed-box', pages['/tools/held-tool/']['body'])
        self.assertNotIn('cw-share-bar', pages['/tools/held-tool/']['body'])


if __name__ == '__main__':
    unittest.main()
