import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PD = ROOT / "page-design/design.py"
UC = ROOT / "understand/scripts/center.py"


def example():
    return dict(page="Loans", task="Check a due date", owner="author",
        elements=[dict(name="Date", job="when", where="header", loss="No return date",
                       decision="keep", reason="Read before renewal"),
                  dict(name="Due", job="when", where="row", loss="None here",
                       decision="remove", reason="Already shown above")],
        options=[dict(name=k, business=k+" value", tech=k+" effort", presentation=k+" layout",
                      interaction=k+" clicks", ui=k+" hierarchy", tradeoff=k+" tradeoff")
                 for k in ("original", "combined")],
        choice="combined", why="Avoid double entry", evidence="After opening a single loan, read the header",
        review=dict(by="independent", challenge="Can small screens show the due date?",
                    action="Checked collapsed width", result="Date stays visible"),
        status="candidate")


class Design(unittest.TestCase):
    def test_rules_and_bridge(self):
        with tempfile.TemporaryDirectory() as t:
            home = Path(t).resolve()
            project = home / "root"
            project.mkdir()
            p = home / "test.json"
            def call(*args, good=True, script=PD, cwd=project):
                r = subprocess.run([sys.executable,str(script),*args],cwd=cwd,capture_output=True,
                    env=dict(os.environ,HOME=t,USERPROFILE=t,PYTHONUTF8="1"))
                self.assertEqual(r.returncode==0,good,r.stderr)
                return r.stdout.decode("utf8")
            def save(x):
                p.write_text(json.dumps(x),encoding="utf8")
            x=example()
            x["elements"][1]["decision"]="keep"
            save(x)
            call("plan",p,good=False)
            x["elements"][1]["extra"]="Only visible when the panel is collapsed"
            save(x)
            call("plan",p)
            for key,value in [("options",x["options"][:1]),("review",dict(x["review"],by="author")),
                              ("choice","unknown"),("evidence",""),("status","approved")]:
                save(dict(x,**{key:value}))
                call("check",p,good=False)
            save(example())
            call("remember",p)
            call("remember",p)
            self.assertIn("Avoid double entry",call("recall","Loans"))
            self.assertNotIn("Avoid double entry",call("recall","Loans",cwd=home))
            out=call("rebuild",script=UC)
            self.assertIn("records 1",out)
            self.assertIn("Avoid double entry",Path(out.splitlines()[-1]).read_text("utf8"))
            self.assertFalse(list(project.iterdir()))
