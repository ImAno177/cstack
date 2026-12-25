---
name: md-docs
class: workflow
description: >-
  Manages project documentation: CLAUDE.md, AGENTS.md, README.md, CONTRIBUTING.md, DOCS.md.
  Use when asked to update, create, or init these context files, or to trim, merge, or delete a
  repository's Markdown without losing facts. Not for general markdown editing or sentence-level
  prose style; use `technical-writing`.
---

# Markdown documentation

Decide which file holds each fact and check every claim against the repo before writing. Sentence style belongs to `technical-writing`.

## Rules

- Verify each command, path, and claim against the current code; mark what you could not run as unverified.
- When condensing, keep rules on who may act, external-action limits, and proof standards.
- Create CONTRIBUTING.md or DOCS.md only when asked.
- Before overwriting, copy the file to a fresh `mktemp FILE.backup.XXXXXX` path and report it; stop if the copy fails. Never replace or delete an existing backup.
- In a monorepo, read [monorepo.md](./references/monorepo.md) first, and list the targets for confirmation before writing more than 3 files.
- Flags: `--dry-run` (diff only), `--preserve` (fix inaccuracies only), `--minimal`, `--thorough`.

## AGENTS.md and CLAUDE.md

AGENTS.md is the cross-host file. Claude Code 2.1.277+ reads it natively only when no `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md` exists in or above the working directory, so flag any of those. For hosts that read only CLAUDE.md, offer a CLAUDE.md holding `@AGENTS.md`; offer a symlink only when no contributor uses Windows. Run `mv CLAUDE.md AGENTS.md` only in an init or update workflow, when AGENTS.md is absent, and after the user confirms. Details: [init-agents.md](./references/init-agents.md).

## References

- Update or create a context file, README, CONTRIBUTING, or API docs: [documentation-workflows.md](./references/documentation-workflows.md), plus [update-agents.md](./references/update-agents.md), [update-readme.md](./references/update-readme.md), [update-contributing.md](./references/update-contributing.md).
- Trim, merge, or delete Markdown: [prune-docs.md](./references/prune-docs.md).
- What belongs in a context file: [context-content-and-writing.md](./references/context-content-and-writing.md).

## Report

Per file: `[OK] Updated <file>` with each change and how it was verified (ran, inspected, not run) and the backup path, or `[--] <file> not found (skipped)`. Grep every path you touched for stale names before reporting.
