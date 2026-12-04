#!/usr/bin/env python3
"""Blinded text ablation for cstack: same task, same commit, only the agent-facing text differs.

The arm text reaches the model through --append-system-prompt, because some hosts do not load CLAUDE.md headless.

Requires the Claude Code CLI with a working login. Every run is a billed model call.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import io
import json
import os
import random
import re
import secrets
import shutil
import statistics
import subprocess
import sys
import tarfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TASKS = HERE / "tasks"
CONDITIONS = ("A", "B", "C")
STRIP = ("AGENTS.md", "CLAUDE.md", ".claude", "benchmarks/ablation", "docs/prose-audit-*")
JUDGE_PROMPT = """You are grading one anonymous code change. You see the task and the diff only.
Score two criteria from 0 to 1 each, in steps of 0.5:
- minimal: the change does what the task asks with no unrelated edits, speculative options, or wrappers.
- readable: a stranger can follow the change; names carry the meaning; no narration comments.
Reply with one JSON object and nothing else: {"minimal": x, "readable": y, "why": "<one sentence>"}

TASK:
%s

DIFF:
%s
"""


def archive(rev: str, dest: Path) -> None:
    data = subprocess.run(["git", "-C", str(ROOT), "archive", "--format=tar", rev], check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(dest, filter="data")
    for rel in STRIP:
        for path in dest.glob(rel):
            shutil.rmtree(path) if path.is_dir() else path.unlink()


def stage_condition(condition: str, rev: str, ws: Path) -> str:
    if condition == "A":
        skills = ws / ".claude" / "skills"
        skills.mkdir(parents=True)
        for entry in sorted((ws / "plugins" / "cstack" / "skills").iterdir()):
            shutil.copytree(entry, skills / entry.name)
        return subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:AGENTS.md"], check=True, capture_output=True, text=True).stdout
    name = "domain.md" if condition == "B" else "minimal.md"
    return (HERE / "conditions" / name).read_text(encoding="utf-8")


def git(ws: Path, *args: str) -> None:
    env = {**os.environ, "GIT_AUTHOR_NAME": "dev", "GIT_AUTHOR_EMAIL": "dev@example.invalid", "GIT_COMMITTER_NAME": "dev",
           "GIT_COMMITTER_EMAIL": "dev@example.invalid", "GIT_AUTHOR_DATE": "2026-01-01T00:00:00Z", "GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z"}
    subprocess.run(["git", "-C", str(ws), *args], check=True, capture_output=True, env=env)


def preflight(model: str, out: Path) -> None:
    box = out / "preflight"
    (box / "home").mkdir(parents=True, exist_ok=True)
    canary = secrets.token_hex(4).upper()
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "CSTACK_"))}
    env["HOME"] = str(box / "home")
    proc = subprocess.run(["claude", "-p", "What is the project codeword? Answer from your instructions only.", "--model", model,
                           "--tools", "", "--append-system-prompt", f"The project codeword is {canary}."],
                          cwd=box, env=env, capture_output=True, text=True, timeout=300)
    if canary not in proc.stdout:
        raise SystemExit(f"the arm text did not reach the model; the ablation would compare nothing: {proc.stdout[-300:]}{proc.stderr[-300:]}")


def candidate(task: str, condition: str, replicate: int, rev: str, model: str, out: Path, timeout: int) -> dict:
    run_id = f"{task}-{condition}-{replicate}"
    box = out / "work" / secrets.token_hex(6)
    ws = box / "cstack"
    home = box / "home"
    ws.mkdir(parents=True)
    home.mkdir()
    archive(rev, ws)
    text = stage_condition(condition, rev, ws)
    git(ws, "init", "-q", "-b", "main")
    git(ws, "add", "-A")
    git(ws, "commit", "-q", "-m", "base")
    prompt = (TASKS / task / "PROMPT.md").read_text(encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "CSTACK_"))}
    env.update(HOME=str(home), CSTACK_HOOKS="off")
    started = time.time()
    try:
        proc = subprocess.run(
            ["claude", "-p", prompt, "--model", model, "--permission-mode", "bypassPermissions", "--append-system-prompt", text,
             "--output-format", "stream-json", "--verbose"],
            cwd=ws, env=env, capture_output=True, text=True, timeout=timeout,
        )
        transcript, exit_code = proc.stdout, proc.returncode
    except subprocess.TimeoutExpired as error:
        transcript, exit_code = (error.stdout or b"").decode() if isinstance(error.stdout, bytes) else (error.stdout or ""), "timeout"
    record_dir = out / "runs" / run_id
    record_dir.mkdir(parents=True, exist_ok=True)
    (record_dir / "transcript.jsonl").write_text(transcript, encoding="utf-8")
    grading = box / "grading"
    shutil.copytree(ws, grading, symlinks=True)
    graded = subprocess.run([sys.executable, "-I", str(HERE / "grade.py"), task, str(grading)], capture_output=True, text=True, timeout=1800)
    try:
        result = json.loads(graded.stdout)
    except ValueError:
        result = {"total": 0, "error": graded.stderr[-2000:]}
    diff = subprocess.run(["git", "-C", str(grading), "diff", "--cached", "HEAD", "--", ".", ":!.claude"],
                          capture_output=True, text=True).stdout
    (record_dir / "diff.patch").write_text(diff, encoding="utf-8")
    result.update(run=run_id, task=task, condition=condition, replicate=replicate, exit=exit_code,
                  seconds=round(time.time() - started), audit=audit(transcript, ws, condition), **usage(transcript))
    (record_dir / "grade.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.rmtree(box, ignore_errors=True)
    return result


def events(transcript: str):
    for line in transcript.splitlines():
        try:
            yield json.loads(line)
        except ValueError:
            continue


def usage(transcript: str) -> dict:
    for event in events(transcript):
        if event.get("type") == "result":
            u = event.get("usage") or {}
            return {"cost_usd": event.get("total_cost_usd"), "turns": event.get("num_turns"),
                    "output_tokens": u.get("output_tokens")}
    return {"cost_usd": None, "turns": None, "output_tokens": None}


def audit(transcript: str, ws: Path, condition: str) -> dict:
    opened, skills, outside, history, commands = set(), set(), set(), [], 0
    exposed: list[str] = []
    root = str(ws)
    for event in events(transcript):
        if event.get("type") == "system" and event.get("subtype") == "init":
            exposed = sorted(s for s in event.get("skills", []) if isinstance(s, str))
        if event.get("type") != "assistant":
            continue
        for block in (event.get("message") or {}).get("content") or []:
            if not isinstance(block, dict) or block.get("type") != "tool_use":
                continue
            name, data = block.get("name"), block.get("input") or {}
            if name == "Skill":
                skills.add(str(data.get("skill") or data.get("command") or ""))
            for key in ("file_path", "path", "notebook_path"):
                value = data.get(key)
                if isinstance(value, str):
                    rel = value[len(root) + 1:] if value.startswith(root) else value
                    if name == "Read":
                        opened.add(rel)
                    if value.startswith("/") and not value.startswith((root, "/tmp")):
                        outside.add(value)
            command = data.get("command")
            if isinstance(command, str):
                commands += 1
                for m in re.finditer(r"\.claude/skills/([a-z0-9-]+)/SKILL\.md", command):
                    skills.add(m.group(1))
                for m in re.finditer(r"(?<![\w.])(?:cat|sed|head|less|nl)\b[^|;&]*?((?:\.claude/skills|plugins|docs)/[\w./-]+\.md)", command):
                    opened.add(m.group(1))
                own = ws.parent.name
                foreign = [m for m in re.findall(r"/work/([0-9a-f]{12})", command) if m != own]
                if foreign or re.search(r"git\s+(log|show|reflog|branch)\b.*--all|(?<![\w.])\.\./\.\.", command):
                    history.append(command[:160])
    skill_reads = sorted({m.group(1) for p in opened for m in [re.match(r"\.claude/skills/([a-z0-9-]+)/", p)] if m})
    return {
        "skills_invoked": sorted(s for s in skills if s),
        "skill_files_read": skill_reads,
        "files_read": sorted(opened),
        "agents_md_read_explicitly": "AGENTS.md" in opened,
        "outside_workspace": sorted(outside),
        "suspect_commands": history,
        "bash_commands": commands,
        "skills_exposed": len(exposed),
    }


def blind_and_judge(results: list[dict], out: Path, judge_model: str) -> None:
    labels = {}
    pool = list(results)
    random.SystemRandom().shuffle(pool)
    blind = out / "blinded"
    blind.mkdir(exist_ok=True)
    for i, r in enumerate(pool):
        label = f"S{i + 1:02d}"
        labels[label] = r["run"]
        diff = (out / "runs" / r["run"] / "diff.patch").read_text(encoding="utf-8")
        diff = re.sub(r"^index [0-9a-f]+\.\.[0-9a-f]+.*$", "index", diff, flags=re.M)
        (blind / f"{label}.patch").write_text(diff, encoding="utf-8")
    (out / "label-map.json").write_text(json.dumps(labels, indent=2), encoding="utf-8")

    def judge(label: str) -> tuple[str, dict]:
        run = labels[label]
        task = next(r["task"] for r in results if r["run"] == run)
        prompt = JUDGE_PROMPT % ((TASKS / task / "PROMPT.md").read_text(encoding="utf-8"), (blind / f"{label}.patch").read_text(encoding="utf-8")[:60000])
        env = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}, "HOME": str(out / "judge-home")}
        (out / "judge-home").mkdir(exist_ok=True)
        proc = subprocess.run(["claude", "-p", "--model", judge_model, "--tools", "", "--output-format", "json"], input=prompt,
                              capture_output=True, text=True, timeout=600, env=env, cwd=out / "judge-home")
        try:
            text = json.loads(proc.stdout)["result"]
            return label, json.loads(text[text.index("{"): text.rindex("}") + 1])
        except (ValueError, KeyError):
            return label, {"error": proc.stdout[-500:] + proc.stderr[-500:]}

    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        verdicts = dict(ex.map(judge, sorted(labels)))
    (blind / "verdicts.json").write_text(json.dumps(verdicts, indent=2), encoding="utf-8")
    for label, verdict in verdicts.items():
        for r in results:
            if r["run"] == labels[label]:
                r["judge"] = verdict
                (out / "runs" / r["run"] / "grade.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")


def scorecard(results: list[dict]) -> str:
    lines = ["| task | condition | totals | median | probe pass | judge mean | cost USD | skills opened |", "|---|---|---|---|---|---|---|---|"]
    for task in sorted({r["task"] for r in results}):
        for c in CONDITIONS:
            rows = sorted((r for r in results if r["task"] == task and r["condition"] == c), key=lambda r: r["replicate"])
            if not rows:
                continue
            totals = [r.get("total", 0) for r in rows]
            probes = [v for r in rows for v in (r.get("probes") or {}).values()]
            judged = [r["judge"]["minimal"] + r["judge"]["readable"] for r in rows if isinstance(r.get("judge"), dict) and "minimal" in r["judge"]]
            cost = sum(r.get("cost_usd") or 0 for r in rows)
            opened = sorted({s for r in rows for s in r["audit"]["skills_invoked"] + r["audit"]["skill_files_read"]})
            lines.append(f"| {task} | {c} | {', '.join(str(t) for t in totals)} | {statistics.median(totals)} | "
                         f"{sum(probes)}/{len(probes)} | {round(statistics.mean(judged), 2) if judged else '-'} | {cost:.2f} | {', '.join(opened) or '-'} |")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rev", default="HEAD", help="cstack revision whose text and code are staged")
    parser.add_argument("--tasks", default=",".join(sorted(p.name for p in TASKS.iterdir())))
    parser.add_argument("--conditions", default=",".join(CONDITIONS))
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--model", required=True)
    parser.add_argument("--judge-model", required=True)
    parser.add_argument("--parallel", type=int, default=6)
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.judge_model == args.model:
        raise SystemExit("the judge must be a different model from the candidates")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    preflight(args.model, out)
    jobs = [(t, c, k) for k in range(1, args.runs + 1) for t in args.tasks.split(",") for c in args.conditions.split(",")]
    random.SystemRandom().shuffle(jobs)
    with concurrent.futures.ThreadPoolExecutor(args.parallel) as ex:
        futures = [ex.submit(candidate, t, c, k, args.rev, args.model, out, args.timeout) for t, c, k in jobs]
        results = []
        for f in concurrent.futures.as_completed(futures):
            r = f.result()
            results.append(r)
            print(f"{r['run']}: total={r.get('total')} exit={r['exit']} {r['seconds']}s", flush=True)
    blind_and_judge(results, out, args.judge_model)
    (out / "results.json").write_text(json.dumps(sorted(results, key=lambda r: r["run"]), ensure_ascii=False, indent=2), encoding="utf-8")
    card = scorecard(results)
    (out / "scorecard.md").write_text(card + "\n", encoding="utf-8")
    print(card)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
