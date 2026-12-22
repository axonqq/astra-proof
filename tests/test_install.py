"""Protect the target project during install, upgrade and removal."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import setup_pack


class InstallTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name).resolve()
        self.project = self.work / "sample project"
        self.project.mkdir()
        self.skill = self.project / ".agents/skills/proof-log/SKILL.md"
        self.receipt = self.project / ".agents/astra-proof.json"
        self.rules = self.project / "AGENTS.md"
        self.rules.write_bytes(b"personal rules\r\n<!-- BEGIN example -->\r\nimportant text\r\n")

    def snapshot(self):
        return {p.relative_to(self.project): p.read_bytes()
                for p in self.project.rglob("*") if p.is_file() and not p.is_symlink()}

    def call(self, action, *options, status=0):
        proc = subprocess.run([sys.executable, "-B", str(ROOT / "proof.py"), action, str(self.project),
                               *options], cwd=self.work, text=True, capture_output=True, timeout=10)
        self.assertEqual(proc.returncode, status, proc.stdout + proc.stderr)
        return proc.stdout + proc.stderr

    def test_preview_install_repeat_remove_preserves_user_files(self):
        before = self.snapshot()
        self.assertIn("Preview only", self.call("install", "--agents"))
        self.assertEqual(before, self.snapshot())
        self.call("install", "--agents", "--apply")
        self.assertEqual(len(list(self.project.glob(".agents/skills/*/SKILL.md"))), 16)
        self.assertEqual(len(list(self.project.glob(".codex/agents/*.toml"))), 5)
        self.assertEqual(len(json.loads(self.receipt.read_text())["files"]), 22)
        installed = self.snapshot()
        self.assertIn("No changes", self.call("install", "--agents", "--apply"))
        self.call("remove")
        self.assertEqual(installed, self.snapshot())
        note = self.skill.parent / "notes.md"
        note.write_text("keep")
        before[note.relative_to(self.project)] = b"keep"
        self.call("remove", "--apply")
        self.assertEqual(before, self.snapshot())
        self.assertIn("No changes", self.call("remove", "--apply"))

    def test_install_one_skill_and_extend(self):
        self.call("install", "--only", "proof-log", "--apply")
        self.assertTrue(self.skill.exists())
        self.assertEqual(len(json.loads(self.receipt.read_text())["files"]), 2)
        script = self.skill.parent / "scripts/brief.py"
        run = subprocess.run([sys.executable, "-B", str(script), "brief"], cwd=self.work,
                             input="FAIL order\n", text=True, capture_output=True, check=True, timeout=10)
        self.assertIn("FAIL order", run.stdout)
        self.call("install", "--apply", "--only", "proof-export")
        self.assertEqual(len(json.loads(self.receipt.read_text())["files"]), 3)
        self.assertFalse((self.project / ".codex").exists())
        self.call("remove", "--apply")
        self.assertFalse(script.exists())

    def test_unowned_identical_file_is_never_adopted(self):
        self.skill.parent.mkdir(parents=True)
        self.skill.write_bytes((ROOT / "skills/proof-log/SKILL.md").read_bytes())
        before = self.snapshot()
        self.call("install", "--apply", status=2)
        self.call("remove", "--apply")
        self.assertEqual(before, self.snapshot())

    def test_edited_skill_blocks_removal_and_install_before_any_writes(self):
        self.call("install", "--apply")
        self.skill.write_text("my edits")
        before = self.snapshot()
        for action in ("remove", "install"):
            self.assertIn("Local edits", self.call(action, "--apply", status=2))
            self.assertEqual(before, self.snapshot())

    def test_invalid_args_never_write(self):
        before = self.snapshot()
        for options in (("--appl",), ("--apply", "--only", "oops"), ("--global", "--apply")):
            self.call("install", *options, status=2)
            self.assertEqual(before, self.snapshot())

    def test_unrecognized_receipt_never_removes_anything(self):
        self.receipt.parent.mkdir()
        for content in ('{"format": 1, "files": {"../AGENTS.md": "x"}}', '[]', 'broken'):
            self.receipt.write_text(content)
            before = self.snapshot()
            self.call("remove", "--apply", status=2)
            self.assertEqual(before, self.snapshot())

    def test_refuses_linked_destination(self):
        outside = self.work / "elsewhere"
        outside.mkdir()
        try:
            (self.project / ".agents").symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest("Symbolic links unavailable")
        self.call("install", "--apply", status=2)
        self.assertFalse(list(outside.iterdir()))

    def test_incomplete_install_rolls_back(self):
        before = self.snapshot()
        create = setup_pack.create

        def fail_on_second(dest, content, undo):
            if self.snapshot() != before:
                raise OSError("test write error")
            create(dest, content, undo)

        with patch.object(setup_pack, "create", side_effect=fail_on_second), redirect_stdout(StringIO()):
            with self.assertRaisesRegex(OSError, "test write error"):
                setup_pack.manage("install", self.project, apply=True)
        self.assertEqual(before, self.snapshot())
        self.assertFalse(self.receipt.parent.exists())

    def test_refuses_home_directory(self):
        with patch.object(Path, "home", return_value=self.project):
            with self.assertRaises(ValueError):
                setup_pack.manage("install", self.project, apply=True)


if __name__ == "__main__":
    unittest.main()
