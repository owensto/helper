"""Local browser checks for the existing trip and tackle pages; no live outbound calls."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass
server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT / 'dist')))
Thread(target=server.serve_forever, daemon=True).start()
origin = f'http://127.0.0.1:{server.server_port}'
checks = []

def check(condition, label):
    assert condition, label
    checks.append(label)
    print('PASS: ' + label, flush=True)

try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='America/Chicago')
        events = []
        def route(request):
            url = request.request.url
            if url.startswith(origin):
                request.continue_()
            elif 'mediaatl.as/clicks/api/track' in url:
                events.append(json.loads(request.request.post_data))
                request.fulfill(status=200, body='{}', headers={'Access-Control-Allow-Origin': '*'})
            else:
                request.fulfill(status=200, body='')
        context.route('**/*', route)
        context.add_init_script("""window.__copied = ''; window.__printed = '';
          Object.defineProperty(navigator, 'clipboard', {value: {writeText: async text => {window.__copied = text;}}});
          window.print = () => { const sheet = document.querySelector('#trip-pack-print'); window.__printed = sheet ? sheet.outerHTML : ''; window.__printDisplay = sheet ? getComputedStyle(sheet).display : ''; const grid = sheet?.querySelector('.tc-print-grid'); window.__printColumns = grid ? getComputedStyle(grid).gridTemplateColumns : ''; };
        """)
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        def goto(path):
            page.goto(origin + path + '?__track_test=1', wait_until='networkidle')
        goto('/tools/fishing-calendar/')
        check(page.locator('.trip-compare fieldset').count() == 2, 'Two date cards render')
        for slot, date in [('A', '2026-12-31'), ('B', '2027-01-01')]:
            card = page.locator(f'[data-slot={slot}]')
            card.locator('[data-field=date]').fill(date)
            check('% illuminated' in card.locator('[data-moon]').inner_text(), f'Moon estimate at year rollover {slot}')
            for field, value in [('place','Local estuary'),('station','Station pending / America/Chicago'),('tide','08:00 local, datum to confirm'),('wind','NW 8 knots; recheck forecast'),('access','Launch open at 06:00'),('species','Sheepshead'),('license','Check the state zone rules')]:
                card.locator(f'[data-field={field}]').fill(value)
            for field in ['tide','wind','access']:
                card.locator(f'[data-field={field}Checked]').check()
        page.reload(wait_until='networkidle')
        check(page.locator('[data-slot=A] [data-field=date]').input_value() == '2026-12-31', 'Dates and notes persist')
        check(page.locator('[data-slot=B] [data-field=windChecked]').is_checked(), 'Checks persist')
        page.locator('[data-compare-copy]').click()
        copied = page.evaluate('window.__copied')
        check('Date A: 2026-12-31' in copied and 'Date B: 2027-01-01' in copied and 'Tide [checked]' in copied, 'Copy includes both briefs and checklist state')
        page.locator('[data-compare-print]').click()
        check('tc-print-grid' in page.evaluate('window.__printed'), 'Print has two side-by-side columns')
        check(page.locator('#trip-pack-print').count() == 0, 'Print sheet is removed after use')
        page.emulate_media(media='print')
        page.evaluate("document.querySelector('[data-compare-print]').click()")
        check(page.evaluate("window.__printDisplay === 'block' && window.__printColumns.split(' ').length === 2"), 'Print CSS keeps the brief visible in two columns')
        page.emulate_media(media='screen')
        page.evaluate("() => { navigator.clipboard.writeText = async () => {throw new Error('blocked')}; }")
        page.locator('[data-compare-copy]').click()
        check(page.locator('.trip-compare textarea').is_visible(), 'Copy fallback works')
        page.locator('[data-slot=A] [data-field=date]').fill('2027-01-02')
        check(not page.locator('[data-slot=A] [data-field=tideChecked]').is_checked(), 'New dates invalidate old checks')
        page.locator('[data-slot=A] [data-field=station]').fill('')
        check('not recorded' in page.locator('[data-slot=A] [data-missing]').inner_text(), 'Missing station stays explicit')
        page.locator('[data-slot=B] [data-field=date]').fill('2035-01-01')
        check('unavailable' in page.locator('[data-slot=B] [data-moon]').inner_text(), 'No moon extrapolation beyond source range')
        page.locator('[data-cal-grid] button').first.click()
        expected = page.locator('[data-cal-grid] [aria-pressed=true]').get_attribute('data-key').split('-')
        expected = f'{expected[0]}-{int(expected[1])+1:02d}-{int(expected[2]):02d}'
        page.locator('[data-slot=B] [data-select-day]').click()
        check(page.locator('[data-slot=B] [data-field=date]').input_value() == expected, 'Calendar selection sets date without month offset')
        check(page.url == origin + '/tools/fishing-calendar/?__track_test=1', 'Interactive state leaves the URL unchanged')
        page.set_viewport_size({'width':390,'height':844})
        check(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Calendar fits a 390 px viewport')
        page.locator('.trip-compare').screenshot(path='/tmp/castward-wave1-calendar-mobile.png')
        for path, selector in [('/tools/fishing-knots/','[data-tackle-prep]'),('/tools/fishing-line-spool-calculator/','[data-tackle-prep]'),('/fishing-licenses/ca-ontario/','.trip-pack'),('/tools/','.trip-pack'),('/play/','.trip-pack')]:
            goto(path)
            root = page.locator(selector)
            if selector == '.trip-pack': root.locator(':scope > summary').click()
            links = root.locator('a[href*="amazon.com"]')
            check(links.count() == 4, path + ' has four task-matched links')
            for index in range(4):
                a = links.nth(index)
                check('tag=mediaatlas08-20' in a.get_attribute('href') and a.get_attribute('rel') == 'sponsored nofollow noopener noreferrer', path + ' compliant Amazon link')
                count = len([event for event in events if event.get('event_type') == 'outbound_click'])
                with context.expect_page() as opened:
                    a.click()
                opened.value.close()
                page.wait_for_timeout(100)
                out = [event for event in events if event.get('event_type') == 'outbound_click']
                check(len(out) == count + 1 and out[-1]['partner_slug'] == 'amazon' and out[-1]['placement_src'].startswith('amz:'), path + ' one beacon outbound event')
            if 'knots/' in path:
                for value, expected in [('abrasion','shell abrasion'),('slip','unseated tag'),('eye','burred hook eye')]:
                    root.locator(f'input[value={value}]').check()
                    check(expected in root.locator('.tp-diagnosis-result').inner_text(), 'Diagnosis: ' + value)
            if 'spool-calculator/' in path:
                root.locator('[data-rim]').fill('50'); root.locator('[data-fill]').fill('48')
                check('Overfill warning' in root.locator('[data-clearance-result]').inner_text(), '1 mm gap warns at a 2 mm target')
                root.locator('[data-fill]').fill('46')
                check('No overfill' in root.locator('[data-clearance-result]').inner_text(), '2 mm gap passes the target check')
                root.locator('[data-fill]').fill('')
                check('Enter valid' in root.locator('[data-clearance-result]').inner_text(), 'Empty measurements do not become zero')
            if selector == '.trip-pack':
                root.locator('.tp-inspect > summary').click()
                root.locator('input[value=abrasion]').check()
                check('shell abrasion' in root.locator('.tp-diagnosis-result').inner_text(), 'Shared checklist retains diagnosis output')
                root.locator('[data-print]').click()
                check('Tackle-prep trip' in page.evaluate('window.__printed'), 'Shared trip list prints')
            check(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), path + ' fits mobile viewport')
        blocked = browser.new_context()
        blocked.route('**/*', route)
        blocked.add_init_script("Object.defineProperty(window, 'localStorage', {get() {throw new Error('blocked')}})")
        bp = blocked.new_page(); bp.goto(origin + '/tools/fishing-calendar/', wait_until='networkidle')
        bp.locator('[data-slot=A] [data-field=date]').fill('2027-01-01')
        check('Storage unavailable' in bp.locator('[data-compare-status]').inner_text(), 'Blocked storage preserves interactive use')
        check(not errors, 'No browser JavaScript errors: ' + str(errors))
        browser.close()
finally:
    server.shutdown()
print(json.dumps({'passed': True, 'checks': len(checks), 'details': checks}, indent=2))
