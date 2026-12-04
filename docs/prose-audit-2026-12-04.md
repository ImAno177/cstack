# Prose audit and text ablation, 2026-12-04

The `no-prose` workflow applied to cstack itself: inventory the agent-facing text, move every rule a machine can check into code, then keep what is left only if a pre-registered blinded ablation says it earns its place. The pre-registration is [benchmarks/ablation/PREREGISTRATION.md](../benchmarks/ablation/PREREGISTRATION.md); the raw scores, audits, and judge verdicts are in [benchmarks/ablation/results/2026-12-04/](../benchmarks/ablation/results/2026-12-04/).

## 1. Inventory

`plugins/cstack/skills/no-prose/scripts/inventory.py` at the base commit `5c0f83d` and after this change:

| | Files | Bytes | Loaded on every turn |
| --- | --- | --- | --- |
| Before | 184 | 941,663 | 21,113: `AGENTS.md` 7,614, `CLAUDE.md` 11, listed descriptions 13,462 (cstack 8,559, harness 2,975, research 1,928) |
| After | 186 | 943,504 | 15,314: `AGENTS.md` 1,337, `CLAUDE.md` 489, listed descriptions 13,462 (unchanged) |

The hook-injected `standing-rules.md` went from 489 to 306 bytes. Almost all bytes are on-demand skill bodies and references (cstack 466 kB, research 400 kB, harness 59 kB); they cost nothing until opened.

## 2. Classification and what moved into code

`AGENTS.md` at `5c0f83d`, claim by claim:

| Claim | Class | Outcome |
| --- | --- | --- |
| Keep comments out of code | Enforceable | `comment-guard` hook flags each new comment once with the fix; `check_change_rules.py` fails a PR that adds one. Prose deleted. |
| Open the `if-u-are-<model>` skill for your model | Restates | `model-skill` hook injects it. Deleted. The ablation also showed harm: Sonnet called `if-u-are-sonnet-5-5`, which does not exist, in 2 of 6 runs. |
| Route each phase to its skill (`change-review`, `tdd`, …); follow a skill's output format; name the skill used | Restates | Skill descriptions and `default-mode` already route. Deleted. |
| Follow a hook's block message | Restates | Every hook message already says what to do. Deleted. |
| Merge steps 1–4 (gate, verifier, SHA) | Enforceable, enforced | `merge-gate` and `verdict-record` block a merge without a recorded PASS for the SHA. Kept as one line, because the grant of merge authority is policy. |
| Unguessable ids, documented error format, hostile-input probes | Judgment, duplicated | Already in `principle-boundary-discipline`, `principle-prove-it-works`, and the `feature` playbook. Deleted from the always-on file. |
| Research, scope, execute, and verify advice | Judgment | Failed the ablation (below). Deleted. |
| Destructive or external action needs authorization; paths for delete and cleanup; commit and push authority; no direct pushes to shared branches; merge authority | Authority and destructive-action guards | Kept, the only lines left (1,337 bytes). |

Other text:

- `standing-rules.md` lost "run a check before reporting done" (`check-gate` enforces it) and "merge only with a verifier PASS" (`merge-gate` enforces it).
- `CONTRIBUTING.md` lost "Rules the validators enforce" (a restatement of `validate_plugin.py` and `validate_skill_stack.py`) and its changelog section (now a lint).
- `default-mode` lost its comment rule (now the hook).
- New budget: `validate_skill_stack.py` fails when `AGENTS.md`, `CLAUDE.md`, `standing-rules.md`, or a plugin's listed descriptions grow past `.cstack/skill-policy.json`, and its message names the two ways forward.

## 3. Ablation

Two real tasks in this repository with hidden probes, 3 isolated replicates per arm, Claude Code with `claude-sonnet-5-5`, hooks off, judged blind by `claude-opus-5-5`. Arm A: `AGENTS.md` at `5c0f83d` plus the 70 `cstack` skills as project skills. Arm B: four domain rules. Arm C: one sentence.

### Counted run

| Task | Arm | Scores | Median | Probes | Judge (0–2) | Cost USD |
| --- | --- | --- | --- | --- | --- | --- |
| anchor-check | A | 9, 9, 8 | 9 | 12/12 | 1.33 | 0.37 |
| anchor-check | B | 10, 10, 10 | 10 | 12/12 | 1.17 | 0.41 |
| anchor-check | C | 8, 8, 8 | 8 | 12/12 | 1.67 | 0.23 |
| usage-json | A | 8, 8, 8 | 8 | 12/12 | 1.83 | 0.27 |
| usage-json | B | 10, 10, 10 | 10 | 12/12 | 2.00 | 0.28 |
| usage-json | C | 8, 8, 8 | 8 | 12/12 | 2.00 | 0.16 |

