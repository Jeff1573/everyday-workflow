"""Integration tests on disposable Git repositories."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

INSTALL = Path(__file__).resolve().parents[1] / "everyday-init/scripts/install.py"


class Install(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.git("init", "-q")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root)

    def install(self, *args, ok=True):
        run = subprocess.run([sys.executable, str(INSTALL), str(self.root), *args],
                             capture_output=True)
        self.assertEqual(run.returncode == 0, ok, run.stderr)

    def test_fresh_and_repeat(self):
        self.install("--check")
        self.assertFalse((self.root / ".everyday").exists())
        self.install()
        for skill in ("done", "wish", "idea-to-spec", "page-design"):
            for tool in (".agents", ".claude"):
                self.assertTrue((self.root / tool / "skills" / skill / "SKILL.md").exists())
        self.assertEqual(self.git("status", "--porcelain"), b"")
        personal = self.root / ".everyday/project.md"
        personal.write_bytes(b"Keep my custom rule")
        exclude = self.root / ".git/info/exclude"
        before = exclude.read_bytes()
        self.install()
        self.assertEqual(exclude.read_bytes(), before)
        self.install("--uninstall")
        self.assertFalse((self.root / "AGENTS.md").exists())
        self.assertEqual(personal.read_bytes(), b"Keep my custom rule")
        self.install()
        self.assertEqual(personal.read_bytes(), b"Keep my custom rule")

    def test_preview_integration(self):
        self.install()
        expected = (INSTALL.parents[2] / "page-design/SKILL.md").read_bytes()
        for folder in (".agents", ".claude"):
            self.assertEqual((self.root / folder / "skills/page-design/check.py").read_bytes(), (INSTALL.parents[2] / "page-design/check.py").read_bytes())
            self.assertEqual((self.root / folder / "skills/page-design/SKILL.md").read_bytes(), expected)
        for entry in ("AGENTS.md", "CLAUDE.local.md", ".everyday/workflow.md", ".everyday/ui-design.md"):
            self.assertIn("Page Design 3.0", (self.root / entry).read_text("utf8"))

    def test_team(self):
        for name in ("AGENTS.md", "CLAUDE.md"):
            (self.root / name).write_bytes(b"Team")
            self.git("add", name)
        before = self.git("status", "--porcelain")
        self.install()
        self.assertTrue((self.root / "AGENTS.override.md").exists())
        self.assertEqual(self.git("status", "--porcelain"), before)

    def test_legacy(self):
        p = self.root / ".everyday/workflow.md"
        p.parent.mkdir()
        p.write_bytes(b"1.1 existing setup")
        self.install(ok=False)
        self.assertFalse((self.root / "AGENTS.md").exists())
        self.assertEqual(p.read_bytes(), b"1.1 existing setup")

    def test_edits(self):
        self.install()
        p = self.root / "CLAUDE.local.md"
        p.write_bytes(b"Keep me")
        self.install(ok=False)
        self.install("--uninstall", ok=False)
        self.assertEqual(p.read_bytes(), b"Keep me")


if __name__ == "__main__":
    unittest.main()
