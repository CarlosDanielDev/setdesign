import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_shots  # noqa: E402

STATES = json.loads((ROOT / "scripts" / "browser" / "states.json").read_text())["states"]


def body(names):
    return "\n".join(f"![{n}](https://example.com/{n}.png)" for n in names)


class CheckShotsTest(unittest.TestCase):
    def test_all_states_present_passes(self):
        self.assertEqual(check_shots.missing_states(body(STATES), STATES), [])

    def test_missing_state_is_reported(self):
        self.assertEqual(check_shots.missing_states(body(STATES[:-1]), STATES), [STATES[-1]])

    def test_state_named_only_in_text_does_not_count(self):
        self.assertIn("empty", check_shots.missing_states("empty: see the shot", STATES))

    def test_plain_link_is_not_an_image(self):
        self.assertIn("error", check_shots.missing_states("[error](https://example.com/error.png)", STATES))

    def test_pr_text_joins_body_and_comments(self):
        data = {"body": body(STATES[:3]), "comments": [{"body": body(STATES[3:])}]}
        self.assertEqual(check_shots.missing_states(check_shots.pr_text(data), STATES), [])

    def test_cli_with_json_file(self):
        script = ROOT / "scripts" / "check_shots.py"
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "good.json"
            good.write_text(json.dumps({"body": body(STATES), "comments": []}))
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps({"body": body(STATES[:2]), "comments": []}))
            run = lambda f: subprocess.run([sys.executable, "-I", str(script), "--json", str(f)], capture_output=True, text=True)
            self.assertEqual(run(good).returncode, 0)
            r = run(bad)
            self.assertEqual(r.returncode, 1)
            self.assertIn("worst-case-text", r.stderr)


if __name__ == "__main__":
    unittest.main()
