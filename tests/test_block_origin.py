import copy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path as _P

sys.path.insert(0, str(_P(__file__).resolve().parent))
import _blocks_helpers as h
import block_origin
import blocks

SCRIPT = h.ROOT / "scripts" / "block_origin.py"


def run(*args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True)


def doc(*sections):
    return {"sections": list(sections)}


class BlockOriginTest(unittest.TestCase):
    def test_section_with_origin_passes(self):
        self.assertEqual(block_origin.problems(doc({"name": "hero", "block": dict(h.GOOD_BLOCK)})), [])

    def test_section_without_block_fails(self):
        out = block_origin.problems(doc({"name": "hero"}))
        self.assertTrue(any("hero" in p and "block" in p for p in out))

    def test_each_missing_origin_field_fails(self):
        for key in ("source", "version", "file"):
            with self.subTest(field=key):
                b = copy.deepcopy(h.GOOD_BLOCK)
                del b[key]
                self.assertTrue(any(key in p for p in block_origin.problems(doc({"name": "hero", "block": b}))))

    def test_floating_version_and_excluded_source_fail(self):
        self.assertTrue(block_origin.problems(doc({"name": "a", "block": dict(h.GOOD_BLOCK, version="latest")})))
        self.assertTrue(block_origin.problems(doc({"name": "a", "block": dict(h.GOOD_BLOCK, source="uizze.com")})))

    def test_section_without_name_fails(self):
        self.assertTrue(block_origin.problems(doc({"block": dict(h.GOOD_BLOCK)})))

    def test_empty_sections_list_fails(self):
        self.assertTrue(block_origin.problems(doc()))

    def test_cli_no_sections_file_and_no_ui_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run("--root", tmp).returncode, 0)

    def test_cli_no_sections_file_with_ui_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            (_P(tmp) / "src").mkdir()
            (_P(tmp) / "src" / "App.tsx").write_text("x")
            self.assertEqual(run("--root", tmp).returncode, 1)


if __name__ == "__main__":
    unittest.main()
