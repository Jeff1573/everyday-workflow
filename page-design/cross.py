"""Validate evidence coverage without running a preview."""
import json
import sys
from pathlib import Path


def check(data):
    def require(ok, key):
        if not ok:
            raise ValueError("missing or invalid " + key)

    def filled(s):
        return isinstance(s, str) and bool(s.strip())

    pages = data.get("pages")
    require(isinstance(pages, list) and all(map(filled, pages))
            and len(set(pages)) == len(pages) >= 2, "pages")
    for action in "edit save recover validate submit source excel".split():
        row = data.get("actions", {}).get(action, {})
        for key in pages + ["rule", "test"]:
            require(filled(row.get(key)), action + "/" + key)
    seen = set()
    for item in data.get("inventory", []):
        for key in ("page", "element", "purpose", "better"):
            require(filled(item.get(key)), key)
        require(item["page"] in pages and item.get("verdict") in ("留", "改", "删"), "inventory")
        seen.add((item["page"], item["element"]))
    require({page for page, _ in seen} == set(pages), "page inventory")
    require(isinstance(data.get("clicked"), list), "clicked")
    for entry in data["clicked"]:
        require(isinstance(entry, list) and tuple(entry) in seen, str(entry))
    require(data["clicked"] or filled(data.get("no_click_reason")), "no_click_reason")


if __name__ == "__main__":
    check(json.loads(Path(sys.argv[1]).read_text("utf-8-sig")))
    print("Coverage records complete. Runtime behavior not verified.")
