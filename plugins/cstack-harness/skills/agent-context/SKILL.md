---
name: agent-context
description: Keep long-running agent work coherent with bounded phases, capped outputs, checkpoints, compact handoffs, and loop detection. Use for large repositories, many tool calls, compaction, repeated reads, or delegated work. Not for short tasks that fit in one pass.
---

# Agent context

Protect the context budget while keeping what you need to continue.

- Set the phase, scope, done condition, and next checkpoint before broad exploration.
- Cap unknown output (`| head -n 80`, `wc -l` first, `rg -l` before `rg -n`); read narrow ranges and widen on evidence.
- Keep a compact state: goal, invariants, done predicate, next action, decisions, changed paths, blockers. Store evidence as pointers (`path:line`, command, commit), not transcripts.
- Checkpoint after each milestone; after compaction or handoff, restore from the checkpoint and files rather than rereading the repo.
- When reads, retries, or plans repeat without new evidence, stop and find the cause.
- Give subagents only the context they need and ask for compact results with evidence.

Done when a fresh agent could name the goal, the verified facts, and the next action from the state summary alone.
