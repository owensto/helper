from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import json
ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'dist'
class Parser(HTMLParser):
    def __init__(self):super().__init__();self.h1=0;self.links=[];self.desc=False;self.captures=0;self.capture_tags=[];self.in_capture=False;self.ids=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'):self.ids.append(a['id'])
        if tag=='form' and 'data-email-capture' in a:
            self.captures+=1
            self.in_capture=True
        if self.in_capture:self.capture_tags.append((tag,a))
        if tag=='h1':self.h1+=1
        if tag=='a':self.links.append(a.get('href',''))
        if tag=='meta' and a.get('name')=='description' and a.get('content'):self.desc=True
    def handle_endtag(self,tag):
        if tag=='form':self.in_capture=False
manifest=json.loads((DIST/'route-manifest.json').read_text());fail=[]
alias=manifest.get('/tools/best-fishing-times/',{})
assert alias.get('noindex') and alias.get('redirectTo')=='/tools/tide-moon-bite-predictor/','Best-times entry must reuse the existing tool without a new indexable page'
DISCLOSURE_TEXT=('cw-gear-disclosure','As an Amazon Associate','earn a commission from','earn from qualifying purchases')
for route in manifest:
    target=DIST/(route.strip('/')+'/index.html' if route!='/' else 'index.html')
    html=target.read_text()
    p=Parser();p.feed(html)
    capture_expected=not manifest[route].get('redirectTo') and (route=='/' or route.startswith(('/tools/','/guides/')))
    if p.captures!=int(capture_expected):fail.append(f'{route}: incorrect email capture count {p.captures}')
    if capture_expected:
        tags=p.capture_tags
        def has(tag,**attrs):return any(t==tag and all(k in a and (v is None or a[k]==v) for k,v in attrs.items()) for t,a in tags)
        if not has('input',name='email',type='email',required=None,autocomplete='email'):fail.append(f'{route}: missing accessible email input')
        if not has('label',**{'for':'cw-email-address'}):fail.append(f'{route}: missing email label')
        if not has('input',name='company_fax',tabindex='-1',autocomplete='off') or not has('div',hidden=None):fail.append(f'{route}: missing hidden honeypot')
        if not has('fieldset',disabled=None):fail.append(f'{route}: native submission must stay disabled without JavaScript')
        if not has('p',role='status',**{'aria-live':'polite','aria-atomic':'true'}):fail.append(f'{route}: missing live feedback')
        if 'Weekly Castward bite windows, knot charts, and rig updates. Unsubscribe anytime.' not in html:fail.append(f'{route}: missing consent text')
        if 'Email Me the Solunar Bite &amp; Rig Cheat Sheet' not in html:fail.append(f'{route}: missing email CTA')
        for ident in ('cw-email-heading','cw-email-address','cw-email-consent','cw-email-fax'):
            if p.ids.count(ident)!=1:fail.append(f'{route}: duplicate or missing capture ID {ident}')
    if p.h1!=1:fail.append(f'{route}: expected one H1, got {p.h1}')
    if not p.desc:fail.append(f'{route}: missing description')
    if 'id="embed-trip-table"' in html and p.ids.count('trip-table')!=1:
        fail.append(f'{route}: missing or duplicate licence Dataset target #trip-table')
    if route!='/affiliate-disclosure/' and any(text in html for text in DISCLOSURE_TEXT):
        fail.append(f'{route}: inline affiliate disclosure leak (disclosure belongs only on /affiliate-disclosure/)')
    for href in p.links:
        if href.startswith('/') and not href.startswith('//'):
            path=urlsplit(href).path
            if path not in manifest and not (DIST/path.lstrip('/')).exists():fail.append(f'{route}: broken local link {href}')
assert not fail,'\n'.join(fail)
(ROOT/'tests/static-results.json').write_text(json.dumps({'passed':True,'routes_checked':len(manifest),'checks':['one H1 per route','nonempty descriptions','internal links resolve','zero inline affiliate disclosure leaks']},indent=2))
print(f'{len(manifest)} static routes pass: H1s, descriptions, internal links, zero inline disclosures and email capture coverage/accessibility')
