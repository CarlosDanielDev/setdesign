"""The fix-until-clean loop: scripts/fix_loop.py ledger rules and the skill that uses it."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "fix_loop.py"
SKILL = ROOT / "skills" / "fix-until-clean" / "SKILL.md"


class LoopTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.state = Path(self.tmp.name) / "design" / "fix-loop.json"

    def tearDown(self):
        self.tmp.cleanup()

    def run_loop(self, *args, stdin=None):
        p = subprocess.run([sys.executable, "-I", str(SCRIPT), *args, "--state", str(self.state)],
                           input=stdin, capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr

    def start(self, author="builder"):
        code, out = self.run_loop("start", "--author", author)
        self.assertEqual(code, 0, out)

    def review(self, findings, reviewer="reviewer-agent"):
        return self.run_loop("review", "--reviewer", reviewer, "--findings", "-", stdin=json.dumps(findings))

    def reproduce(self, bid, exit_code=1, check="npx playwright test"):
        return self.run_loop("reproduced", bid, "--check", check, "--exit", str(exit_code))

    def fix_round(self, findings):
        for f in findings:
            self.assertEqual(self.reproduce(f["id"])[0], 0)
            self.assertEqual(self.run_loop("fixed", f["id"])[0], 0)

    def ledger(self):
        return json.loads(self.state.read_text(encoding="utf-8"))

    # --- happy paths -------------------------------------------------------

    def test_clean_on_the_first_review_is_done_after_one_round(self):
        self.start()
        code, out = self.review([])
        self.assertEqual(code, 0, out)
        self.assertIn("round 1/3", out)
        code, out = self.run_loop("status")
        self.assertEqual(code, 0, out)
        self.assertIn("clean after 1/3", out)

    def test_blocker_reproduced_fixed_and_clean_on_re_review(self):
        self.start()
        b = [{"id": "B1", "summary": "mobile overflow"}]
        self.assertEqual(self.review(b)[0], 0)
        self.fix_round(b)
        code, out = self.review([])
        self.assertEqual(code, 0, out)
        self.assertIn("round 2/3", out)
        code, out = self.run_loop("status")
        self.assertEqual(code, 0, out)
        self.assertIn("clean after 2/3", out)
        self.assertEqual(self.ledger()["rounds"][0]["blockers"][0]["reproduced"]["exit"], 1)

    def test_findings_file_and_blockers_wrapper_are_accepted(self):
        self.start()
        f = Path(self.tmp.name) / "findings.json"
        f.write_text(json.dumps({"blockers": []}), encoding="utf-8")
        code, out = self.run_loop("review", "--reviewer", "rev", "--findings", str(f))
        self.assertEqual(code, 0, out)

    # --- the 3-round cap and honest end -----------------------------------

    def test_blockers_after_round_3_end_unresolved_and_are_listed(self):
        self.start()
        for n in (1, 2):
            b = [{"id": f"B{n}", "summary": f"defect {n}"}]
            self.assertEqual(self.review(b)[0], 0)
            self.fix_round(b)
        last = [{"id": "B3", "summary": "text clipped on mobile"}, {"id": "B4", "summary": "shift on load"}]
        code, out = self.review(last)
        self.assertEqual(code, 0, out)
        self.assertIn("unresolved", out)
        self.assertEqual(self.reproduce("B3")[0], 1, "no change after the loop ended")
        code, out = self.run_loop("status")
        self.assertEqual(code, 1, out)
        self.assertIn("unresolved after 3/3", out)
        self.assertIn("B3: text clipped on mobile", out)
        self.assertIn("B4: shift on load", out)
        self.assertIn("NOT done", out)
        code, out = self.review([])
        self.assertEqual(code, 1, "no 4th round")
        self.assertIn("ended", out)

    def test_round_3_clean_after_two_fix_rounds_is_done(self):
        self.start()
        for n in (1, 2):
            b = [{"id": f"B{n}", "summary": f"defect {n}"}]
            self.assertEqual(self.review(b)[0], 0)
            self.fix_round(b)
        self.assertEqual(self.review([])[0], 0)
        code, out = self.run_loop("status")
        self.assertEqual(code, 0, out)
        self.assertIn("clean after 3/3", out)

    def test_open_loop_is_not_done(self):
        self.start()
        self.review([{"id": "B1", "summary": "x"}])
        code, out = self.run_loop("status")
        self.assertEqual(code, 1, out)
        self.assertIn("NOT done", out)
        self.start_again = self.run_loop("start")
        self.assertEqual(self.start_again[0], 1, "start does not overwrite a loop")

    def test_no_review_yet_is_not_done(self):
        self.start()
        self.assertEqual(self.run_loop("status")[0], 1)

    # --- refusals ----------------------------------------------------------

    def test_author_cannot_review_own_change(self):
        self.start(author="Builder")
        code, out = self.review([], reviewer="builder")
        self.assertEqual(code, 1, out)
        self.assertIn("independent", out)
        self.assertEqual(self.ledger()["rounds"], [])

    def test_fix_before_reproduction_is_refused(self):
        self.start()
        self.review([{"id": "B1", "summary": "x"}])
        code, out = self.run_loop("fixed", "B1")
        self.assertEqual(code, 1, out)
        self.assertIn("reproduce", out)

    def test_passing_check_does_not_reproduce(self):
        self.start()
        self.review([{"id": "B1", "summary": "x"}])
        code, out = self.reproduce("B1", exit_code=0)
        self.assertEqual(code, 1, out)
        self.assertIn("not reproduced", out)
        self.assertEqual(self.run_loop("fixed", "B1")[0], 1)

    def test_re_review_before_blockers_are_fixed_is_refused(self):
        self.start()
        self.review([{"id": "B1", "summary": "x"}, {"id": "B2", "summary": "y"}])
        self.reproduce("B1")
        self.run_loop("fixed", "B1")
        code, out = self.review([])
        self.assertEqual(code, 1, out)
        self.assertIn("B2", out)

    def test_unknown_blocker_is_refused(self):
        self.start()
        self.review([{"id": "B1", "summary": "x"}])
        self.assertEqual(self.reproduce("B9")[0], 1)

    def test_review_after_clean_is_refused(self):
        self.start()
        self.review([])
        self.assertEqual(self.review([])[0], 1)

    # --- bad input ---------------------------------------------------------

    def test_bad_findings_exit_2(self):
        self.start()
        for bad in ("not json", '{"id": "B1"}', '[{"id": "B1"}]', '[{"id": "B1", "summary": "a"}, {"id": "B1", "summary": "b"}]'):
            code, out = self.run_loop("review", "--reviewer", "rev", "--findings", "-", stdin=bad)
            self.assertEqual(code, 2, (bad, out))

    def test_commands_before_start_exit_2(self):
        self.assertEqual(self.run_loop("status")[0], 2)
        self.assertEqual(self.review([])[0], 2)


class SkillTest(unittest.TestCase):
    def test_skill_states_the_loop_rules(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: fix-until-clean\n"))
        for phrase in ("independent", "3 rounds", "failing check", "fix_loop.py", "not done", "unresolved"):
            self.assertIn(phrase, text, phrase)

    def test_browser_polish_follows_fix_until_clean(self):
        text = (ROOT / "skills" / "browser-polish" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("fix-until-clean/SKILL.md", text)
        self.assertIn("3 rounds", text)
        self.assertIn("not done", text)
        self.assertTrue((SKILL.parent / "SKILL.md").is_file())

    def test_skills_readme_lists_fix_until_clean(self):
        self.assertIn("fix-until-clean", (ROOT / "skills" / "README.md").read_text(encoding="utf-8"))

    def test_skill_lint_passes(self):
        p = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "validate_skills.py")],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)

    def test_gate_contract_is_untouched_by_the_ledger(self):
        gate = (ROOT / "scripts" / "design_gate.py").read_text(encoding="utf-8")
        self.assertNotIn("fix_loop", gate)
        self.assertNotIn("fix-loop", (ROOT / "docs" / "GATE-CONTRACT.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
