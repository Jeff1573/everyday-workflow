"""One local knowledge center per Git common directory (or explicit project root)."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

BASE = Path.home().resolve() / ".local/share/everyday/knowledge"
TEMPLATE = Path(__file__).resolve().parents[1] / "references/center.html"
TEXT = "module title summary expected change risk next version stage scope".split()
TABLES = {"fields": 6, "questions": 3, "checks": 4, "evidence": 2}


def digest(s):
    return hashlib.sha256(s.encode("utf8")).hexdigest()[:24]


def git(root, *args):
    try:
        p = subprocess.run(["git", "-C", str(root), *args], capture_output=True, timeout=12)
    except FileNotFoundError:
        return ""
    return p.stdout.decode("utf8").strip() if not p.returncode else ""


def location(root):
    common = git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    identity = Path(common).resolve() if common else root
    return BASE / digest(os.path.normcase(str(identity)))


def guard(path):
    if path.is_symlink() or path.resolve() != path:
        raise ValueError("Refusing redirected output")
    return path


@contextmanager
def locked(folder):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    with guard(folder / ".lock").open("a+b") as handle:
        if os.name == "nt":
            import msvcrt
            if not handle.tell():
                handle.write(b"0")
                handle.flush()
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX)
        yield  # Closing the handle releases the OS lock, including on process exit.


def atomic(path, data):
    guard(path)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data.encode("utf8"))
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        for attempt in range(6):
            try:
                os.replace(tmp, path)
                return
            except PermissionError:
                if attempt == 5:
                    raise
                time.sleep(.1)
    finally:
        tmp.unlink(missing_ok=True)


def validate(x):
    def string(v):
        return isinstance(v, str) and v.strip() and len(v) <= 3000
    if not isinstance(x, dict) or not all(string(x.get(k)) for k in TEXT):
        raise ValueError("Missing text field: " + ", ".join(TEXT))
    if x.get("priority") not in ("P0","P1","P2"):
        raise ValueError("Expected priority P0, P1 or P2")
    for k, size in TABLES.items():
        rows = x.get(k)
        if not isinstance(rows, list) or not rows or not all(
            isinstance(row,list) and len(row)==size and all(map(string,row)) for row in rows
        ):
            raise ValueError(f"{k} requires non-empty rows with {size} strings")
    if not re.fullmatch("[a-z0-9-]{3,71}", str(x.get("id",""))):
        raise ValueError("Invalid record id")
    if "lesson" in x and x["lesson"] is not None:
        validate_lesson(x["lesson"])
    return x


def validate_lesson(obj):
    if not isinstance(obj, dict) or set(obj) - {"animations"} != {"key","name","cases"}:
        raise ValueError("Expected lesson key, name and cases")
    if not isinstance(obj["key"], str) or not re.fullmatch(r"[a-z][a-z0-9-]{1,59}", obj["key"]):
        raise ValueError("Invalid topic key")
    if not isinstance(obj["name"], str) or not 1 <= len(obj["name"].strip()) <= 48:
        raise ValueError("Invalid lesson name")
    cases = obj["cases"]
    if not isinstance(cases,list) or not 2 <= len(cases) <= 12 or not all(
        isinstance(row,list) and len(row)==5 and all(isinstance(v,str) and v.strip() and len(v)<=900 for v in row)
        for row in cases
    ) or len({row[0].strip() for row in cases})!=len(cases):
        raise ValueError("Supply 2–12 distinct cases with five text cells")


    if "animations" in obj:
        tracks = obj["animations"]
        if not isinstance(tracks, list) or len(tracks) != len(cases):
            raise ValueError("One animation per case required")
        for track in tracks:
            validate_track(track)
        for track in tracks:
            for label, target, index in track.get("actions",[]):
                if target >= len(tracks) or index >= len(tracks[target]["frames"]):
                    raise ValueError("Action target outside lesson")


def validate_track(t):
    if not isinstance(t, dict) or set(t)-{"actions","focus"} != {"kind","labels","frames"}:
        raise ValueError("Animation requires kind, labels and frames")
    kind, labels, frames = t["kind"], t["labels"], t["frames"]
    def short(v):
        return isinstance(v,str) and v.strip() and len(v)<=64
    actions=t.get("actions",[])
    if not isinstance(actions,list) or len(actions)>5 or not all(
        isinstance(a,list) and len(a)==3 and short(a[0]) and
        all(type(n) is int and n>=0 for n in a[1:]) for a in actions):
        raise ValueError("Actions need a label, case index and frame index")
    if kind not in ("auto","transfer","compare","rows","meter","flow"):
        raise ValueError("Unsupported animation kind")
    if not isinstance(labels,list) or not 2 <= len(labels) <= 8 or not all(map(short,labels)):
        raise ValueError("Expected 2–8 short labels")
    if "focus" in t and not (type(t["focus"]) is int and 0<=t["focus"]<len(labels)):
        raise ValueError("focus must be a zero-based label index")
    if kind in ("transfer","compare") and len(labels)!=2:
        raise ValueError("This view has two endpoints")
    if not isinstance(frames,list) or not 2 <= len(frames) <= 12:
        raise ValueError("Expected 2–12 animation frames")
    for frame in frames:
        if (not isinstance(frame,list) or len(frame)!=len(labels)+2 or not all(map(short,frame))
                or frame[1] not in ("idle","move","ok","warn","stop")):
            raise ValueError("Frame needs caption, state and one string per label")
    if all(f[2:]==frames[0][2:] for f in frames):
        raise ValueError("Show a change in business values")


def topics(data, overrides):
    result = {}
    for row in data:
        if row.get("client") == "page-design":
            continue
        item = overrides.get(row["id"], row.get("lesson"))
        if item is None:
            continue
        validate_lesson(item)
        key = item["key"]
        group = result.setdefault(key, dict(key=key, name=item["name"], versions=[]))
        tracks = item.get("animations")
        if not any(v["cases"] == item["cases"] and v["animations"]==tracks for v in group["versions"]):
            group["versions"].append(dict(id=row["id"], cases=item["cases"], animations=tracks))
    return list(result.values())


def encode(obj):
    return json.dumps(obj, ensure_ascii=False).replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")


def prepare(raw, root, client):
    if not isinstance(raw,dict) or raw.keys() - set(TEXT + list(TABLES) + ["priority","lesson"]):
        raise ValueError("Only submit fields in the skill schema")
    x = dict(raw)
    if isinstance(x.get("lesson"),dict) and "animations" not in x["lesson"]:
        raise ValueError("Understand 4.0 needs lesson.animations for every case. See SKILL.md")
    head = git(root,"rev-parse","--short=10","HEAD") or "local"
    branch = git(root,"branch","--show-current")
    x.setdefault("version", head + " · 工作区")
    x.setdefault("scope", "本次变更及所列验证")
    x.setdefault("stage", "本地实现，部署未核实")
    x.setdefault("priority","P1")
    x.update(client=client, base=head, branch=branch)
    payload = json.dumps(x, ensure_ascii=False, sort_keys=True)
    x["id"] = client + "-" + digest(payload)
    x["created"] = datetime.now(timezone.utc).isoformat(timespec="microseconds")
    return validate(x)


def refresh(folder, new, listing=False):
    records = guard(folder / "records")
    records.mkdir(exist_ok=True)
    rows = {}
    for path in records.glob("*.json"):
        r = validate(json.loads(guard(path).read_text("utf-8-sig")))
        if path.stem != r["id"]:
            raise ValueError("Record filename must match id")
        rows[path.stem] = r
    # Optional Page Design records share the schema but stay separate from releases.
    for path in guard(folder / "design").glob("design-*.json"):
        r = validate(json.loads(guard(path).read_text("utf-8-sig")))
        if path.stem != r["id"] or path.stem in rows or r.get("client") != "page-design":
            raise ValueError("Invalid design record")
        rows[path.stem] = r
    private = guard(folder / "center.local.html")
    template = (private if private.exists() else TEMPLATE).read_text("utf-8-sig")
    if template.count("__RECORDS__") != 1:
        raise ValueError("Expected exactly one data slot")
    write = new and new["id"] not in rows
    if write:
        rows[new["id"]] = new
    local = guard(folder / "lessons.local.json")
    overrides = json.loads(local.read_text("utf-8-sig")) if local.exists() else {}
    if not isinstance(overrides,dict) or overrides.keys()-rows.keys():
        raise ValueError("Local lesson must reference existing record")
    data = sorted(rows.values(), key=lambda r: (r.get("created",""),r["id"]), reverse=True)
    catalog = topics(data, overrides)
    if listing:
        for item in catalog:
            print(item["key"], item["name"])
        print("topics",len(catalog))
        return
    if not rows:
        raise ValueError("No records yet")
    if catalog:
        widget = TEMPLATE.with_name("lessons.html").read_text("utf8")
        pos = template.lower().rfind("</body>")
        if pos < 0:
            pos = template.lower().rfind("</html>")
        if pos < 0:
            pos = len(template)
        widget = widget.replace("__DIRECTOR__", TEMPLATE.with_name("director.js").read_text("utf8"))
        widget = widget.replace("__TOPICS__",encode(catalog))
        template = template[:pos] + widget + template[pos:]
    html = template.replace("__RECORDS__", encode(data),1)
    if write:
        atomic(records / (new["id"]+".json"), json.dumps(new, ensure_ascii=False, indent=2))
    atomic(folder / "index.html", html)
    print("topics",len(catalog))
    print("records",len(data),new["id"] if new else "rebuilt")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action",choices=["publish","rebuild","path","topics"])
    parser.add_argument("--project",type=Path,default=Path.cwd())
    parser.add_argument("--client",type=str.lower,choices=["codex","claude","manual"],default="manual")
    parser.add_argument("--input",type=Path,help="UTF-8 JSON (defaults to stdin)")
    args = parser.parse_args()
    root = args.project.resolve(strict=True)
    if not root.is_dir() or root == Path.home() or root.parent == root:
        raise ValueError("Choose a specific project directory")
    folder = guard(location(root))
    if args.action != "path":
        new = None
        if args.action == "publish":
            raw = args.input.read_bytes() if args.input else sys.stdin.buffer.read(1000001)
            if len(raw)>1000000:
                raise ValueError("Record too large")
            new = prepare(json.loads(raw.decode("utf-8-sig")),root,args.client)
        with locked(folder):
            refresh(folder,new,args.action=="topics")
    print((folder/"index.html").as_posix())


if __name__ == "__main__":
    try:
        main()
    except (OSError,ValueError,subprocess.SubprocessError) as exc:
        sys.exit(f"Understand: {exc}")
