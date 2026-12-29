"""Install Everyday for both clients, retaining existing extensions."""
import argparse
from pathlib import Path
from datetime import datetime
import sys

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base / "everyday-init/scripts"))
from install import layout, check_path

args = argparse.ArgumentParser()
args.add_argument("--apply", action="store_true")
args.add_argument("--replace-core", action="store_true")
args.add_argument("--keep-skill", action="append", default=[], metavar="NAME",
                  help="Leave an independently maintained skill untouched in both profiles")
opt = args.parse_args()
home = Path.home().resolve()
backup = home / ".local/share/everyday/backups" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
changes = {}
begin, end = ["<!-- EVERYDAY-WORKFLOW-" + x + " -->" for x in ("BEGIN", "END")]
ref = base / "everyday-init/references"
route = (ref / "workflow.md").read_text("utf8").split("## 单一调度规则")[1].split("## wish")[0]
for tool, entry in [(".claude","CLAUDE.md"),(".codex","AGENTS.md")]:
    root = home / tool
    target = root / entry
    old = target.read_text("utf8") if target.exists() else ""
    if begin in old or end in old:
        if old.count(begin)!=1 or old.count(end)!=1 or old.index(begin)>old.index(end):
            sys.exit("Invalid managed block")
        before, tail = old.split(begin)
        block, after = tail.split(end)
        block = block.replace("给可复制的草案，请用户确认整版并停下","关键事实核实后才给待确认草案")
        block = block.split("## 单一调度规则")[0].replace("Workflow 2.3","Workflow 3.9").replace("Workflow 3.0","Workflow 3.9").replace("Workflow 3.1","Workflow 3.9").replace("Workflow 3.2","Workflow 3.9").replace("Workflow 3.3","Workflow 3.9").replace("Workflow 3.4","Workflow 3.9").replace("Workflow 3.5","Workflow 3.9").replace("Workflow 3.6","Workflow 3.9").replace("Workflow 3.7","Workflow 3.9").replace("Workflow 3.8","Workflow 3.9").replace("Done 2.0","Done 2.1").replace("Wish 2.1","Wish 3.0").replace("Wish 2.2","Wish 3.0")
    else:
        before, after = old+"\n", "\n"
        block = f"\n# Everyday Workflow 3.9\n开发前读取 ~/{tool}/everyday/workflow.md、principles.md 和 risk-levels.md，页面另读 ui-design.md。初步想法读取 wish，完成后读取 done。\n"
    block = block.replace("优先项目版本，否则读取", "除 Page Design 依下方分层规则外，优先项目版本，否则读取") if "除 Page Design 依下方" not in block else block
    changes[target] = (before+begin+block.rstrip()+"\n## 单一调度规则"+route+end+after).encode()
    for src in ref.glob("*.md"):
        changes[root/"everyday"/src.name] = src.read_bytes()

for name, src in layout("AGENTS.md").items():
    if "/skills/" not in name:
        continue
    dest = home/name
    if "/skills/understand/" not in name and src.parent.name not in ("wish","done","bro","page-design","idea-to-spec","agents") and dest.parent.exists():
        continue
    # Preserve enhanced local preview validators used with extra audit tools.
    if name.endswith("/page-design/check.py") and dest.is_file() and (dest.parent/"audit.mjs").is_file():
        continue
    changes[dest] = src.read_bytes()
for tool in (".agents",".claude"):
    for src in (base/"everyday-init").rglob("*"):
        if src.suffix in (".py",".md"):
            changes[home/tool/"skills"/src.relative_to(base)] = src.read_bytes()
pending = {}
for path, data in changes.items():
    parts = path.relative_to(home).parts
    if len(parts)>2 and parts[1]=="skills" and parts[2] in opt.keep_skill:
        continue
    check_path(home, path.relative_to(home))
    if path.exists():
        if path.read_bytes().replace(b"\r\n",b"\n")==data.replace(b"\r\n",b"\n"):
            continue
        if "skills" in path.parts and not opt.replace_core:
            sys.exit(f"Review existing core before --replace-core: {path}")
    pending[path] = data
for dest in pending:
    print(dest.relative_to(home))
print(len(pending), "changes", backup)
if opt.apply and pending:
    check_path(home, backup.relative_to(home))
    backup.mkdir(parents=True)
    for path in pending:
        if path.exists():
            copy = backup/path.relative_to(home)
            copy.parent.mkdir(parents=True, exist_ok=True)
            copy.write_bytes(path.read_bytes())
    for path, data in pending.items():
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
