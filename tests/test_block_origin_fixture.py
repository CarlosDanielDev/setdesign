import subprocess
import sys
import unittest
from pathlib import Path as _P

sys.path.insert(0, str(_P(__file__).resolve().parent))
import _blocks_helpers as h

SCRIPT = h.ROOT / "scripts" / "block_origin.py"


def run(*args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True)


class BlockOriginFixtureTest(unittest.TestCase):
    def test_section_without_origin_fails(self):
        r = run("--sections", h.FIX / "without_origin.json")
        self.assertEqual(r.returncode, 1)
        self.assertIn("footer", r.stderr)

    def test_section_with_origin_passes(self):
        r = run("--sections", h.FIX / "with_origin.json")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_no_third_party_code_is_tracked(self):
        r = subprocess.run(["git", "ls-files"], cwd=h.ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            self.skipTest("not a git checkout")
        self.assertEqual([p for p in r.stdout.splitlines() if "vendor" in p], [])


if __name__ == "__main__":
    unittest.main()
