"""Contract tests for scripts/design_gate.py (docs/GATE-CONTRACT.md)."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GATE = ROOT / "scripts" / "design_gate.py"
CONTRACT = ROOT / "docs" / "GATE-CONTRACT.md"
SLOP_BAD = ROOT / "tests" / "fixtures" / "slop" / "bad"
WEB_CLEAN = ROOT / "tests" / "fixtures" / "stack" / "web-ok"
POLISH_GOOD = ROOT / "tests" / "fixtures" / "stack" / "web-polish-good"
POLISH_BAD = ROOT / "tests" / "fixtures" / "stack" / "web-polish-bad"
SWIFT = ROOT / "tests" / "fixtures" / "stack" / "swift"


def run(*args):
    p = subprocess.run([sys.executable, "-I", str(GATE), *map(str, args)], capture_output=True, text=True)
    try:
        out = json.loads(p.stdout)
    except ValueError:
        out = None
    return p.returncode, out, p.stderr


class TriggerTest(unittest.TestCase):
    def test_issue_without_ui_does_not_run(self):
        with tempfile.TemporaryDirectory() as t:
            code, out, _ = run("--issue", 5, "--labels", "bug,story", "--target", t)
        self.assertEqual(code, 0)
        self.assertFalse(out["triggered"])
        self.assertEqual(out["status"], "skipped")
        self.assertEqual(out["checks"], [])

    def test_label_interface_runs_the_gate(self):
        code, out, _ = run("--issue", 5, "--labels", "story,interface", "--target", WEB_CLEAN)
        self.assertEqual(code, 0, out)
        self.assertTrue(out["triggered"])
        self.assertEqual(out["trigger"], "label")
        self.assertEqual(out["status"], "pass")
        self.assertTrue({c["name"] for c in out["checks"]} >= {"dna", "blocks", "slop"})

    def test_diff_with_ui_but_no_label_only_warns(self):
        with tempfile.TemporaryDirectory() as t:
            diff = Path(t) / "files.txt"
            diff.write_text("README.md\nsrc/App.tsx\n")
            code, out, _ = run("--issue", 5, "--labels", "story", "--diff", diff, "--target", t)
        self.assertEqual(code, 0)
        self.assertFalse(out["triggered"])
        self.assertEqual(out["ui_files"], ["src/App.tsx"])
        self.assertTrue(any("interface" in w for w in out["warnings"]))

    def test_diff_without_ui_has_no_warning(self):
        with tempfile.TemporaryDirectory() as t:
            diff = Path(t) / "files.txt"
            diff.write_text("README.md\n")
            _, out, _ = run("--issue", 5, "--labels", "", "--diff", diff, "--target", t)
        self.assertEqual(out["warnings"], [])


class ResultTest(unittest.TestCase):
    def test_failing_check_gives_exit_1_and_evidence(self):
        code, out, _ = run("--issue", 7, "--labels", "interface", "--target", SLOP_BAD)
        self.assertEqual(code, 1)
        self.assertEqual(out["status"], "fail")
        slop = next(c for c in out["checks"] if c["name"] == "slop")
        self.assertNotEqual(slop["exit"], 0)
        self.assertIn("purple-gradient", slop["evidence"])

    def test_plugin_missing_fails_loudly(self):
        with tempfile.TemporaryDirectory() as plugin, tempfile.TemporaryDirectory() as t:
            code, out, _ = run("--issue", 5, "--labels", "interface", "--target", t, "--plugin", plugin)
        self.assertEqual(code, 1)
        self.assertEqual(out["status"], "plugin_missing")
        self.assertIn("plugin.json", out["error"])

    def test_missing_plugin_ignored_when_not_triggered(self):
        with tempfile.TemporaryDirectory() as plugin, tempfile.TemporaryDirectory() as t:
            code, out, _ = run("--issue", 5, "--labels", "bug", "--target", t, "--plugin", plugin)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "skipped")

    def test_bad_input_is_exit_1_json(self):
        code, out, _ = run("--labels", "interface")
        self.assertEqual(code, 1)
        self.assertEqual(out["status"], "error")

    def test_stdout_is_one_json_document(self):
        with tempfile.TemporaryDirectory() as t:
            p = subprocess.run([sys.executable, "-I", str(GATE), "--issue", "1", "--labels", "x", "--target", t],
                               capture_output=True, text=True)
        self.assertEqual(len(p.stdout.strip().splitlines()), 1)
        self.assertEqual(json.loads(p.stdout)["schema"], 1)


class UnsupportedStackTest(unittest.TestCase):
    """#24: an `interface` issue with nothing the gate can read is red, never an empty green."""

    def test_swift_only_project_fails_closed(self):
        code, out, _ = run("--issue", 24, "--labels", "interface", "--target", SWIFT)
        self.assertEqual(code, 1, out)
        self.assertEqual(out["status"], "unsupported_stack")
        self.assertTrue(out["triggered"])
        self.assertIn("Swift", out["error"])
        self.assertIn("web", out["error"])
        self.assertIn("Fora da web", out["error"], "the message points to the manual mode")

    def test_empty_project_fails_closed(self):
        with tempfile.TemporaryDirectory() as t:
            code, out, _ = run("--issue", 24, "--labels", "interface", "--target", t)
        self.assertEqual((code, out["status"]), (1, "unsupported_stack"))

    def test_without_the_label_a_swift_project_is_unchanged(self):
        code, out, _ = run("--issue", 24, "--labels", "story", "--target", SWIFT)
        self.assertEqual((code, out["status"], out["warnings"]), (0, "skipped", []))

    def test_a_real_web_project_still_passes_and_fails_as_before(self):
        code, out, _ = run("--issue", 24, "--labels", "interface", "--target", WEB_CLEAN)
        self.assertEqual((code, out["status"]), (0, "pass"), out)
        code, out, _ = run("--issue", 24, "--labels", "interface", "--target", SLOP_BAD)
        self.assertEqual((code, out["status"]), (1, "fail"), out)

    def test_dependency_and_build_dirs_do_not_count_as_a_web_project(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "node_modules" / "x"
            d.mkdir(parents=True)
            (d / "a.css").write_text("a{}")
            (Path(t) / "App.swift").write_text("x")
            code, out, _ = run("--issue", 24, "--labels", "interface", "--target", t)
        self.assertEqual((code, out["status"]), (1, "unsupported_stack"))
        self.assertIn("Swift", out["error"])


class PolishPhaseTest(unittest.TestCase):
    """#26: phase 4 is part of the gate. A web `interface` issue is never green on phases 1 to 3 alone."""

    def check(self, out, name):
        return next((c for c in out["checks"] if c["name"] == name), None)

    def test_a_page_that_breaks_in_the_browser_fails_the_gate(self):
        code, out, _ = run("--issue", 26, "--labels", "interface", "--target", POLISH_BAD)
        self.assertEqual((code, out["status"]), (1, "fail"), out)
        polish = self.check(out, "polish")
        self.assertIsNotNone(polish)
        self.assertNotEqual(polish["exit"], 0)
        for name in ("dna", "blocks", "slop"):
            self.assertEqual(self.check(out, name)["exit"], 0, "phases 1 to 3 are clean: only the browser fails")

    def test_a_good_page_passes_with_a_polish_check(self):
        code, out, _ = run("--issue", 26, "--labels", "interface", "--target", POLISH_GOOD)
        self.assertEqual((code, out["status"]), (0, "pass"), out)
        self.assertEqual(self.check(out, "polish")["exit"], 0)

    def test_no_polish_declared_is_a_status_of_its_own_and_red(self):
        with tempfile.TemporaryDirectory() as t:
            shutil.copytree(WEB_CLEAN, Path(t) / "app")
            (Path(t) / "app" / "design" / "polish.json").unlink()
            code, out, _ = run("--issue", 26, "--labels", "interface", "--target", Path(t) / "app")
        self.assertEqual((code, out["status"]), (1, "polish_not_run"), out)
        self.assertIn("design/polish.json", out["error"])
        self.assertEqual([c["name"] for c in out["checks"]], ["dna", "blocks", "slop"], "phases 1 to 3 still ran and are reported")

    def test_an_explicit_skip_passes_and_says_so(self):
        code, out, _ = run("--issue", 26, "--labels", "interface", "--target", WEB_CLEAN)
        self.assertEqual((code, out["status"]), (0, "pass"), out)
        self.assertIn("skipped", self.check(out, "polish")["evidence"])
        self.assertTrue(any("polish" in w for w in out["warnings"]))

    def test_a_failing_earlier_phase_stays_fail_not_polish_not_run(self):
        code, out, _ = run("--issue", 26, "--labels", "interface", "--target", SLOP_BAD)
        self.assertEqual((code, out["status"]), (1, "fail"), out)

    def test_an_unreadable_polish_file_is_an_error(self):
        with tempfile.TemporaryDirectory() as t:
            shutil.copytree(WEB_CLEAN, Path(t) / "app")
            (Path(t) / "app" / "design" / "polish.json").write_text("{not json")
            code, out, _ = run("--issue", 26, "--labels", "interface", "--target", Path(t) / "app")
        self.assertEqual((code, out["status"]), (1, "error"), out)

    def test_without_the_label_nothing_runs(self):
        code, out, _ = run("--issue", 26, "--labels", "story", "--target", POLISH_BAD)
        self.assertEqual((code, out["status"], out["checks"]), (0, "skipped", []))


class ContractDocTest(unittest.TestCase):
    def setUp(self):
        self.doc = CONTRACT.read_text(encoding="utf-8")

    def test_doc_covers_every_section(self):
        for h in ("## Input", "## Output", "## Exit codes", "## Trigger", "## Plugin missing", "## Worked example"):
            self.assertIn(h, self.doc)

    def test_doc_lists_the_same_ui_extensions_as_the_code(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        try:
            import design_gate
        finally:
            sys.path.pop(0)
        for ext in design_gate.UI_EXTENSIONS:
            self.assertIn(f"`{ext}`", self.doc)

    def test_doc_lists_the_readable_extensions_and_the_fail_closed_rule(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        try:
            import design_gate
        finally:
            sys.path.pop(0)
        for ext in design_gate.READABLE_EXTENSIONS:
            self.assertIn(f"`{ext}`", self.doc)
        self.assertIn("## Unsupported stack", self.doc)

    def test_doc_names_every_status(self):
        for s in ("pass", "fail", "skipped", "plugin_missing", "unsupported_stack", "polish_not_run", "error"):
            self.assertRegex(self.doc, rf"`{s}`")

    def test_doc_describes_the_polish_phase(self):
        for text in ("## Polish", "design/polish.json", "SETDESIGN_DIR", "`polish`"):
            self.assertIn(text, self.doc)

    def test_doc_says_no_new_public_command(self):
        self.assertIn("no new public command", self.doc.lower())

    def test_excluded_sources_not_named(self):
        excluded = {"inspora", "uizze", "aiforui", "rareui"}
        self.assertFalse(excluded & set(re.findall(r"[a-z]+", self.doc.lower())))


if __name__ == "__main__":
    unittest.main()
