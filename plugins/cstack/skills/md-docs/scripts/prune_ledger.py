"""List what a Markdown change removed that the head tree no longer holds: code spans, commands, flags, paths, numbers, links, and never/always/only rules."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

DOCS = (".md", ".mdc")
BINARY = (".png", ".jpg", ".jpeg", ".gif", ".pdf", ".woff", ".woff2", ".ico", ".zip")
CODE_SPAN = re.compile(r"`([^`\n]+)`")
LINK = re.compile(r"\]\(([^)\s#]+)(?:#[^)\s]*)?\)")
FLAG = re.compile(r"(?<![\w-])(--?[A-Za-z][\w-]*(?:=\S+)?)")
NUMBER = re.compile(r"(?<![\w.])(\d[\d,.]*(?:\s?(?:%|ms|s|KB|MB|GB|KiB|MiB|GiB|x|×|lines?|words?|chars?|characters?|bytes?|tokens?|seconds?|minutes?|hours?|days?))?)(?![\w.])")
IDENT = re.compile(r"[A-Za-z_][\w-]{2,}")
WORD = re.compile(r"[a-z0-9]+")
RULE = re.compile(r"\b(never|do not|don't|always|must|only)\b", re.IGNORECASE)
SKIP_LINE = re.compile(r"^(version|name|license|compatibility):\s")
GENERIC = {"skill", "readme", "skills", "plugins", "references", "docs", "scripts"}


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-c", "core.quotepath=false", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("*", "").replace("_", " ")).lower()


def anchors(line: str) -> set[str]:
    found = {s.strip() for s in CODE_SPAN.findall(line) if len(s.strip()) > 1}
    rest = CODE_SPAN.sub(" ", line)
    found |= set(LINK.findall(rest)) | {f for f in FLAG.findall(rest) if len(f) > 2}
    for n in NUMBER.findall(rest):
        n = n.strip().rstrip(",.")
        if sum(c.isdigit() for c in n) >= 2 or not n.isdigit():
            found.add(n)
    return {a for a in found if a}


def rules(line: str) -> list[str]:
    text = CODE_SPAN.sub("…", line).lstrip("-*0123456789. ")
    clauses = re.split(r"(?<=[.;!?])\s+", text)
    return [c.strip() for c in clauses if RULE.search(c) and len(WORD.findall(c.lower())) >= 4]


def removed_lines(diff: str) -> tuple[list[tuple[str, str]], set[str]]:
    removed, deleted, path = [], set(), None
    lines = diff.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("--- "):
            path = line[6:] if line.startswith("--- a/") else None
            if path and i + 1 < len(lines) and lines[i + 1] == "+++ /dev/null":
                deleted.add(path)
        elif line.startswith("-") and not line.startswith("---") and path and path.endswith(DOCS):
            text = line[1:].strip()
            if text and not set(text) <= set("-|: `#>*") and not SKIP_LINE.match(text):
                removed.append((path, text))
    return removed, deleted


def deleted_names(deleted: set[str]) -> set[str]:
    names = set()
    for path in deleted:
        parts = PurePosixPath(path.lower()).parts
        names |= {"/".join(parts[i:]) for i in range(len(parts))} | set(parts[:-1]) | {PurePosixPath(parts[-1]).stem}
    return names - GENERIC


def anchor_survives(anchor: str, own: str, corpus: str, gone: set[str]) -> bool:
    key = normalize(anchor)
    if key in corpus or {key.rstrip("/"), key.lstrip("./"), PurePosixPath(key).name} & gone:
        return True
    words = {w.lower() for w in IDENT.findall(anchor)}
    return bool(words) and all(w in own for w in words)


def stems(text: str) -> list[str]:
    return [w[:-1] if len(w) > 4 and w.endswith("s") else w for w in WORD.findall(text.lower())]


def rule_survives(rule: str, own_words: set[str]) -> bool:
    content = [w for w in stems(rule) if len(w) > 3]
    return bool(content) and sum(w in own_words for w in content) / len(content) >= 0.75


def lost(removed: list[tuple[str, str]], head: dict[str, str], deleted: set[str] = frozenset()) -> list[tuple[str, str, list[str]]]:
    corpus = normalize("\n".join(head.values()))
    gone = deleted_names(set(deleted))
    report, dropped = [], {}
    for path, line in removed:
        own = normalize(head.get(path, ""))
        own_words = set(stems(own))
        missing = sorted(a for a in anchors(line) if not anchor_survives(a, own, corpus, gone))
        missing += [f"rule: {r}" for r in rules(line) if not rule_survives(r, own_words)]
        if not missing:
            continue
        if path in deleted:
            dropped[path] = dropped.get(path, 0) + 1
        else:
            report.append((path, line, missing))
    report += [(path, f"deleted; {n} of its lines hold a fact or rule", ["whole file"]) for path, n in sorted(dropped.items())]
    return report


def head_files(root: Path, ref: str | None) -> dict[str, str]:
    if ref is None:
        names = git(root, "ls-files", "--cached", "--others", "--exclude-standard").splitlines()
        return {f: (root / f).read_text(encoding="utf-8", errors="replace") for f in names if not f.endswith(BINARY) and (root / f).is_file()}
    names = git(root, "ls-tree", "-r", "--name-only", ref).splitlines()
    return {f: git(root, "show", f"{ref}:{f}") for f in names if not f.endswith(BINARY)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="origin/main", help="git ref from before the prune; use the last unpruned version, not only the parent")
    parser.add_argument("--head", help="git ref to check; default is the working tree")
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="repository to check; default is the current directory")
    args = parser.parse_args()
    root = Path(git(args.repo.resolve(), "rev-parse", "--show-toplevel").strip())
    base = git(root, "merge-base", args.head or "HEAD", args.base).strip()
    diff = git(root, "diff", "-U0", "--no-renames", base, *([args.head] if args.head else []), "--")
    removed, deleted = removed_lines(diff)
    report = lost(removed, head_files(root, args.head), deleted)
    for path, line, missing in report:
        print(f"{path}: {' | '.join(missing)}\n    - {line[:200]}")
    if report:
        print(f"\n{len(report)} removed lines hold a fact or rule the head tree no longer has. Restore each one, or say in "
              "the pull request why it is dropped or which line now owns it.", file=sys.stderr)
        return 1
    print(f"every fact and rule removed since {base[:12]} is still in the head tree")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
