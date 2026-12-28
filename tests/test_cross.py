import runpy
import unittest
from pathlib import Path

check = runpy.run_path(str(Path(__file__).resolve().parents[1] / "page-design/cross.py"))["check"]


class Coverage(unittest.TestCase):
    def test_coverage(self):
        data = dict(pages=["A", "B"], actions={
            k: dict(A="a:1", B="b:2", rule="same", test="retry")
            for k in "edit save recover validate submit source excel".split()},
            inventory=[dict(page=p, element="Save", purpose="draft", better="time",
                            verdict="改") for p in "AB"], clicked=[["A", "Save"]])
        check(data)
        for key in list(data["actions"]):
            row = data["actions"].pop(key)
            with self.assertRaises(ValueError):
                check(data)
            data["actions"][key] = row
        data["clicked"].append(["B", "Other"])
        with self.assertRaises(ValueError):
            check(data)
