import copy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import sys
from pathlib import Path as _P
sys.path.insert(0, str(_P(__file__).resolve().parent))
import _dna_helpers as h
import dna
import dna_check

SCRIPT = h.ROOT / "scripts" / "dna_check.py"


def run(*args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True)


class DnaCheckTest(unittest.TestCase):
    def test_complete_and_approved_passes(self):
        self.assertEqual(dna_check.problems(h.COMPLETE), [])

    def test_each_missing_measure_fails(self):
        for key in dna.REQUIRED:
            with self.subTest(measure=key):
                d = copy.deepcopy(h.COMPLETE)
                del d[key]
                self.assertTrue(any(key in p for p in dna_check.problems(d)))

    def test_empty_measure_fails(self):
        d = copy.deepcopy(h.COMPLETE)
        d["radius"] = []
        self.assertTrue(dna_check.problems(d))

    def test_empty_or_blank_approved_by_fails(self):
        for value in ("", "   "):
            with self.subTest(value=value):
                d = copy.deepcopy(h.COMPLETE)
                d["approved_by"] = value
                self.assertTrue(any("approved_by" in p for p in dna_check.problems(d)))

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "design").mkdir()
            dna.write(h.COMPLETE, root / "design" / "dna.json")
            self.assertEqual(run("--root", root).returncode, 0)
            bad = dict(h.COMPLETE, approved_by="")
            dna.write(bad, root / "design" / "dna.json")
            self.assertEqual(run("--root", root).returncode, 1)

    def test_no_dna_and_no_ui_files_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run("--root", tmp).returncode, 0)

    def test_no_dna_with_ui_files_fails(self):
        for name in ("App.tsx", "view.jsx", "style.css"):
            with self.subTest(file=name), tempfile.TemporaryDirectory() as tmp:
                (Path(tmp) / "src").mkdir()
                (Path(tmp) / "src" / name).write_text("x")
                self.assertEqual(run("--root", tmp).returncode, 1)


if __name__ == "__main__":
    unittest.main()
