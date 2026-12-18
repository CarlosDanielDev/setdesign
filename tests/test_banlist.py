import subprocess
import sys
import unittest
from pathlib import Path as _P

sys.path.insert(0, str(_P(__file__).resolve().parent))
import _slop_helpers as h
import check_banlist


class BanlistTest(unittest.TestCase):
    def test_banlist_has_the_nine_items_of_the_brief(self):
        items = check_banlist.parse_banlist((h.ROOT / "rules" / "banlist.md").read_text(encoding="utf-8"))
        self.assertEqual(sorted(items), sorted(h.IDS))
        self.assertTrue(all(items.values()))

    def test_parse_ignores_other_lines(self):
        self.assertEqual(check_banlist.parse_banlist("# t\n- `a-b`: text\nnot an item\n"), {"a-b": "text"})

    def test_finishing_skills_are_approved_in_sources(self):
        for name in check_banlist.loaded_skills((h.ROOT / "skills" / "slop-guard" / "SKILL.md").read_text(encoding="utf-8")):
            self.assertIn(name, check_banlist.approved_skills())
        self.assertNotIn("revenue-centric-design", check_banlist.approved_skills())

    def test_unapproved_skill_is_reported(self):
        text = "Loads: impeccable, revenue-centric-design\n"
        self.assertEqual(check_banlist.unapproved(text), ["revenue-centric-design"])

    def test_script_passes_on_the_repo(self):
        r = subprocess.run([sys.executable, "-I", str(h.ROOT / "scripts" / "check_banlist.py")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
