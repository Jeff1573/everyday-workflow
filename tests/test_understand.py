import concurrent.futures as futures
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'understand/scripts/center.py'


def sample(i):
    return dict(module="Library", title=f"Renew {i}", summary="Three more days",
                change="Check date", expected="Extension", next="Verify", risk="</script><b>!",
                fields=[["Days", "Length", "Policy", "Add 3", "Due date", "lib.py:1"]],
                checks=[["Renew", "1", "4", "4"]], questions=[["Why?", "Policy", "Exceptions"]],
                evidence=[["Example", "lib.py:1"]])


class Center(unittest.TestCase):
    def test_parallel(self):
        with tempfile.TemporaryDirectory() as td:
            home = Path(td).resolve()
            env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), PYTHONUTF8="1")
            root = home / 'one'
            root.mkdir()
            subprocess.run(['git','init','-q'], cwd=root, check=True)
            other = home / "linked"
            subprocess.run(['git','-c','user.email=test@example.com','-c','user.name=Test',
                            'commit','-qm','test','--allow-empty'], cwd=root, check=True)
            subprocess.run(['git','worktree','add','-q','--detach',str(other)], cwd=root, check=True)

            def call(i):
                return subprocess.run([sys.executable, str(RUN),'publish','--client','codex'],
                    cwd=root if i%2 else other, input=json.dumps(sample(i)), text=True,
                    capture_output=True, env=env, check=True).stdout
            with futures.ThreadPoolExecutor(4) as pool:
                list(pool.map(call, [1,2,3,4,1]))
            centers = list(home.rglob("index.html"))
            self.assertEqual(len(centers),1)
            dest = centers[0].parent
            self.assertFalse(dest.is_relative_to(root))
            self.assertEqual(len(list((dest/'records').glob('*.json'))),4)
            html = centers[0].read_text('utf8')
            self.assertNotIn("</script><b>!",html)
            for i in range(1,5):
                self.assertIn(f"Renew {i}",html)
            invalid = subprocess.run([sys.executable, str(RUN),'publish','--client','claude'],
                cwd=root,input=b'{}',capture_output=True,env=env)
            self.assertNotEqual(invalid.returncode,0)
            self.assertEqual(html,centers[0].read_text("utf8"))
            self.assertEqual(subprocess.check_output(['git','status','--porcelain'],cwd=root),b'')
