import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


class SkeletonTest(unittest.TestCase):
    def test_plugin_manifest(self):
        plugin = load(".claude-plugin/plugin.json")
        self.assertEqual(plugin["name"], "setdesign")
        self.assertEqual(plugin["version"], "0.1.0")
        self.assertEqual(plugin["license"], "MIT")

    def test_marketplace_matches_plugin(self):
        plugin = load(".claude-plugin/plugin.json")
        entry = load(".claude-plugin/marketplace.json")["plugins"][0]
        self.assertEqual(entry["name"], plugin["name"])
        self.assertEqual(entry["version"], plugin["version"])

    def test_folders_have_one_line_readme(self):
        for folder in ("skills", "hooks", "scripts", "templates"):
            lines = (ROOT / folder / "README.md").read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(lines), 1, folder)

    def test_wave_gate_shape(self):
        wave = load(".wave.json")
        self.assertIsInstance(wave["gate"], list)
        self.assertTrue(wave["gate"])
        self.assertTrue(all(isinstance(c, str) and c for c in wave["gate"]))

    def test_license_is_mit(self):
        text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("MIT License"))

    def test_sources_check_passes(self):
        result = subprocess.run(
            [sys.executable, "-I", str(ROOT / "scripts" / "check_sources.py")],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
