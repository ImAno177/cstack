---
name: pull-request
description: "Open a pull request a reviewer can judge in a minute: a `type/topic` branch, a Conventional Commits title, and a body with scope, blast radius, and verification. Use when opening a PR or editing its description. Not for committing (`conventional-commit`), reviewing a diff (`change-review`), or merging (`default-mode`'s shipping playbook)."
license: MIT
compatibility: Requires GitHub CLI (gh) authenticated and available
metadata:
  version: 1.2.0
---

# Pull request

Read [the full guide](references/full-guide.md) before running `gh pr create` or `gh pr edit`. Check readiness with `gh auth status`.

## Not for

- Committing, reviewing or merging; those have their own skills (see description).

## Done when

- `gh pr view --json url,title,body,isDraft` shows a ready (not draft) PR whose title is `type(scope): subject` and whose body follows the guide.

## If it fails

- Read the `gh` error before retrying and change the cause (auth, unpushed branch, template, `gh` version); the guide lists the fixes. Do not relax the format to get the PR created.
