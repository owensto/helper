"""Apply final route policy to browser discovery feeds, after holds and redirects."""
import hashlib
import json
import re
from urllib.parse import urlsplit


def install(pages, root):
    assets = root / 'dist/assets'
    stats = {}

    def eligible(url):
        parsed = urlsplit(url)
        if parsed.netloc or parsed.query or not parsed.path.startswith('/'):
            return False
        page = pages.get(parsed.path)
        return page is not None and not page.get('noindex') and not page.get('redirectTo')

    for pattern in ('atlas-data-*.json', 'atlas-gl-data-*.json', 'search-index.json'):
        for source in sorted(assets.glob(pattern)):
            data = json.loads(source.read_text())
            records = data['trips'] if isinstance(data, dict) else data
            kept = [row for row in records if eligible(row.get('path', row.get('url', '')))]
            stats[source.name.split('-data-')[0] if isinstance(data, dict) else 'search'] = {
                'before': len(records), 'after': len(kept), 'removed': len(records) - len(kept)}
            if isinstance(data, dict):
                data['trips'] = kept
            else:
                data = kept
            payload = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
            if source.name == 'search-index.json':
                source.write_text(payload)
                continue
            prefix = source.name.split('-data-')[0] + '-data-'
            target = assets / (prefix + hashlib.sha256(payload.encode()).hexdigest()[:12] + '.json')
            target.write_text(payload)
            if target != source:
                for page in pages.values():
                    for field in ('body', 'atlasAssets'):
                        if field in page:
                            page[field] = page[field].replace('/assets/' + source.name, '/assets/' + target.name)
                source.unlink()
            if prefix == 'atlas-gl-data-':
                pages['/atlas/']['body'] = re.sub(
                    r'(<p class="atlas-result-count" role="status">)\d+( trips</p>)',
                    lambda match: match[1] + str(len(kept)) + match[2], pages['/atlas/']['body'])
    return stats
