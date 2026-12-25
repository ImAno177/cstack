---
name: pin-rule
description: Pin a rule the user states in chat so it survives context compaction and long sessions. Use when the user says to always or never do something for this project or for all work, or asks to remember a rule. Not for facts or preferences the user did not state as a rule; those belong in memory.
---

# Pin a rule

cstack's `standing-rules` hook re-injects pinned rules at session start, after compaction, into subagents, and every few prompts, so they survive what conversation text does not.

1. Restate the rule as one actionable line with scope, reason, and any exception, in positive form ("ask before deleting files under `data/`").
2. Write to `.claude/pinned-rules.md` for this project, or `~/.claude/pinned-rules.md` for all projects.
3. Replace a rule it supersedes; add no duplicates. Append it as one `- ` line.
4. Keep the file under 2,000 characters (the hook truncates past that); ask which rule to drop if needed.
5. Quote the pinned line and path to the user. If you cannot write the file, give them both.
