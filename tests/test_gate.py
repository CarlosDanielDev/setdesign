import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN_GATE = ROOT / "scripts" / "run_gate.py"
VALIDATE = ROOT / "scripts" / "validate_skills.py"


def run(*args):
    return subprocess.run([sys.executable, "-I", *map(str, args)], capture_output=True, text=True)


class GateTest(unittest.TestCase):
    def test_gate_lists_validate(self):
        gate = json.loads((ROOT / ".wave.json").read_text())["gate"]
        self.assertIn("python3 scripts/validate_skills.py", gate)

    def test_gate_fails_when_a_command_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            wave = Path(tmp) / ".wave.json"
            wave.write_text(json.dumps({"gate": ["python3 -c 'import sys; sys.exit(3)'"]}))
            self.assertEqual(run(RUN_GATE, "--wave", wave).returncode, 3)

    def test_gate_passes_when_all_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            wave = Path(tmp) / ".wave.json"
            wave.write_text(json.dumps({"gate": ["python3 -c 'pass'"]}))
            self.assertEqual(run(RUN_GATE, "--wave", wave).returncode, 0)

    def test_validate_accepts_repo(self):
        self.assertEqual(run(VALIDATE).returncode, 0)

    def test_validate_rejects_skill_without_frontmatter(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "skills" / "demo-skill"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("no frontmatter here\n")
            self.assertEqual(run(VALIDATE, "--root", tmp).returncode, 1)

    def test_validate_accepts_good_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "skills" / "demo-skill"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: A demo skill that is long enough to pass the floor.\n---\nbody\n")
            self.assertEqual(run(VALIDATE, "--root", tmp).returncode, 0)


if __name__ == "__main__":
    unittest.main()
