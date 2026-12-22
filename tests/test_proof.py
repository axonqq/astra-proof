"""Black-box checks for the CLI and the local fixture. No network or Codex account."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "proof.py"


class CommandTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name).resolve()

    def cli(self, *args, status=0, data="", script=SCRIPT):
        p = subprocess.run([sys.executable, "-B", str(script), *map(str, args)],
                           input=data, capture_output=True, text=True, timeout=20, cwd=self.work)
        self.assertEqual(p.returncode, status, p.stderr + p.stdout[:500])
        return p.stdout

    def test_demo_runs_both_exporters(self):
        self.cli("demo", "--out", "demo")
        folder = self.work / "demo"
        result = json.loads((folder / "report.json").read_text())
        self.assertTrue(result["verified"])
        for run, code in (("before", 1), ("after", 0)):
            raw = (folder / (run + ".log")).read_bytes()
            snippet = (folder / (run + ".txt")).read_bytes()
            info = result[run]
            self.assertEqual(info["exit_code"], code)
            self.assertEqual(info["input_lines"], len(raw.splitlines()))
            self.assertEqual(info["input_bytes"], len(raw))
            self.assertEqual(info["output_lines"], len(snippet.splitlines()))
            self.assertEqual(info["output_bytes"], len(snippet))
            self.assertEqual(info["output_lines"], 12)
            self.assertIn(b"Ran 1001 tests", raw)
        self.assertIn(b"test_leading_zeros", snippet)
        self.assertIn(b"OK", snippet)
        page = (folder / "report.html").read_text(encoding="utf-8")
        for term in ("00731", "731", "AssertionError", "1,001 passed", "1 failure out of 1,001",
                     "report.json", "before.txt", "after.txt", "before.log", "after.log"):
            self.assertIn(term, page)
        self.assertNotIn(str(ROOT), page)
        self.assertNotIn("<script", page)
        self.cli("demo", "--out", "demo", status=2)
        self.assertEqual(page, (folder / "report.html").read_text(encoding="utf-8"))

    def test_early_failure_isnt_lost_in_progress(self):
        noisy = "start\nERROR export orders\nexpected 00731\nactual 731\n" + "running\n" * 10000 + "done\n"
        snippet = self.cli("brief", "--lines", 7, data=noisy)
        self.assertEqual(len(snippet.splitlines()), 7)
        for part in ("exit unknown", "10,005 input", "2  ERROR", "00731", "731", "10005  done"):
            self.assertIn(part, snippet)

    def test_marks_empty_input_unknown(self):
        out = json.loads(self.cli("brief", "--json"))
        self.assertIsNone(out["exit_code"])
        self.assertEqual(out["excerpt"], [])
        self.assertEqual(out["input_lines"], 0)

    def test_common_credentials_and_ansi(self):
        data = ('\x1b[31mFAIL\x1b[0m\nAuthorization: Bearer dummy1\n'
                'api-key=dummy2\npassword="dummy 3"\n{"token": "dummy4"}\n')
        out = self.cli("brief", data=data)
        self.assertNotIn("dummy", out)
        self.assertNotIn("\x1b", out)
        self.assertEqual(out.count("[hidden]"), 4)
        self.assertIn("FAIL", out)

    def test_file_tolerates_invalid_utf8_and_limits_line_width(self):
        (self.work / "example log").write_bytes(b"bad \xff\n" + b"x" * 100000 + b"END")
        out = json.loads(self.cli("brief", "--json", "example log"))
        self.assertEqual(out["input_lines"], 2)
        line = out["excerpt"][-1]["text"]
        self.assertLessEqual(len(line), 240)
        self.assertTrue(line.endswith("END"))

    def test_process_failure_propagates_and_raw_log_is_intact(self):
        program = "import sys; print('ok', flush=True); print('ERROR bad row', file=sys.stderr); sys.exit(7)"
        out = self.cli("run", "--json", "--save", "raw.log", "--", sys.executable, "-c", program, status=7)
        result = json.loads(out)
        self.assertEqual(result["exit_code"], 7)
        path = self.work / "raw.log"
        self.assertEqual(path.read_text().splitlines(), ["ok", "ERROR bad row"])
        if os.name == "posix":
            self.assertEqual(path.stat().st_mode & 0o077, 0)
        self.assertIn("exit unknown", self.cli("brief", path))

    def test_never_overwrites_or_starts_command_on_invalid_input(self):
        path = self.work / "protected"
        path.write_text("unchanged")
        cmd = ("--", sys.executable, "-c", "open('started', 'w').close()")
        for flags in (("--save", path), ("--lines", 5), ("--lines", 101), ("--sav", "bad")):
            self.cli("run", *flags, *cmd, status=2)
        self.assertFalse((self.work / "started").exists())
        self.assertEqual(path.read_text(), "unchanged")
        self.cli("run", status=2)
        self.cli("run", "--", "no-such-executable-for-test", status=2)

    def test_run_uses_program_arguments_without_shell_interpolation(self):
        value = "hello $PATH && echo bye"
        out = self.cli("run", "--", sys.executable, "-c", "import sys;print(sys.argv[1])", value)
        self.assertIn("exit 0", out)
        self.assertIn(value, out)


if __name__ == "__main__":
    unittest.main()
