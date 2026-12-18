import json
import tempfile
import unittest
from pathlib import Path

import sys
from pathlib import Path as _P
sys.path.insert(0, str(_P(__file__).resolve().parent))
import _dna_helpers as h  # noqa: F401  (puts scripts/ on sys.path)
import dna


class DnaTest(unittest.TestCase):
    def setUp(self):
        self.css = h.FIXTURE.read_text(encoding="utf-8")

    def test_contrast_ratio_black_on_white(self):
        self.assertAlmostEqual(dna.contrast_ratio("#000000", "#ffffff"), 21.0, places=1)

    def test_measure_reads_every_required_measure(self):
        m = dna.measure_css(self.css)
        self.assertEqual(m["font"]["families"], ["Inter"])
        self.assertEqual(m["type_scale"], [13, 16, 28, 40])
        self.assertEqual(m["spacing"], [8, 16, 24])
        self.assertEqual(m["radius"], [8, 12])
        self.assertEqual(m["transition_ms"], [150, 200, 300])
        self.assertTrue(m["contrast"]["pairs"])
        self.assertGreater(m["contrast"]["min_ratio"], 4.5)

    def test_measure_fails_loudly_when_a_measure_is_missing(self):
        with self.assertRaises(dna.DnaError):
            dna.measure_css("body { color: #000000; }")

    def test_build_starts_unapproved(self):
        d = dna.build("fixture", dna.measure_css(self.css))
        self.assertEqual(d["approved_by"], "")
        self.assertEqual(d["reference"], "fixture")

    def test_write_and_load_roundtrip(self):
        d = dna.build("fixture", dna.measure_css(self.css))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "design" / "dna.json"
            dna.write(d, out)
            self.assertEqual(json.loads(out.read_text()), d)


if __name__ == "__main__":
    unittest.main()
