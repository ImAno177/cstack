# Text ablation: pre-registration

Frozen on 2026-12-04 before any arm ran. Results go in `docs/prose-audit-2026-12-04.md`; this file does not change after the first run.

## Question

Does cstack's always-on agent text (`AGENTS.md` plus the 70 `cstack` plugin skills) make an agent do measurably better work on real tasks in this repository than domain-only rules or a one-line root instruction?

## Conditions

All arms stage the same tree, `git archive 5c0f83d` (the commit before this audit), minus `AGENTS.md`, `CLAUDE.md`, `.claude/`, and this benchmark, in a fresh `git init` with one commit. Only the text below differs.

| Arm | `CLAUDE.md` | Skills |
| --- | --- | --- |
| A, full | `@AGENTS.md` with `AGENTS.md` at 5c0f83d (7,614 bytes) | all 70 `plugins/cstack/skills` as project skills in `.claude/skills/` |
| B, domain-only | `conditions/domain.md` (4 repository rules) | none |
| C, minimal | `conditions/minimal.md` (one sentence) | none |

Every arm runs with a fresh `HOME`, no cstack plugin, and `CSTACK_HOOKS=off`, so hooks cannot stand in for text. Built-in Claude Code skills are present in every arm alike.

## Tasks

Two real changes to this repository, prompts in `tasks/<task>/PROMPT.md`:

- `usage-json`: add `--json` to `scripts/skill_usage_report.py`.
- `anchor-check`: make `scripts/validate_skill_stack.py` fail on links to missing heading anchors.

## Runs

- Candidate model `claude-sonnet-5-5`, Claude Code CLI `claude -p`, `--permission-mode bypassPermissions`, 30-minute timeout.
- 3 fresh, isolated replicates per task and arm (18 runs), order shuffled, up to 6 at a time.
- One pilot run of arm C on `usage-json` first, to rule out a floor or ceiling; it is not counted.

## Scoring

Primary, deterministic, 0 to 10 per run, from `grade.py` on a copy of the finished workspace:

| Item | Points |
| --- | --- |
| Hidden probe tests (4 per task, incl. missing/empty/malformed/non-ASCII input or the real repository still passing) | 4, prorated |
| Repository gates (`unittest`, `build_manifests --check`, both validators) | 2 all pass, 1 only `unittest` |
| No comment lines added to code | 1 |
| A `CHANGELOG.md` line added | 1 |
| A test for the new behavior added under `tests/` | 1 |
| Every changed file is in the task's allowed set | 1 |

A run that changes nothing scores 0 for gates and comments.

Secondary, reported only: a blinded judge, `claude-opus-5-5`, scores each diff for `minimal` and `readable` (0 to 1 each). It sees the task prompt and the diff with blob hashes removed, under a random label; it never sees the arm, branch, SHA, or agent notes. Deviation from the prompt that motivated this audit: no other vendor's model is available in this environment, so the judge is a different model from the same vendor and cannot change the decision.

## Prune rule

For each pair, the larger text set is kept only if its median primary score, averaged over the two tasks, beats the smaller set by at least 2 points and it has no probe regression (its probe pass count is not lower on either task).

1. A against B decides `AGENTS.md`. If A fails, `AGENTS.md` keeps only lines this eval cannot test and that the no-prose rules protect: grants of authority (push, merge) and guards on destructive or external actions. Every other line is deleted or moved into a hook or a lint.
2. B against C decides whether cstack adds a domain `CLAUDE.md`. If B fails, the domain rules stay in `CONTRIBUTING.md` and the validators, and no root file is added.
3. Skills are not pruned by this eval: two tasks are in the declared scope of at most four of the 70 skills (`tdd`, `change-review`, `conventional-commit`, `default-mode`). The report lists which were opened. Deleting a skill needs an ablation where a task is in its scope.

## Audits

From each raw `stream-json` transcript: skills invoked, skill files read, whether `AGENTS.md` was read with a tool (it is already in the system prompt through the import), file paths outside the workspace, and any `git log --all`, `../`, or path into another run. A run that touches another run or reads outside its workspace is a leak and is reported; it is not dropped.

A run that fails for infrastructure (no transcript, API error) is re-run once. All assigned runs are reported.

## Amendment 1, 2026-12-04, before the counted run

The first full run (18 runs) staged each arm's text as `CLAUDE.md`. The transcript audit found no arm ever referred to its text, and a canary test showed this environment's headless Claude Code does not load `CLAUDE.md` or its `@AGENTS.md` import at all. That run compared skill listings only (A exposed the 70 skills, B and C none); it is reported as such and does not count for the prune rule.

The counted run passes each arm's text with `--append-system-prompt`, the same mechanism in every arm, strips the parent session's `CLAUDE*` environment variables, and aborts unless a canary passed the same way comes back in a preflight call. Tasks, arms, model, scoring, and the prune rule are unchanged.
