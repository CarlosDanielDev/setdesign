import sys
import unittest
from pathlib import Path as _P

sys.path.insert(0, str(_P(__file__).resolve().parent))
import _slop_helpers as h
import slop_check


def ids(text, name="x.tsx"):
    return [(line, i) for line, i, _msg in slop_check.scan_text(text, name)]


class SlopTest(unittest.TestCase):
    def test_every_banned_id_has_a_detector(self):
        self.assertEqual(sorted(slop_check.DETECTORS), sorted(h.IDS))

    def test_purple_gradient(self):
        self.assertIn((1, "purple-gradient"), ids('<div className="bg-gradient-to-r from-violet-600 to-indigo-500" />'))
        self.assertIn((1, "purple-gradient"), ids("a { background: linear-gradient(#7c3aed, #a855f7); }", "a.css"))
        self.assertEqual(ids("a { background: linear-gradient(#0ea5e9, #0369a1); }", "a.css"), [])

    def test_tiny_uppercase_eyebrow(self):
        self.assertIn((1, "tiny-uppercase-eyebrow"), ids('<p className="text-xs uppercase">Hi</p>'))
        self.assertEqual(ids('<p className="text-lg uppercase">Hi</p>'), [])
        self.assertIn((2, "tiny-uppercase-eyebrow"), ids(".e {\n  text-transform: uppercase;\n  font-size: 11px;\n}", "e.css"))

    def test_pulsing_icon_and_glowing_text(self):
        self.assertIn((1, "pulsing-icon"), ids('<Icon className="animate-pulse" />'))
        self.assertEqual(ids('<Spinner className="animate-spin" />'), [])
        self.assertIn((2, "glowing-text"), ids(".t {\n  text-shadow: 0 0 10px #fff;\n}", "t.css"))
        self.assertEqual(ids(".t {\n  text-shadow: 0 1px 1px #0003;\n}", "t.css"), [])

    def test_three_feature_cards_needs_three_cards(self):
        three = '<div className="grid-cols-3">\n<Card/>\n<Card/>\n<Card/>\n</div>'
        two = '<div className="grid-cols-3">\n<Card/>\n<Card/>\n</div>'
        self.assertIn((1, "three-feature-cards"), ids(three))
        self.assertEqual(ids(two), [])

    def test_emoji_and_lucide_spam_have_thresholds(self):
        self.assertEqual(ids("<h1>🚀 Fast</h1>"), [])
        self.assertTrue(ids("<h1>🚀 ✨ 🎉 🔥</h1>"))
        self.assertTrue(ids('import { A, B, C, D, E, F } from "lucide-react";'))
        self.assertEqual(ids('import { A, B } from "lucide-react";'), [])

    def test_fake_dashboard_in_hero(self):
        self.assertIn((2, "fake-dashboard-hero"), ids('<section className="hero">\n<img src="/dashboard.png" />\n</section>'))
        self.assertEqual(ids('<section className="pricing">\n<img src="/dashboard.png" />\n</section>'), [])

    def test_wall_of_text_and_fictional_names(self):
        self.assertIn((1, "wall-of-text"), ids("<p>" + "word " * 200 + "</p>"))
        self.assertEqual(ids("<p>short</p>"), [])
        self.assertIn((1, "fictional-names"), ids("<b>Marcus Chen</b>"))

    def test_slop_ok_comment_suppresses_one_line(self):
        self.assertEqual(ids("<b>Marcus Chen</b> {/* slop-ok: fictional-names */}"), [])


if __name__ == "__main__":
    unittest.main()
