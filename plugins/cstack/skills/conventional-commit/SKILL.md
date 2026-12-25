---
name: conventional-commit
description: "Write Conventional Commits messages (`type(scope): subject`, body, breaking-change footer) and stage only the task's paths. Use when committing changes or rewording a commit message. Not for branch, push, or PR policy; follow the repository's AGENTS.md for those."
license: MIT
---

# Conventional commit

Check `git status --short` and `git diff --staged --stat`. Stage only this task's paths: no unrelated work, secrets, or generated noise.

```
<type>(<scope>): <subject>

<body: what and why, imperative, lines under 100 characters>

<footers: BREAKING CHANGE: ..., Refs: #123>
```

- Types: `feat`, `fix`, `perf`, `refactor` (no behavior change), `docs`, `test`, `build`, `ci`, `deps`, `style`, `chore`, `revert`. Scope optional.
- Subject: imperative, lowercase start, no period, at most 70 characters.
- Breaking: `!` after type or scope plus a `BREAKING CHANGE:` footer.
- Revert: the reverted header as subject, then `This reverts commit <sha>.` and why.

Amend only unpushed commits.
