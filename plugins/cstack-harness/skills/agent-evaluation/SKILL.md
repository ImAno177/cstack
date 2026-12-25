---
name: agent-evaluation
description: Evaluate an agent workflow across representative repeated tasks using outcome, trajectory, reliability, cost, latency, and cleanup evidence. Use when comparing models, skills, hooks, prompts, or agent configurations; not for a single code test. To compare independent alternatives use `arena` (cstack plugin); to promote learnings across episodes use `continual-learning`.
---

# Agent evaluation

Evaluate the whole agent and harness, not just the final message.

## Design

- Freeze model, host, tools, prompts, skills, repo state, and permissions; change one variable at a time against a baseline.
- Use a fixed, representative task set: short, multi-step, long-horizon, recovery, handoff. Run each task 3+ times, 5+ for small differences.
- Fix the evaluator and stopping rule before running, outside the candidate's write scope. Use `arena` (cstack) only when the alternatives themselves are under test.

## Measure

- Final and trajectory correctness, false and partial completion (checked on the real artifact), tool errors, retries, loops, timeouts, cleanup, latency, tokens, and cost.
- Report per task and aggregate (pass@1, variance, failure categories), with protected regressions shown apart from the average.
- Attribute each failure to model, harness, environment, task, or evaluator before editing anything.
- A gain over budget, or one hiding a protected regression, is rejected. A self-reported lesson is a hypothesis until an external check confirms it.

Report the verdict, sample size, configuration, per-task table, evidence paths, and uncertainty. If the task set or evaluator changed after seeing results, or variance still exceeds the effect after doubling runs, call it inconclusive.
