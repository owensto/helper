"""The personal planner stays accessible without links to its excluded URL."""
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from crawl_hygiene import planner_controls


class Elements(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.elements = []
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


class PlannerControlsTests(unittest.TestCase):
    def test_destination_and_accessible_name_survive_without_planner_anchor(self):
        markup = ('<body><header><a class="plan-link" href="/plan/" rel="nofollow">My plan</a></header>'
                  '<main><a class="btn" href="/plan/?destination=keys&amp;kit=shore" '
                  'aria-label="Prepare this trip">Plan this trip</a>'
                  '<a href="/tools/">Tools</a></main></body>')
        result = planner_controls(markup)
        elements = Elements(result).elements
        buttons = [a for tag, a in elements if tag == 'button']
        self.assertEqual(len(buttons), 2)
        self.assertEqual(buttons[1]['formaction'], '/plan/#destination=keys&kit=shore')
        self.assertEqual(buttons[1]['aria-label'], 'Prepare this trip')
        self.assertTrue(all(a['type'] == 'submit' and a['form'] == 'cw-planner' for a in buttons))
        self.assertEqual([a['href'] for tag, a in elements if tag == 'a'], ['/tools/'])
        forms = [a for tag, a in elements if tag == 'form']
        self.assertEqual(len(forms), 1)
        self.assertEqual(forms[0]['method'], 'get')
        self.assertGreater(result.index('<form'), result.index('</main>'))
        self.assertIn('Plan this trip</button>', result)

    def test_other_links_copy_and_schema_stay_unchanged(self):
        markup = '<body><h1>Fishing tools</h1><a href="/tools/">Tools</a><script type="application/ld+json">{"name":"Plan"}</script></body>'
        self.assertEqual(planner_controls(markup), markup)

    def test_repeat_pass_is_safe(self):
        markup = '<body><a href="https://castward.app/plan/#destination=keys">Plan</a></body>'
        result = planner_controls(markup)
        self.assertEqual(planner_controls(result), result)
        self.assertIn('formaction="https://castward.app/plan/#destination=keys"', result)


if __name__ == '__main__':
    unittest.main()
