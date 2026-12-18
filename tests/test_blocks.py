import json
import sys
import tempfile
import unittest
from pathlib import Path as _P

sys.path.insert(0, str(_P(__file__).resolve().parent))
import _blocks_helpers as h
import blocks


class BlocksTest(unittest.TestCase):
    def test_allowed_sources_are_the_use_rows_of_sources_md(self):
        allowed = blocks.allowed_sources()
        for name in ("beui.dev", "shadcn/ui", "affectui.com", "paneloui.com", "transitions.dev"):
            self.assertIn(name, allowed)
        for name in ("uizze.com", "inspora.design", "rareui.com", "aiforui.dev", "beautifului.dev"):
            self.assertNotIn(name, allowed)

    def test_pinned_versions(self):
        for ok in ("1.4.2", "0.1.0-beta.1", "a1b2c3d", "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678"):
            self.assertTrue(blocks.is_pinned(ok), ok)
        for bad in ("", "latest", "*", "^1.4.2", "~1.4", "1.x", "main"):
            self.assertFalse(blocks.is_pinned(bad), bad)

    def test_add_records_source_version_and_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = _P(tmp) / "design" / "sections.json"
            blocks.add_section(out, "hero", dict(h.GOOD_BLOCK))
            data = json.loads(out.read_text())
            self.assertEqual(data["sections"][0]["name"], "hero")
            self.assertEqual(data["sections"][0]["block"]["version"], "1.4.2")

    def test_add_replaces_the_same_section(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = _P(tmp) / "sections.json"
            blocks.add_section(out, "hero", dict(h.GOOD_BLOCK))
            blocks.add_section(out, "hero", dict(h.GOOD_BLOCK, version="1.5.0"))
            data = json.loads(out.read_text())
            self.assertEqual(len(data["sections"]), 1)
            self.assertEqual(data["sections"][0]["block"]["version"], "1.5.0")

    def test_add_refuses_excluded_source_and_floating_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = _P(tmp) / "sections.json"
            with self.assertRaises(blocks.BlockError):
                blocks.add_section(out, "hero", dict(h.GOOD_BLOCK, source="uizze.com"))
            with self.assertRaises(blocks.BlockError):
                blocks.add_section(out, "hero", dict(h.GOOD_BLOCK, version="latest"))
            with self.assertRaises(blocks.BlockError):
                blocks.add_section(out, "hero", dict(h.GOOD_BLOCK, file=""))
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
