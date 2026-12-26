"""Check a local preview evidence bundle without executing its contents."""
import argparse
import json
from pathlib import Path
import struct
import zlib


def check(report):
    root = report.resolve().parent
    info = json.loads(report.read_text(encoding="utf-8-sig"))
    if not isinstance(info, dict) or info.get("stage") != "awaiting-confirmation":
        raise ValueError("expected preview awaiting confirmation")
    for key in ("task", "reference", "consistency", "alternatives", "review",
                "normal", "recovery", "limits"):
        value = info.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError("missing " + key)

    def local(name, extensions):
        if not isinstance(name, str) or Path(name).anchor:
            raise ValueError("relative path required")
        path = (root / name).resolve()
        if not path.is_relative_to(root) or path.suffix.lower() not in extensions:
            raise ValueError("outside bundle or wrong format")
        if not path.is_file() or not path.stat().st_size:
            raise ValueError("empty file " + name)
        return path

    local(info.get("preview"), {".html", ".htm"})
    seen, widths = set(), set()

    def dimensions(name):
        path = local(name, {".png"})
        if path in seen:
            raise ValueError("reused screenshot path")
        seen.add(path)
        with path.open("rb") as f:
            header = f.read(33)
            if (len(header) != 33 or header[:16] != b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"
                    or zlib.crc32(header[12:29]) != int.from_bytes(header[29:], "big")):
                raise ValueError("invalid PNG header")
            width, height = struct.unpack(">II", header[16:24])
            f.seek(-12, 2)
            if not width or not height or f.read() != b"\0\0\0\0IEND\xaeB`\x82":
                raise ValueError("invalid PNG dimensions or end")
            return width, height

    views = info.get("views")
    if not isinstance(views, list):
        raise ValueError("missing views")
    for pair in views:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("expected before/after pair")
        first = dimensions(pair[0])
        if first != dimensions(pair[1]):
            raise ValueError("mismatched screenshot sizes")
        widths.add(first[0])
    if len(widths) < 2:
        raise ValueError("need two different widths")
    return sorted(widths)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    try:
        print("Evidence structure OK. PNG widths:", check(parser.parse_args().report))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Evidence incomplete: {exc}\n")
