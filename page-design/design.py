"""Page Design 4.0. Local decisions, optional Understand integration, Python 3.10+."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

AXES = ("business", "tech", "presentation", "interaction", "ui")


def digest(value):
    return hashlib.sha256(value.encode("utf8")).hexdigest()[:24]


def folder(root):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Use a project directory")
    try:
        r = subprocess.run(["git", "-C", str(root), "rev-parse", "--path-format=absolute",
                            "--git-common-dir"], capture_output=True, timeout=10)
        if not r.returncode:
            root = Path(r.stdout.decode("utf8").strip()).resolve()
    except FileNotFoundError:
        pass
    path = Path.home().resolve()/".local/share/everyday/knowledge"/digest(os.path.normcase(str(root)))
    if path.resolve() != path:
        raise ValueError("Redirected knowledge directory")
    return path


def read(p):
    if p.is_symlink() or not p.is_file() or p.stat().st_size > 2000000:
        raise ValueError("Expected regular JSON file under 2MB")
    return json.loads(p.read_text("utf-8-sig"))


def require(row, *keys):
    for key in keys:
        v = row.get(key) if isinstance(row,dict) else None
        if not isinstance(v,str) or not v.strip() or len(v)>900 or v.strip().lower() in {
            "-", "tbd", "todo", "n/a", "待补", "同上", "略", "无", "未验", "自审", "self"
        }:
            raise ValueError("Missing or placeholder: "+key)


def validate(d, final=True):
    require(d, "page", "task", "owner", "choice", "why")
    elements = d.get("elements")
    if not isinstance(elements,list) or not elements:
        raise ValueError("List visible elements including new and repeated presentations")
    seen, jobs = set(), {}
    for e in elements:
        require(e,"name","job","where","loss","decision","reason")
        pair = e["where"], e["name"]
        if pair in seen or e["decision"] not in ("keep","change","remove"):
            raise ValueError("Invalid or duplicate element: "+str(pair))
        seen.add(pair)
        jobs.setdefault(e["job"].strip().casefold(), []).append(e)
    for group in jobs.values():
        retained = [e for e in group if e["decision"]!="remove"]
        if len(retained)>1:
            for e in retained[1:]:
                require(e,"extra")
    options = d.get("options")
    if not isinstance(options,list) or len(options)<2:
        raise ValueError("Compare at least two options including the simpler path")
    for row in options:
        require(row,"name",*AXES,"tradeoff")
    names = {x["name"] for x in options}
    if len(names)!=len(options) or d["choice"] not in names:
        raise ValueError("Options need distinct names and an explicit choice")
    if len({tuple(x[k] for k in AXES) for x in options})!=len(options):
        raise ValueError("Identical comparisons")
    if not final:
        return
    require(d,"status","evidence")
    if d["status"] not in ("candidate","feedback","confirmed","rejected"):
        raise ValueError("Unknown decision status")
    if d["status"]!="candidate":
        require(d,"source")
    v = d.get("review")
    require(v,"by","challenge","action","result")
    if v["by"].strip().casefold()==d["owner"].strip().casefold():
        raise ValueError("Need a different reviewer")


def record(d):
    validate(d)
    rev = d["review"]
    chosen = d["choice"]
    alt = " / ".join(x["name"]+" · "+x["tradeoff"] for x in d["options"] if x["name"]!=chosen)
    status = {"candidate":"预览待确认","confirmed":"设计已确认","feedback":"用户反馈",
              "rejected":"方案已否决"}[d["status"]]
    identity = digest(json.dumps(d,ensure_ascii=False,sort_keys=True))
    return dict(id="design-"+identity, client="page-design", version="PD 4.0",
        created=datetime.now(timezone.utc).isoformat(timespec="microseconds"),
        module=d["page"], title=d["task"], priority="P1", stage=status+" · 非上线记录",
        summary=chosen+" · "+d["why"], expected=d["task"], change=chosen,
        risk=rev["challenge"], next=rev["action"], scope=d.get("source","待用户决定，不能当作已批准规则"),
        fields=[[e["name"],e["job"],e["where"],e["decision"]+" · "+e["reason"],
                 e["loss"],e.get("extra") or d["evidence"]] for e in d["elements"]],
        questions=[["为什么选择这个方案？",d["why"],alt[:2800]]],
        checks=[["独立复核",rev["challenge"],rev["action"],rev["result"]]],
        evidence=[["复核依据",d["evidence"]]]+
                 [[x["name"]," · ".join(x[k] for k in AXES)[:2800]] for x in d["options"]])


def remember(root, d):
    r = record(d)
    target = root/"design"
    if target.resolve()!=target:
        raise ValueError("Redirected design folder")
    target.mkdir(parents=True,exist_ok=True,mode=0o700)
    path = target/(r["id"]+".json")
    if path.is_symlink():
        raise ValueError("Invalid record path")
    if not path.exists():
        with tempfile.NamedTemporaryFile(dir=target,delete=False) as f:
            temp = Path(f.name)
            f.write(json.dumps(r,ensure_ascii=False,indent=2).encode())
        try:
            os.replace(temp,path)
        finally:
            temp.unlink(missing_ok=True)
    print(path)


def recall(root, topic):
    found = []
    for name in ("design","records"):
        base = root/name
        if base.resolve()!=base:
            raise ValueError("Redirected data folder")
        for p in base.glob("*.json"):
            r = read(p)
            if not isinstance(r,dict):
                continue
            keys = ("module","title","stage","summary","risk","scope","next","created")
            view = {k:str(r.get(k,""))[:400] for k in keys}
            if not topic or topic.casefold() in " ".join(view.values()).casefold():
                found.append(view)
    print(json.dumps(sorted(found,key=lambda x:x["created"],reverse=True)[:12],ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action",choices=["recall","plan","check","remember"])
    parser.add_argument("input",nargs="?",default="")
    parser.add_argument("--project",type=Path,default=Path.cwd())
    args = parser.parse_args()
    if args.action=="recall":
        recall(folder(args.project),args.input)
        return
    d = read(Path(args.input))
    if args.action=="remember":
        if args.project.resolve() in (Path.home(), Path(args.project.resolve().anchor)):
            raise ValueError("Choose a project first")
        remember(folder(args.project),d)
        return
    validate(d, args.action=="check")
    print("Structure OK. Check real evidence and reviewer provenance separately.")


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError,subprocess.SubprocessError) as e:
        sys.exit("Page Design: "+str(e))
