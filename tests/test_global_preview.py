"""Exercise only temporary user profiles, never the user's installed rules."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class GlobalPreview(unittest.TestCase):
    def test_preview_upgrade(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            env = dict(os.environ, HOME=folder, USERPROFILE=folder, PYTHONDONTWRITEBYTECODE="1")
            self.assertEqual(Path(subprocess.check_output(
                [sys.executable, "-c", "from pathlib import Path;print(Path.home())"],
                env=env, text=True).strip()), home)

            def install(*args):
                return subprocess.run([sys.executable, str(ROOT / "global_install.py"), *args],
                                      env=env, capture_output=True, text=True)

            rule = home / ".claude/CLAUDE.md"
            rule.parent.mkdir()
            rule.write_text("personal header\n<!-- EVERYDAY-WORKFLOW-BEGIN -->\n"
                            "# Everyday Workflow 3.3\n<!-- EVERYDAY-WORKFLOW-END -->\n"
                            "personal footer\n", encoding="utf8")
            local = home / ".claude/skills/page-design"
            local.mkdir(parents=True)
            (local / "SKILL.md").write_bytes(b"legacy guide")
            (local / "personal.md").write_bytes(b"personal notes")
            self.assertNotEqual(install("--apply").returncode, 0)
            self.assertEqual((local / "SKILL.md").read_bytes(), b"legacy guide")
            self.assertFalse((home / ".codex").exists())
            result = install("--apply", "--replace-core")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((local / "personal.md").read_bytes(), b"personal notes")
            backups = list((home / ".local/share/everyday/backups").glob("*/.claude/skills/page-design/SKILL.md"))
            self.assertEqual([p.read_bytes() for p in backups], [b"legacy guide"])
            text = rule.read_text("utf8")
            self.assertTrue(text.startswith("personal header"))
            self.assertTrue(text.endswith("personal footer\n"))
            self.assertIn("Workflow " + (ROOT / "VERSION").read_text().strip().rsplit(".", 1)[0], text)
            for client, entry in ((".claude", ".claude/CLAUDE.md"), (".agents", ".codex/AGENTS.md")):
                self.assertIn("Page Design 4.0", (home / entry).read_text("utf8"))
                self.assertEqual((home / client / "skills/page-design/check.py").read_bytes(), (ROOT / "page-design/check.py").read_bytes())
                self.assertEqual((home / client / "skills/page-design/SKILL.md").read_bytes(),
                                 (ROOT / "page-design/SKILL.md").read_bytes())
                self.assertIn("center.py publish", (home / entry).read_text("utf8"))
                for file in ["SKILL.md","scripts/center.py","references/center.html","references/lessons.html","references/director.js"]:
                    self.assertEqual((home/client/"skills/understand"/file).read_bytes(),
                                     (ROOT/"understand"/file).read_bytes())
            self.assertIn("0 changes", install().stdout)
            (local / "SKILL.md").write_bytes(b"private edits")
            self.assertIn("0 changes", install("--apply","--keep-skill","page-design").stdout)
            self.assertEqual((local / "SKILL.md").read_bytes(),b"private edits")
