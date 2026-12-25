---
name: multi-agent-workflow
description: Coordinate two or more agents for bounded parallel research, review, or implementation with isolated ownership, explicit handoffs, and independent verification. Use when delegating independent work. Not for short, sequential, or shared-state tasks (stay direct), same-task alternatives (use `arena` (cstack plugin)), or coverage slices over a large surface (use `swarm` (cstack plugin)).
---

# Multi-agent workflow

Parallel agents cost 1.5 to 4 times the tokens and often finish later. Use them only for independent parts with clear owners, alternative attempts, or independent validation. For more checking, first try one agent with a stated check list or a fresh context. With the cstack plugin, read `default-mode/references/subagents.md` before the first spawn.

## Delegate

- Split by independent question or owner. At most three concurrent agents and one level of nesting unless measurements justify more.
- Run one unit end to end before fanning out a new shape.
- Each brief names the goal, inputs, done predicate, allowed paths, forbidden actions, required evidence, result schema, and a time and retry budget.

## Isolate writes

- No two agents write the same tree, branch, file, fixture, or temp path. Give each writer its own worktree (`git worktree add <path> -b <branch> <sha>`).
- Write shared interfaces yourself before fan-out and put them in every brief.
- You own the merge; apply results one at a time.

## Reconcile

- Wait for every agent or mark it incomplete; a clean exit is not success. Check each result's paths and claims against the repo.
- Weigh evidence, not agreement. Keep each worker's caveats in your report.
- After each merge run the smallest real check, and after the last one rerun the checks on the integrated result. A code change gets a verifier that did not write it, on the current head.
- On failure, change the brief before one retry; after a second failure, do the unit yourself or report the gap.
- Remove worktrees and scratch files; keep secrets out of briefs.
