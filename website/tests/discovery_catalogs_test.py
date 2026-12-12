"""Discovery feeds must use the final route policy, including late search holds."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from discovery_catalogs import install


class DiscoveryCatalogTests(unittest.TestCase):
    def test_late_holds_redirects_missing_and_query_routes_do_not_reach_browser(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            assets = root / 'dist/assets'
            assets.mkdir(parents=True)
            pages = {'/good/': {}, '/held/': {'noindex': True},
                     '/alias/': {'redirectTo': '/good/'}, '/lingo/': {}}
            rows = [{'path': path, 'name': path} for path in
                    ['/good/', '/held/', '/alias/', '/missing/', '/good/?q=x', '//other.test/good/']]
            names = []
            for prefix in ['atlas', 'atlas-gl']:
                payload = json.dumps({'trips': rows})
                name = prefix + '-data-' + hashlib.sha256(payload.encode()).hexdigest()[:12] + '.json'
                (assets / name).write_text(payload)
                names.append(name)
            pages['/atlas/'] = {'body': '<p class="atlas-result-count" role="status">6 trips</p>' +
                               ''.join('/assets/' + name for name in names), 'title': 'Keep title', 'modified': '2026-12-01'}
            search = [{'url': row['path']} for row in rows] + [{'url': '/lingo/#term'}]
            (assets / 'search-index.json').write_text(json.dumps(search))
            install(pages, root)
            for prefix in ['atlas', 'atlas-gl']:
                file, = assets.glob(prefix + '-data-*.json')
                self.assertEqual(json.loads(file.read_text())['trips'], rows[:1])
                self.assertIn(hashlib.sha256(file.read_bytes()).hexdigest()[:12], file.name)
                self.assertIn('/assets/' + file.name, pages['/atlas/']['body'])
            self.assertEqual(json.loads((assets / 'search-index.json').read_text()),
                             [{'url': '/good/'}, {'url': '/lingo/#term'}])
            self.assertIn('>1 trips</p>', pages['/atlas/']['body'])
            self.assertEqual(pages['/atlas/']['title'], 'Keep title')
            self.assertEqual(pages['/atlas/']['modified'], '2026-12-01')
            before = {p.name: p.read_bytes() for p in assets.iterdir()}
            install(pages, root)
            self.assertEqual(before, {p.name: p.read_bytes() for p in assets.iterdir()})


if __name__ == '__main__':
    unittest.main()
