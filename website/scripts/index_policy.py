"""One content contract for trip eligibility, rendered metadata and sitemaps."""
from collections import Counter
from html import escape, unescape
from pathlib import Path
from urllib.parse import urlsplit
import json
import re
import xml.etree.ElementTree as ET

NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'
VERIFIED = {'reviewed-source', 'existing-source-linked'}


def words(text):
    return re.findall(r"\b[\w]+(?:[’'-][\w]+)*\b", unescape(re.sub('<[^>]*>', ' ', text)))


def valid_source(url):
    p = urlsplit(url)
    return p.scheme in {'http', 'https'} and bool(p.netloc)


def description(trip):
    if trip.get('localDescription'):
        return '\n\n'.join(trip['localDescription']['paragraphs'])
    # Retain original local articles. Shared preparation modules are not descriptions.
    if trip.get('contentTier') == 'detailed-guide':
        return '\n\n'.join(s['text'] for s in trip['sections'])
    return ''


def description_key(trip):
    text = description(trip).casefold()
    for label in [trip.get('place', ''), trip.get('country', ''), trip.get('state', '')]:
        if label:
            text = text.replace(label.casefold(), ' place ')
    return ' '.join(words(text))


def evaluate(trip, species, duplicate=False):
    ids = {t['speciesId'] for t in trip.get('speciesEvidence', [])
           if t.get('status') in VERIFIED
           and species.get(t['speciesId'], {}).get('taxonType') == 'species'
           and any(valid_source(u) for u in t.get('sourceUrls', []))}
    count = len(words(description(trip)))
    path = trip.get('canonicalPath', '')
    canonical = path.startswith('/') and not path.startswith('//') and path.endswith('/') and not urlsplit(path).query and not urlsplit(path).fragment
    reasons = []
    if len(ids) < 2:
        reasons.append(f'Only {len(ids)} verified individual target species with source links; at least 2 required')
    if not trip.get('season', '').strip():
        reasons.append('Season section missing')
    if count < 120:
        reasons.append(f'Water-specific description has {count} words; at least 120 required')
    if duplicate:
        reasons.append('Water-specific description duplicates another trip after place-name normalization')
    if not canonical:
        reasons.append('Canonical URL path missing or invalid')
    return {'eligible': not reasons, 'verifiedSpeciesIds': sorted(ids),
            'descriptionWords': count, 'seasonSection': bool(trip.get('season', '').strip()),
            'canonicalPath': path, 'reasons': reasons}


def compile_into(trips, root):
    species = {s['id']: s for s in json.loads((root / 'src/species-catalog.json').read_text())['species']}
    local = json.loads((root / 'src/trip-descriptions.json').read_text())['trips']
    for trip in trips:
        if trip['id'] in local:
            record = local[trip['id']]
            assert record['place'] == trip['place'], trip['id']
            assert record['sourceUrls'] and all(valid_source(u) for u in record['sourceUrls']), trip['id']
            assert set(record['sourceUrls']) <= ({u for t in trip['speciesEvidence'] for u in t['sourceUrls']} | set(trip.get('speciesResearchUrls', []))), trip['id']
            trip['localDescription'] = record
            if record.get('season'):
                trip['season'] = record['season']
    counts = Counter(description_key(t) for t in trips if description(t))
    for trip in trips:
        assessment = evaluate(trip, species, counts[description_key(trip)] > 1)
        trip['indexAssessment'] = assessment
        trip['indexEligible'] = assessment['eligible']