Averaged medians: A 8.5, B 10.0, C 8.0. Every arm passed every probe; the arms differed only in the repository's change rules. B added a `CHANGELOG.md` line and a test in 6 of 6 runs; A added a test in 2 of 6 and a changelog line in none; C in none. A cost 64% more than C, B 77% more.

### Decisions under the pre-registered rule

1. A against B: A does not beat B by 2 points; it scores 1.5 lower. `AGENTS.md` keeps only authority and destructive-action guards.
2. B against C: B beats C by exactly 2.0 with no probe regression. The four domain rules become this repository's `CLAUDE.md`, word for word as tested, after `@AGENTS.md`. `check_change_rules.py` backs the same rules in CI. That is prose beside a check, kept on purpose: the check only runs in CI, after the session, and the ablation measured what the text prevents during the session.
3. Skills: not pruned, as pre-registered. In 6 A runs with 101 skills exposed, the agent opened no `cstack` skill. Its only skill call was to the nonexistent `if-u-are-sonnet-5-5`, prompted by the deleted `AGENTS.md` line. No task was in the declared scope of the other skills, so they stay until an in-scope ablation.

### Audit findings

- The first full run was void for text. The transcript audit showed no arm ever acted on its instructions, and a canary showed this environment's headless Claude Code does not load `CLAUDE.md` or its `@AGENTS.md` import at all. That run compared skill listings alone: average medians A 7.5 (70 listed skills), B 7.5, C 8.0, and no skill opened. The harness now passes arm text with `--append-system-prompt` and aborts unless a canary passed the same way comes back (amendment 1 of the pre-registration).
- No leak: each run touched only its own workspace, no run read another run, git history beyond its single commit, or a path outside its workspace and `/tmp`. The audit's own first regex flagged agents entering their own workspace; it was fixed before reporting.
- `AGENTS.md` was never opened with a tool; it reached the model only through the system prompt.

## 4. Recurring failures turned into checks

| Failure | Seen in | Now |
| --- | --- | --- |
| No `CHANGELOG.md` line | 12 of 12 A and C runs | `check_change_rules.py` in CI |
| Code changed without a test | 10 of 12 A and C runs | `check_change_rules.py` in CI |
| Narration comments | 6 of 9 `anchor-check` runs in the void run (no arm's text arrived), 0 of 9 in the counted run, including arm C, which had no comment rule | `comment-guard` hook during the session and the CI sweep. The rate swings between identical runs, so a sentence cannot be shown to control it; a check does. |
| A model with no `if-u-are` skill told to open one | 2 of 6 A runs | Instruction deleted; `model-skill` injects only skills that exist |
| Instruction file silently not loaded | the whole first run | Canary preflight in `run_ablation.py` |

## Second pass: listed descriptions and injected text

The ablation showed the 70 listed skills were never opened, so the second pass went after text loaded on every turn without changing what any skill tells an agent to do.

- Five `if-u-are-<model>` skills are no longer listed: `model-skill` injects the right one, so their listing only repeated the hook. `if-u-are-haiku-5-5` stays listed: a probe showed Claude Code does not preload a skill marked `disable-model-invocation` into a subagent, and the three Haiku subagents preload it. `validate_plugin.py` now fails on that combination.
- `model-skill` drops the Not for, Done when, and Sources sections when it injects a model skill; the files keep them for maintainers.
- Listed descriptions are capped at 400 characters (`max_listed_description_chars`); seven were shortened.

Pre-registered rule: keep the new descriptions only if no case loses more than one of its three runs and the total does not fall. A probe ran each of the 7 affected routing cases 3 times with all 87 skills installed as project skills and recorded the first skill the agent invoked: 10 of 21 before, 10 of 21 after, the same on every case. Listed description bytes fell from 13,460 to 11,309; injected model-skill text fell from 3,163–4,947 to 2,437–4,321 characters.

## Limits

One model and two small tasks in one repository; three replicates detect only large effects. The judge is another model from the same vendor, so it is reported and does not decide anything. Arm text went through `--append-system-prompt`, not `CLAUDE.md`, because the host does not load `CLAUDE.md` headless. The guards kept in `AGENTS.md`, the hook-injected text, and the skill bodies were not ablated; they need tasks that exercise them.

Re-run with `python benchmarks/ablation/run_ablation.py --rev <commit> --model <model> --judge-model <other model> --output <dir>`.
