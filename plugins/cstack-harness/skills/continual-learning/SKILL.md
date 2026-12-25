---
name: continual-learning
description: "Help an agent improve its reusable skills, rules, and memory from ordered task experience with audit, replay, transfer checks, and retirement. Use when a learning should persist across many episodes and its retention must be measured. Not for mining one episode into skill edits; use `reflect` (cstack plugin)."
license: MIT
---

# Continual learning

Turn experience into a lasting skill, rule, or memory change, and prove it helps later tasks without hurting earlier ones. One episode's lessons go to `reflect` (cstack); stale wording for an old model goes to [prompt-audit](../prompt-audit/SKILL.md). This changes the agent's files, never the model.

1. Record the episode: task, action, outcome, feedback, evaluator, host, privacy class. Keep user-specific facts apart from general guidance.
2. Check the current skills and rules for overlap, conflict, stale assumptions, and privacy risk.
3. Prefer a narrow, reversible candidate. One contradicting episode does not overturn a working rule.
4. Replay prior tasks, the trigger task, held-out related tasks, and protected unrelated tasks, with the evaluator outside the learner's write scope. Track `A[i,j]`, the score on task `j` after update `i`.
5. Promote only if the target improves and protected tasks stay within fixed tolerances; record provenance, evidence, and rollback. Reject after two failed revisions and log why.
6. Retire stale, contradicted, unsafe, private, or unused entries.

Changing the evaluator, task order, or prompt voids earlier cells; replay them. Metrics and the promotion gate: [the evaluation protocol](references/agent-evaluation.md); research basis: [papers](references/papers.md).
