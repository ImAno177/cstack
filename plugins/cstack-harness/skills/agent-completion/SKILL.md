---
name: agent-completion
description: Establish whether an agent task actually completed after tool calls or side effects by separating attempted, executed, verified, partial, blocked, and failed states. Use when changing files, running commands, or handing off work; not for abstract explanations. For test-driven changes use `tdd` (cstack plugin); for diff review use `change-review` (cstack plugin).
---

# Agent completion

Name an observable done condition and where its true state lives before acting.

- Keep requested, attempted, executed, and verified apart. A clean exit or tool acknowledgement proves execution only.
- After each side effect, inspect the real state (`git status`, re-read the file, an API GET) and run the smallest check that could disprove completion.
- For a surface that takes outside input, run the hostile-input probes in the cstack plugin's `skills/principle-prove-it-works/SKILL.md` (read the file; it is not model-invoked).
- Timeouts, partial output, missing artifacts, and contradictory evidence mean incomplete. An edit after a check voids the check.
- Change the action or check before retrying; after two distinct attempts report blocked or failed.

Report the outcome as verified, partial, blocked, or failed, with changed paths, commands run, evidence seen, skipped checks, and remaining risk.