def install(pages, trips, origin, dist):
    audit = []
    for trip in trips:
        path = trip['canonicalPath']
        page = pages[path]
        assessment = dict(trip['indexAssessment'])
        assessment['reasons'] = list(assessment['reasons'])
        if not origin:
            assessment['reasons'].append('Production canonical origin is not configured')
        if page.get('redirectTo'):
            assessment['reasons'].append('Trip route redirects to another URL')
        if path == '/north-america/canada/british-columbia/fraser-river-lower-reach-sturgeon-fishing/':
            page['body'] = re.sub(r'(<h1[^>]*>.*?</h1>\s*<p[^>]*>.*?</p>)', r'\1<p>Check the <a href="/trip-types/fraser-white-sturgeon/">Fraser River catch and release sturgeon rules and licences</a> before you choose a reach.</p>', page['body'], count=1, flags=re.S)
        # Render the description separately from shared gear modules and navigation.
        local = trip.get('localDescription')
        if local:
            module = '<section class="wrap prose-block" id="local-water-description"><h2>What should you know before this trip?</h2>'
            module += '<p class="small">Updated ' + escape(local['reviewed']) + '</p>'
            if local.get('answerFirst'):
                page['body'], replaced = re.subn(r'(<h1[^>]*>.*?</h1>)\s*<p[^>]*>.*?</p>', lambda m: m[1] + '<p>' + escape(local['paragraphs'][0]) + '</p>', page['body'], count=1, flags=re.S)
                assert replaced == 1, trip['id']
                module += '<div class="field-table-scroll"><table><thead><tr><th>Trip choice</th><th>What to check</th><th>Source / checked</th></tr></thead><tbody>'
                for (label, detail), source_index in zip(local['facts'], local['factSources'], strict=True):
                    url = local['sourceUrls'][source_index]
                    module += '<tr><th scope="row">' + escape(label) + '</th><td>' + escape(detail) + '</td><td><a href="' + escape(url, quote=True) + '">Source</a> · ' + escape(local['reviewed']) + '</td></tr>'
                module += '</tbody></table></div><link rel="stylesheet" href="/assets/field-reference.css">'
            module += ''.join('<p>' + escape(p) + '</p>' for p in local['paragraphs'][1 if local.get('answerFirst') else 0:])
            module += '<script type="application/ld+json">' + json.dumps({
                '@context': 'https://schema.org', '@type': 'Article',
                'headline': trip['title'], 'mainEntityOfPage': origin + path,
                'dateModified': local['reviewed'],
                'author': {'@type': 'Organization', 'name': 'Castward', 'url': origin + '/about/'},
                'citation': local['sourceUrls'],
            }).replace('</', '<\\/') + '</script>'
            if local.get('facts') and not local.get('answerFirst'):
                module += '<h3>What should you check before the trip?</h3><dl>' + ''.join('<dt>' + escape(k) + '</dt><dd>' + escape(v) + '</dd>' for k, v in local['facts']) + '</dl>'
            faq_items = []
            for raw_faq in (local.get('faq') or local.get('faqs') or []):
                if isinstance(raw_faq, dict):
                    q, a = raw_faq.get('q', ''), raw_faq.get('a', '')
                else:
                    q, a = raw_faq[0], raw_faq[1]
                if q and a:
                    faq_items.append((q, a))
            if faq_items:
                module += '<h3>Frequently asked questions</h3>'
                module += ''.join('<details><summary>' + escape(q) + '</summary><p>' + escape(a) + '</p></details>' for q, a in faq_items)
                module += '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq_items]}).replace('</', '<\\/') + '</script>'
            module += '<details><summary>Sources (' + str(len(local['sourceUrls'])) + ')</summary><p class="small">' + ' · '.join(
                '<a href="' + escape(u, quote=True) + '">Source ' + str(i) + '</a>'
                for i, u in enumerate(local['sourceUrls'], 1)) + '</p></details></section>'
            marker = '<section class="wrap profile-species"'
            assert marker in page['body'], trip['id']
            page['body'] = page['body'].replace(marker, module + marker, 1)
            page['modified'] = max(page.get('modified', ''), local['reviewed'])
        # The same season text is rendered by both the regular and long-guide paths.
        if not re.search(r'<h[23][^>]*>[^<]*(?:When|Season|season)', page['body']):
            assessment['reasons'].append('Season section is absent from the rendered page')
        assessment['eligible'] = not assessment['reasons']
        page['noindex'] = not assessment['eligible']
        page['indexAssessment'] = assessment
        audit.append({'id': trip['id'], 'place': trip['place'], **assessment})
    (dist / 'index-audit.json').write_text(json.dumps(audit, indent=2) + '\n')


def write_sitemaps(dist, pages, origin, reviewed, limit=1000):
    entries = [(p, x) for p, x in sorted(pages.items()) if not x['noindex'] and not x.get('redirectTo')]
    us_licences = [(p, x) for p, x in entries if p.startswith('/fishing-licenses/us-')]
    entries = [(p, x) for p, x in entries if not p.startswith('/fishing-licenses/us-')]
    chunks = [entries[i:i + limit] for i in range(0, len(entries), limit)] or [[]]
    named = [(f'sitemap-{i}.xml', chunk) for i, chunk in enumerate(chunks, 1)]
    if us_licences:
        named.append(('sitemap-us-licences.xml', us_licences))
    if len(named) == 1:
        named[0] = ('sitemap.xml', named[0][1])
    for name, chunk in named:
        tree = ET.Element('urlset', xmlns=NS)
        for path, page in chunk:
            row = ET.SubElement(tree, 'url')
            ET.SubElement(row, 'loc').text = origin + path
            ET.SubElement(row, 'lastmod').text = page.get('modified', reviewed)
        ET.ElementTree(tree).write(dist / name, encoding='utf-8', xml_declaration=True)
    if len(named) > 1:
        tree = ET.Element('sitemapindex', xmlns=NS)
        for name, chunk in named:
            row = ET.SubElement(tree, 'sitemap')
            ET.SubElement(row, 'loc').text = origin + '/' + name
            ET.SubElement(row, 'lastmod').text = max((p.get('modified', reviewed) for _, p in chunk), default=reviewed)
        ET.ElementTree(tree).write(dist / 'sitemap.xml', encoding='utf-8', xml_declaration=True)


def sitemap_entries(dist):
    """Read either sitemap form; shared by release checks and IndexNow preparation."""
    root = ET.parse(Path(dist) / 'sitemap.xml').getroot()
    if root.tag.endswith('sitemapindex'):
        result = {}
        for loc in root.findall('{*}sitemap/{*}loc'):
            child = ET.parse(Path(dist) / urlsplit(loc.text).path.lstrip('/')).getroot()
            result.update({u.find('{*}loc').text: u.findtext('{*}lastmod') for u in child})
        return result
    return {u.find('{*}loc').text: u.findtext('{*}lastmod') for u in root}
