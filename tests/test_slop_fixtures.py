import subprocess
import sys
import unittest
from pathlib import Path as _P

sys.path.insert(0, str(_P(__file__).resolve().parent))
import _slop_helpers as h

SCRIPT = h.ROOT / "scripts" / "slop_check.py"
EXPECTED = {
    "bad/purple.css:3": "purple-gradient",
    "bad/Purple.tsx:2": "purple-gradient",
    "bad/Cards.tsx:2": "three-feature-cards",
    "bad/Eyebrow.tsx:2": "tiny-uppercase-eyebrow",
    "bad/eyebrow.css:2": "tiny-uppercase-eyebrow",
    "bad/Pulse.tsx:2": "pulsing-icon",
    "bad/glow.css:2": "glowing-text",
    "bad/Lucide.tsx:1": "emoji-lucide-spam",
    "bad/Emoji.tsx:2": "emoji-lucide-spam",
    "bad/Hero.tsx:3": "fake-dashboard-hero",
    "bad/Wall.tsx:2": "wall-of-text",
    "bad/Names.tsx:2": "fictional-names",
}


def run(root):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), "--root", str(root)], capture_output=True, text=True)


class SlopFixturesTest(unittest.TestCase):
    def test_bad_fixtures_fail_with_file_and_line(self):
        r = run(h.FIX)
        self.assertEqual(r.returncode, 1)
        for where, ident in EXPECTED.items():
            with self.subTest(where=where):
                self.assertTrue(any(l.startswith(where + ":") and ident in l for l in r.stderr.splitlines()), r.stderr)

    def test_every_banned_id_appears_in_the_bad_fixtures(self):
        self.assertEqual(sorted(set(EXPECTED.values())), sorted(h.IDS))

    def test_clean_files_pass(self):
        r = run(h.FIX / "clean")
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
