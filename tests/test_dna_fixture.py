import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import sys
from pathlib import Path as _P
sys.path.insert(0, str(_P(__file__).resolve().parent))
import _dna_helpers as h

DNA = h.ROOT / "scripts" / "dna.py"
CHECK = h.ROOT / "scripts" / "dna_check.py"


def run(script, *args):
    return subprocess.run([sys.executable, "-I", str(script), *map(str, args)], capture_output=True, text=True)


class DnaFixtureTest(unittest.TestCase):
    """Fixed reference (tests/fixtures/dna/reference.css): fails without approval, passes with it."""

    def test_fails_without_approval_passes_with_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "design" / "dna.json"
            made = run(DNA, "measure", h.FIXTURE, "--out", out)
            self.assertEqual(made.returncode, 0, made.stderr)
            unapproved = run(CHECK, "--root", root)
            self.assertEqual(unapproved.returncode, 1)
            self.assertIn("approved_by", unapproved.stderr)
            approved = run(DNA, "approve", "--by", "Owner Name", "--dna", out)
            self.assertEqual(approved.returncode, 0, approved.stderr)
            self.assertEqual(run(CHECK, "--root", root).returncode, 0)


if __name__ == "__main__":
    unittest.main()
