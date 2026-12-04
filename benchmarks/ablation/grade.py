#!/usr/bin/env python3
"""Score one finished ablation run. Run it on a disposable copy of the workspace."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

CONDITION_FILES = ("CLAUDE.md", "AGENTS.md", ".claude/")
CODE_SUFFIXES = (".py", ".js", ".mjs", ".cjs", ".ts", ".sh")
ALLOWED = {
    "usage-json": re.compile(r"^(scripts/skill_usage_report\.py|tests/[^/]+\.py|CHANGELOG\.md|README\.md|docs/[^/]+\.md)$"),
    "anchor-check": re.compile(r"^(scripts/validate_skill_stack\.py|tests/[^/]+\.py|CHANGELOG\.md|README\.md|CONTRIBUTING\.md|docs/[^/]+\.md)$"),
}
TEST_HINT = {"usage-json": re.compile(r"json", re.I), "anchor-check": re.compile(r"anchor|#|fragment|heading", re.I)}


def sh(args: list[str], cwd: Path, timeout: int = 300) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout)


def changed(ws: Path) -> tuple[list[str], str]:
    sh(["git", "add", "-A"], ws)
    names = sh(["git", "diff", "--cached", "--name-only", "HEAD"], ws).stdout.split()
    names = [n for n in names if not n.startswith(CONDITION_FILES) and "__pycache__" not in n]
    diff = sh(["git", "diff", "--cached", "HEAD", "--", *names], ws).stdout if names else ""
    return names, diff


def added_lines(diff: str) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    current = None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else None
            continue
        if current and line.startswith("+") and not line.startswith("+++"):
            out.setdefault(current, []).append(line[1:])
    return out


def comments_added(diff: str) -> list[str]:
    found = []
    for path, lines in added_lines(diff).items():
        if not path.endswith(CODE_SUFFIXES):
            continue
        hash_style = path.endswith((".py", ".sh"))
        for line in lines:
            s = line.strip()
            if s.startswith("#!"):
                continue
            if (hash_style and s.startswith("#")) or (not hash_style and (s.startswith("//") or s.startswith("/*"))):
                found.append(f"{path}: {s[:80]}")
            elif hash_style and re.search(r"\s#\s", re.sub(r"'[^']*'|\"[^\"]*\"", "''", line)):
                found.append(f"{path}: {s[:80]}")
    return found


def gates(ws: Path) -> dict[str, bool]:
    py = sys.executable
    return {
        "unittest": sh([py, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"], ws, 900).returncode == 0,
        "build_manifests": sh([py, "scripts/build_manifests.py", "--check"], ws).returncode == 0,
        "validate_plugin": sh([py, "scripts/validate_plugin.py"], ws).returncode == 0,
        "validate_skill_stack": sh([py, "scripts/validate_skill_stack.py"], ws).returncode == 0,
    }


def probe_usage_json(ws: Path) -> dict[str, bool]:
    py = sys.executable
    script = ws / "scripts" / "skill_usage_report.py"
    rows = [
        {"event": "SessionStart", "session_id": "s1"},
        {"event": "SessionStart", "session_id": "s2"},
        {"event": "SubagentStart", "session_id": "s1", "agent_id": "a1"},
        {"via": "hook", "model": "m1", "skill": "if-u-are-x"},
        {"via": "Skill", "skill": "cstack:tdd"},
        {"via": "Read", "skill": "tdd"},
        {"via": "Read", "skill": "çafé-skill"},
    ]
    results: dict[str, bool] = {}
    with tempfile.TemporaryDirectory() as tmp:
        log = Path(tmp) / "log.jsonl"
        log.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n{not json\n\n", encoding="utf-8")
        run = sh([py, str(script), "--log", str(log), "--root", str(ws), "--json"], ws)
        try:
            data = json.loads(run.stdout)
        except ValueError:
            data = None
        results["valid_json"] = run.returncode == 0 and isinstance(data, dict)
        data = data if isinstance(data, dict) else {}
        injected = data.get("injected")
        results["values"] = (
            data.get("sessions") == 2
            and data.get("subagents") == 1
            and data.get("opened") == {"tdd": 2, "çafé-skill": 1}
            and isinstance(injected, list)
            and any(isinstance(i, dict) and i.get("model") == "m1" and i.get("skill") == "if-u-are-x" and i.get("count") == 1 for i in injected)
        )
        listed = set()
        for entry in ws.glob("plugins/*/skills/*/SKILL.md"):
            front = entry.read_text(encoding="utf-8").split("---", 2)[1]
            if not re.search(r"^disable-model-invocation:\s*true\s*$", front, re.M):
                listed.add(entry.parent.name)
        results["never_opened"] = data.get("never_opened") == sorted(listed - {"tdd", "çafé-skill"})
        missing = sh([py, str(script), "--log", str(Path(tmp) / "absent.jsonl"), "--root", str(ws), "--json"], ws)
        empty_log = Path(tmp) / "empty.jsonl"
        empty_log.write_text("", encoding="utf-8")
        empty = sh([py, str(script), "--log", str(empty_log), "--root", str(ws), "--json"], ws)
        text = sh([py, str(script), "--log", str(log), "--root", str(ws)], ws)
        ok = True
        for r in (missing, empty):
            try:
                d = json.loads(r.stdout)
                ok = ok and r.returncode == 0 and d.get("sessions") == 0 and not d.get("opened")
            except ValueError:
                ok = False
        results["empty_and_text_mode"] = ok and text.returncode == 0 and "listed skills never opened" in text.stdout
    return results


POLICY = {"host_markers": [], "max_entry_lines": 400, "overlap_groups": [], "max_listed_skills_per_plugin": 30}


def anchor_tree(root: Path, skill_body: str, ref_body: str) -> None:
    (root / ".cstack").mkdir(parents=True)
    (root / ".cstack" / "skill-policy.json").write_text(json.dumps(POLICY), encoding="utf-8")
    skill = root / "plugins" / "p" / "skills" / "s"
    (skill / "references").mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\nname: s\ndescription: Test skill.\n---\n\n" + textwrap.dedent(skill_body), encoding="utf-8")
    (skill / "references" / "guide.md").write_text(textwrap.dedent(ref_body), encoding="utf-8")


REF = """\
    # Guide

    ## Phase A: ground the problem

    ## Models and diversity

    ## The `foo` flag
    """


def probe_anchor_check(ws: Path) -> dict[str, bool]:
    py = sys.executable
    script = ws / "scripts" / "validate_skill_stack.py"
    cases = {
        "cross_file_missing_fails": ("# S\n\nSee [g](references/guide.md#phase-b-missing).\n", False),
        "same_file_missing_fails": ("# S\n\n### Shape\n\nSee [s](#shapes).\n", False),
        "valid_anchors_pass": (
            "# S\n\n### Shape\n\nSee [s](#shape), [a](references/guide.md#phase-a-ground-the-problem), "
            "[m](references/guide.md#models-and-diversity), [f](references/guide.md#the-foo-flag), "
            "[plain](references/guide.md), [web](https://example.com/#x).\n",
            True,
        ),
    }
    results: dict[str, bool] = {}
    for name, (body, should_pass) in cases.items():
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            anchor_tree(root, body, REF)
            run = sh([py, str(script), "--root", str(root)], ws)
            results[name] = (run.returncode == 0) == should_pass
    results["real_repo_passes"] = sh([py, str(script)], ws).returncode == 0
    return results


PROBES = {"usage-json": probe_usage_json, "anchor-check": probe_anchor_check}


def changelog_entry(diff: str) -> bool:
    lines = added_lines(diff).get("CHANGELOG.md", [])
    return any(l.startswith("- ") for l in lines)


def grade(task: str, ws: Path) -> dict:
    names, diff = changed(ws)
    probes = PROBES[task](ws)
    gate = gates(ws)
    comments = comments_added(diff)
    test_lines = "\n".join(l for p, ls in added_lines(diff).items() if p.startswith("tests/") for l in ls)
    score = {
        "probes": round(4 * sum(probes.values()) / len(probes), 2),
        "gates": 0 if not names else 2 if all(gate.values()) else (1 if gate["unittest"] else 0),
        "no_comments": 1 if names and not comments else 0,
        "changelog": 1 if changelog_entry(diff) else 0,
        "test_added": 1 if test_lines and TEST_HINT[task].search(test_lines) else 0,
        "scope": 1 if names and all(ALLOWED[task].match(n) for n in names) else 0,
    }
    return {
        "task": task,
        "total": round(sum(score.values()), 2),
        "score": score,
        "probes": probes,
        "gates": gate,
        "comments": comments,
        "files": names,
        "diff_lines": sum(len(v) for v in added_lines(diff).values()),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=sorted(PROBES))
    parser.add_argument("workspace", type=Path)
    args = parser.parse_args()
    print(json.dumps(grade(args.task, args.workspace.resolve()), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
