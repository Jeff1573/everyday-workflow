"""Everyday 3.12 local installer. Python 3.10+, no network or external packages."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2]
REF = SOURCE / "everyday-init/references"
STATE = ".everyday/managed.json"
PERSONAL = ".everyday/project.md"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_path(root, name):
    p = root
    for part in Path(name).parts:
        p = p / part
        if p.is_symlink() or p.resolve() != p:
            raise SystemExit(f"拒绝重定向路径 {p}")
        if p.exists() and p != root / name and not p.is_dir():
            raise SystemExit(f"父路径不可用 {p}")
    if p.exists() and (not p.is_file() or p.stat().st_nlink != 1):
        raise SystemExit(f"文件不安全 {p}")


def layout(entry):
    result = {entry: REF / "templates/AGENTS.md",
              "CLAUDE.local.md": REF / "templates/CLAUDE.local.md",
              PERSONAL: REF / "templates/project.md"}
    for name in ("workflow", "risk-levels", "principles", "ui-design"):
        result[f".everyday/{name}.md"] = REF / f"{name}.md"
    for tool in (".agents", ".claude"):
        for skill in ('wish', 'done', 'idea-to-spec', 'bro', 'page-design', 'domain-modeling', 'codebase-design', 'grilling', 'session-distill', 'weekly-report', 'architect', 'implement', 'improve-codebase-architecture', 'reframe', 'tdd', 'to-tickets', 'why'):
            for f in (["SKILL.md"] if skill not in ("wish", "done") else
                      ["SKILL.md", "agents/openai.yaml"]):
                result[f"{tool}/skills/{skill}/{f}"] = SOURCE / skill / f
        for f in ("SKILL.md", "agents/openai.yaml", "scripts/center.py",
                  "references/record.md", "references/center.html", "references/lessons.html","references/director.js"):
            result[f"{tool}/skills/understand/{f}"] = SOURCE / "understand" / f
        result[f"{tool}/skills/page-design/design.py"] = SOURCE / "page-design/design.py"
        result[f"{tool}/skills/page-design/check.py"] = SOURCE / "page-design/check.py"
        result[f"{tool}/skills/page-design/cross.py"] = SOURCE / "page-design/cross.py"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--uninstall", action="store_true")
    args = parser.parse_args()
    root = args.project.resolve(strict=True)
    if not root.is_dir() or root == SOURCE or SOURCE in root.parents or root == Path.home():
        raise SystemExit("请选择独立的项目根目录")

    def git(*cmd, check=True):
        return subprocess.run(["git", "-C", str(root), *cmd], capture_output=True,
                              check=check, encoding="utf-8")

    top = git("rev-parse", "--show-toplevel", check=False)
    repo = not top.returncode
    if repo and Path(top.stdout.strip()).resolve() != root:
        raise SystemExit("请指定 Git 根目录")
    if not repo and any((d / ".git").exists() for d in [root, *root.parents]):
        raise SystemExit("Git 状态异常，请先排查")
    check_path(root, STATE)
    state = root / STATE
    if repo and git("ls-files", "--", STATE).stdout:
        raise SystemExit("状态文件已被跟踪")
    old = json.loads(state.read_text(encoding="utf8")) if state.exists() else {}
    if args.uninstall and not old:
        raise SystemExit("无受管安装")
    entry = old.get("entry", "AGENTS.override.md" if (root / "AGENTS.md").exists()
                    else "AGENTS.md")
    if entry not in ("AGENTS.md", "AGENTS.override.md"):
        raise SystemExit("入口异常")
    if entry == "AGENTS.md" and (root / "AGENTS.override.md").exists():
        raise SystemExit("已有 AGENTS.override.md，请人工合并")
    paths = layout(entry)
    for name in paths:
        check_path(root, name)
    if repo and git("ls-files", "--", *paths).stdout:
        raise SystemExit("目标文件已被 Git 跟踪，请人工合并")
    previous = old.get("files", {})
    if not set(previous) <= paths.keys():
        raise SystemExit("受管清单有变化，请人工迁移")
    conflicts = []
    for name in paths:
        path = root / name
        if name == PERSONAL:
            continue
        if path.exists() and digest(path.read_bytes()) != previous.get(name):
            conflicts.append(name)
    if conflicts:
        raise SystemExit("保留现有文件，请人工合并 " + ", ".join(conflicts))
    version = (SOURCE / "VERSION").read_text().strip()
    payload = {name: src.read_bytes() for name, src in paths.items()}
    if (root / PERSONAL).exists():
        payload[PERSONAL] = (root / PERSONAL).read_bytes()
    hashes = {name: digest(data) for name, data in payload.items() if name != PERSONAL}
    payload[STATE] = (json.dumps(dict(version=version, entry=entry, files=hashes),
                                indent=2) + "\n").encode()
    print("原版本", old.get("version", "未安装"), "目标", version, entry,
          "Git 本地排除" if repo else "无 Git，建仓后务必重新运行再暂存")
    changes = [n for n in payload if not (root / n).exists()
               or (root / n).read_bytes() != payload[n]]
    print("卸载（保留个人规则和忽略项）" if args.uninstall else "变更",
          list(previous) if args.uninstall else changes)
    if args.check:
        return
    if args.uninstall:
        for name in previous:
            (root / name).unlink(missing_ok=True)
        state.unlink()
        return
    if repo:
        exclude = Path(git("rev-parse", "--path-format=absolute", "--git-path",
                           "info/exclude").stdout.strip())
        if exclude.is_symlink() or (exclude.exists() and exclude.stat().st_nlink != 1):
            raise SystemExit("异常 Git 排除文件")
        def ignored():
            result = git("check-ignore", "--", *payload, check=False)
            if result.returncode not in (0, 1):
                raise SystemExit("无法核实 Git 忽略状态")
            return set(result.stdout.splitlines())

        protected = ignored()
        missing = [n for n in payload if n not in protected]
        if missing:
            exclude.parent.mkdir(parents=True, exist_ok=True)
            with exclude.open("a", encoding="utf8") as stream:
                stream.write("\n# Everyday personal files\n")
                stream.writelines("/" + n + "\n" for n in missing)
        if not payload.keys() <= ignored():
            raise SystemExit("忽略规则冲突，未写项目文件")
    for name in changes:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload[name])
    print("已检查个人入口和规则，重开会话验证实际触发。")


if __name__ == "__main__":
    main()
