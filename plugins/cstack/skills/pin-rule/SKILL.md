---
name: pin-rule
description: Pin a rule the user states in chat so it survives context compaction and long sessions. Use when the user says to always or never do something for this project or for all work, or asks to remember a rule. Not for facts or preferences the user did not state as a rule; those belong in memory.
---

# Pin a rule

The host reloads `CLAUDE.md` at session start and after compaction, so a rule written there survives what conversation text does not.

1. Restate the rule as one actionable line with scope, reason, and any exception, in positive form ("ask before deleting files under `data/`").
2. Add it to the project's `CLAUDE.md` (or the file it imports, such as `AGENTS.md`), or to `~/.claude/CLAUDE.md` for all projects.
3. Replace a rule it supersedes; add no duplicates.
4. Quote the line and path to the user. If you cannot write the file, give them both.
