"""Combine local stylesheets without changing their cascade order."""
import hashlib
import re
from urllib.parse import urljoin, urlsplit


def bundle_styles(dist):
    # Inline styles and external stylesheets remain cascade boundaries.
    tokens = re.compile(r'<style\b[^>]*>.*?</style>|<link\b[^>]*>', re.S | re.I)
    attrs = re.compile(r'([\w-]+)="([^"]*)"')
    css_urls = re.compile(r'url\(\s*([\'"]?)([^\s)]+?)\1\s*\)')
    cache = {}

    def bundle(paths):
        key = tuple(paths)
        if key not in cache:
            chunks = []
            for path in paths:
                css = (dist / path.lstrip('/')).read_text()
                # A bundle lives in /assets/, but a source can live deeper.
                def absolute(match):
                    value = match.group(2)
                    if value.startswith(('/', '#', 'data:')) or urlsplit(value).scheme:
                        return match.group(0)
                    return 'url(' + match.group(1) + urljoin(path, value) + match.group(1) + ')'
                chunks.append('/* ' + path + ' */\n' + css_urls.sub(absolute, css))
            text = compact_css('\n'.join(chunks))
            name = 'styles-' + hashlib.sha256(text.encode()).hexdigest()[:16] + '.css'
            (dist / 'assets' / name).write_text(text)
            cache[key] = '<link rel="stylesheet" href="/assets/' + name + '">'
        return cache[key]

    for page in dist.rglob('*.html'):
        text = page.read_text()
        head, sep, body = text.partition('</head>')
        if not sep:
            continue
        edits, group = [], []

        def flush():
            if len(group) > 1:
                for match, _ in group[:-1]:
                    edits.append((match.start(), match.end(), ''))
                match, _ = group[-1]
                edits.append((match.start(), match.end(), bundle([p for _, p in group])))
            group.clear()

        for match in tokens.finditer(head):
            if match.group(0).lower().startswith('<style'):
                flush()
                continue
            data = dict(attrs.findall(match.group(0)))
            if data.get('rel') != 'stylesheet':
                continue
            path = urlsplit(data.get('href', '')).path
            source = dist / path.lstrip('/')
            if (data.get('href', '').startswith('/assets/') and source.is_file()
                    and set(data) <= {'rel', 'href'}
                    and not re.search(r'@(?:import|charset)\b', source.read_text(), re.I)):
                group.append((match, path))
            else:
                flush()
        flush()
        for start, end, replacement in sorted(edits, reverse=True):
            head = head[:start] + replacement + head[end:]
        if edits:
            page.write_text(head + sep + body)


def compact_css(text):
    """Remove comments and redundant whitespace, retaining strings and escapes."""
    # Keep whitespace separators: removing them could change selectors or calc().
    token = re.compile(r'''"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|/\*.*?\*/|\\.|\s+''', re.S)
    def replace(match):
        value = match.group(0)
        if value.startswith(('"', "'", '\\')):
            return value
        return ' '
    return token.sub(replace, text).strip()
