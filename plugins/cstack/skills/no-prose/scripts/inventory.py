#!/usr/bin/env python3
"""List agent-facing text files with their size, and which of them load on every turn."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ALWAYS_ON = re.compile(r"(^|/)(AGENTS|CLAUDE|GEMINI)\.md$|(^|/)\.github/copilot-instructions\.md$|(^|/)\.cursorrules$")
AGENT_FACING = re.compile(
    r"(^|/)(AGENTS|CLAUDE|GEMINI)\.md$|(^|/)SKILL\.md$|(^|/)skills/[^/]+/.+\.md$|\.mdc$|\.prompt\.md$|(^|/)\.cursorrules$"
    r"|(^|/)\.github/(copilot-instructions|instructions/[^/]+)\.md$|(^|/)\.claude/(agents|commands|rules)/[^/]+\.md$"
    r"|(^|/)(agents|hooks)/[^/]+\.md$|(^|/)docs/(architecture|design|spec)[^/]*\.md$|(^|/)(ARCHITECTURE|SPEC|DESIGN)\.md$",
    re.I,
)
SKIP = {".git", "node_modules", "vendor", "dist", "build", "__pycache__", ".venv"}


def front(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    block = text[3:end] if end > 0 else ""
    fields: dict[str, str] = {}
    key = None
    for line in block.splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            key = m.group(1)
            fields[key] = m.group(2).strip().strip("\"'")
        elif key and line.startswith((" ", "\t")):
            fields[key] += " " + line.strip()
    return fields


def scan(root: Path, paths: list[Path]) -> list[dict]:
    rows = []
    for base in paths:
        candidates = [base] if base.is_file() else base.rglob("*")
        for path in candidates:
            if not path.is_file() or SKIP & set(path.parts):
                continue
            rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else path.as_posix()
            if not AGENT_FACING.search(rel):
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            meta = front(text) if path.name == "SKILL.md" else {}
            listed = path.name == "SKILL.md" and meta.get("disable-model-invocation", "").lower() != "true"
            rows.append({
                "path": rel,
                "bytes": len(text.encode("utf-8")),
                "always_on": bool(ALWAYS_ON.search(rel)),
                "listed_description_bytes": len(meta.get("description", "").encode("utf-8")) if listed else 0,
            })
    return sorted(rows, key=lambda r: (-r["always_on"], -r["bytes"], r["path"]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path, default=[Path(".")])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    missing = [p for p in args.paths if not p.exists()]
    if missing:
        print(f"no such path: {', '.join(map(str, missing))}", file=sys.stderr)
        return 2
    rows = scan(root, [p.resolve() for p in args.paths])
    totals = {
        "files": len(rows),
        "bytes": sum(r["bytes"] for r in rows),
        "always_on_bytes": sum(r["bytes"] for r in rows if r["always_on"]) + sum(r["listed_description_bytes"] for r in rows),
    }
    if args.json:
        print(json.dumps({"files": rows, "totals": totals}, indent=2))
        return 0
    for r in rows:
        tag = "always-on" if r["always_on"] else (f"listed {r['listed_description_bytes']}B" if r["listed_description_bytes"] else "on-demand")
        print(f"{r['bytes']:>8}  {tag:<14} {r['path']}")
    print(f"{totals['files']} files, {totals['bytes']} bytes; {totals['always_on_bytes']} bytes load on every turn "
          "(root instruction files plus listed skill descriptions)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
