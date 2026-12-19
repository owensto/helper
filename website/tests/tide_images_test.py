"""Unit tests for Wave 16 coastal state tide hub hero images."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import tide_images as TI


class TideImagesTest(unittest.TestCase):
    def test_tide_state_figures_render_with_real_assets(self):
        data = json.loads((ROOT / 'src/tide-images.json').read_text())['images']
        self.assertGreaterEqual(len(data), 12)
        for slug, pic in data.items():
            html = TI.tide_state_figure(slug)
            self.assertIn('class="tide-state-figure"', html)
            self.assertIn(pic['src'], html)
            for rel, _ in pic['srcset']:
                asset = ROOT / 'public' / rel.lstrip('/')
                self.assertTrue(asset.exists(), f'Missing asset {asset}')

    def test_unknown_state_returns_empty(self):
        self.assertEqual(TI.tide_state_figure('nonexistent-state'), '')


if __name__ == '__main__':
    unittest.main()
