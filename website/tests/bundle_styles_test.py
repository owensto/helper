import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from bundle_styles import bundle_styles


class BundleStylesTest(unittest.TestCase):
    def test_cascade_fonts_and_content_address(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'assets/fonts').mkdir(parents=True)
            (root / 'assets/a.css').write_text('p {color:red}')
            (root / 'assets/fonts/b.css').write_text('@font-face {src:url(font.woff2)} p {color:blue}')
            original = '<head><link rel="stylesheet" href="/assets/a.css"><link rel="stylesheet" href="/assets/fonts/b.css?v=old"></head><body>Keep this</body>'
            page = root / 'index.html'
            page.write_text(original)
            bundle_styles(root)
            first = page.read_text()
            self.assertEqual(first.count('rel="stylesheet"'), 1)
            css = next((root / 'assets').glob('styles-*.css')).read_text()
            self.assertLess(css.index('color:red'), css.index('color:blue'))
            self.assertIn('url(/assets/fonts/font.woff2)', css)
            self.assertTrue(first.endswith('<body>Keep this</body>'))
            page.write_text(original)
            (root / 'assets/a.css').write_text('p {color:green}')
            bundle_styles(root)
            self.assertNotEqual(first, page.read_text())

    def test_inline_external_and_media_boundaries(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'assets').mkdir()
            (root / 'assets/a.css').write_text('p {color:red}')
            link = '<link rel="stylesheet" href="/assets/a.css">'
            for barrier in ['<style>p {color:blue}</style>', '<link rel="stylesheet" href="https://example.com/map.css">', '<link rel="stylesheet" href="/assets/a.css" media="print">']:
                original = '<head>' + link * 2 + barrier + link * 2 + '</head><body></body>'
                page = root / 'index.html'
                page.write_text(original)
                bundle_styles(root)
                result = page.read_text()
                before, after = result.split(barrier)
                self.assertEqual(before.count('rel="stylesheet"'), 1)
                self.assertEqual(after.count('rel="stylesheet"'), 1)


if __name__ == '__main__':
    unittest.main()
