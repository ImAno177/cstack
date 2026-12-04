---
name: no-prose
description: Audit agent-facing text (AGENTS.md, CLAUDE.md, skills, rules, prompts, architecture docs), replace every rule a machine can check with a test, lint, type, or hook, and prune the remaining text by a pre-registered blinded ablation. Use for /no-prose. cstack's prose-guard hook points here when an agent grows agent-facing text.
disable-model-invocation: true
---

# No prose

Text an agent reads is the weakest way to hold a rule: it fades as a session grows, compaction drops it, and it costs context on every turn. Keep only text that proves its value; move the rest into code.

Scope is the repository root, or the files and folders the caller names.

## 1. Inventory and classify

Run `python scripts/inventory.py [paths]` from this skill's folder against the target repository. It lists every agent-facing file with its bytes, whether it loads on every turn, and the totals. Save its output as the "before" record.

Classify each claim, not each file:

- **Restates** code, types, package scripts, or a check that already exists: delete.
- **Enforceable**: a machine can decide it. Convert it.
- **Judgment**: no check can decide it. A candidate to keep, only if it is short.

## 2. Enforce first, then delete

Apply [principle-encode-lessons-in-structure](../principle-encode-lessons-in-structure/SKILL.md).

1. Delete every restating claim.
2. Turn every enforceable claim into a type, typed API, test, lint, CI step, or hook whose failure message names the fix. Show each new check failing on a real violation, then delete the prose it replaces. Never leave the prose beside the check.
3. Keep operational, security, and authority guardrails (who may push, merge, delete, or spend) until a check that enforces them exists and passes. Never delete one on the strength of a sketch for code you did not run.
4. Shrink always-on files (`AGENTS.md`, `CLAUDE.md`, listed skill descriptions) to what no check can catch. Move task-specific judgment into an on-demand skill or a path-scoped rule.
5. Add a budget check so the always-on bytes cannot grow again without a decision.

If no text survives, or one short file keeps only guardrails, stop and report in a few lines. If the caller asked only for an audit, end with what Step 3 would test.

## 3. Ablate what survives

Follow the [eval playbook](../default-mode/playbooks/eval.md) for blinding and grading.

1. Pick 1 or 2 real tasks from the repository, each with an objective rubric and hidden probe tests (missing, empty, malformed, non-ASCII input; the real repository still passing).
2. Write the prune rule and commit it before any run, for example: drop the larger text set unless its median beats the smaller one by at least 2 points with no probe regression. Pilot one run to rule out a floor or ceiling.
3. Run 3 fresh, isolated replicates per arm on commits that differ only in the text under test:
   - A: all current instructions and skills.
   - B: domain-only instructions.
   - C: a minimal root instruction, no skills, no extra docs.
   Turn hooks off in every arm so code does not stand in for text.
4. Audit each raw transcript: which files the agent opened with a tool versus what only sat in its system prompt, and any read of git history, sibling runs, or paths outside its workspace.
5. Grade blinded diffs and built artifacts only, under random labels, with branch names, SHAs, and agent notes removed. Score with the probe tests first; a judge model from another vendor, or at least another model, scores only what the probes cannot.

## 4. Report and prune by the rule

1. Scorecard per arm: each replicate's score, the median, the spread, probe pass rate, cost, and bytes before and after.
2. Files and skills never opened, every leak or blinding defect, and each case where extra text helped or hurt.
3. Delete everything that fails the pre-registered rule. Do not argue a miss back in.
4. Turn each failure seen in more than one replicate into a test, lint, or hook, not a new paragraph.
