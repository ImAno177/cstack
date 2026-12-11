---
name: conventional-commit
description: "Write Conventional Commits messages (`type(scope): subject`, body, breaking-change footer) and stage only the task's paths. Use when committing changes or rewording a commit message. Not for branch, push, or PR policy; follow the repository's AGENTS.md for those."
license: MIT
---

# Conventional commit

Check `git status --short` and `git diff --staged --stat` first. Stage only this task's paths: no unrelated work, secrets, generated noise, or temporary files. Branch and push policy come from the repository's `AGENTS.md` or `CLAUDE.md`.

```
<type>(<scope>): <subject>

<body: what and why, in the imperative, lines under 100 characters>

<footers: BREAKING CHANGE: ..., Refs: #123>
```

- Types: `feat` (minor), `fix` (patch), `perf`, `refactor` (no behavior change), `docs`, `test`, `build`, `ci`, `deps`, `style`, `chore`, `revert`. Scope is optional.
- Subject: imperative, lowercase first letter, no trailing period, at most 70 characters.
- Breaking change: `!` after the type or scope plus a `BREAKING CHANGE:` footer.
- Revert: the reverted header as subject, then `This reverts commit <sha>.` and the reason.

```
fix(api): return 404 for deleted user accounts

The user endpoint dereferences a null record for deleted accounts and
the dashboard fails to load. Return 404 for them instead.
```

## Done when

`git log -1 --format=%B | awk 'length > 99'` prints nothing, the header follows the rules above, and the commit holds only this change.

## If it fails

Amend an unpushed commit; never rewrite a pushed one.
