import json
from pathlib import Path
import runpy
import struct
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
check = runpy.run_path(str(ROOT / "page-design/check.py"))["check"]


def png(width):
    def chunk(tag, data=b""):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data)))
    header = struct.pack(">IIBBBBB", width, 1, 8, 0, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(width + 1))) + chunk(b"IEND"))


class PreviewEvidence(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name) / "out"
        self.root.mkdir()
        (self.root / "index.html").write_text("<p>example</p>")
        self.record = {k: "example" for k in (
            "task", "reference", "consistency", "alternatives",
            "review", "normal", "recovery", "limits")}
        self.record.update(stage="awaiting-confirmation", preview="index.html",
                           views=[["a.png", "b.png"], ["c.png", "d.png"]])
        for i, pair in enumerate(self.record["views"]):
            for name in pair:
                (self.root / name).write_bytes(png(1000 + i))

    def validate(self):
        report = self.root / "review.json"
        report.write_text(json.dumps(self.record), encoding="utf8")
        return check(report)

    def test_valid(self):
        self.assertEqual(self.validate(), [1000, 1001])

    def test_missing_steps_or_wrong_stage(self):
        for key in self.record:
            with self.subTest(key=key):
                old = self.record[key]
                self.record[key] = ""
                with self.assertRaises(ValueError):
                    self.validate()
                self.record[key] = old

    def test_bad_images(self):
        for data in [b"fake", png(1001), png(1000)[:-4]]:
            (self.root / "a.png").write_bytes(data)
            with self.assertRaises(ValueError):
                self.validate()

    def test_repeat_and_escape(self):
        (self.root.parent / "outside.png").write_bytes(png(1000))
        for name in ["b.png", "../outside.png", str(self.root / "a.png")]:
            self.record["views"][0][0] = name
            with self.assertRaises(ValueError):
                self.validate()
        self.record["views"] = [["a.png", "b.png"]]
        with self.assertRaises(ValueError):
            self.validate()

    def test_routes_in_sync(self):
        ref = ROOT / "everyday-init/references"
        lines = (ref / "workflow.md").read_text("utf8").splitlines()
        section = next(i for i, text in enumerate(lines) if text.startswith("- Page Design 3.0"))
        route = "\n".join(lines[section:section+2])
        for path in [ref / "ui-design.md", ref / "templates/AGENTS.md",
                     ref / "templates/CLAUDE.local.md"]:
            self.assertIn(route, path.read_text("utf8"))
