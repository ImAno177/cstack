---
name: pull-request
description: "Open a pull request a reviewer can judge in a minute: a `type/topic` branch, a Conventional Commits title, and a body with scope, blast radius, and verification. Use when opening a PR or editing its description. Not for committing (`conventional-commit`), reviewing a diff (`change-review`), or merging (`default-mode`'s shipping playbook)."
license: MIT
compatibility: Requires GitHub CLI (gh) authenticated and available
metadata:
  version: 1.3.0
---

# Pull request

1. Commit with `conventional-commit`. Work on a task branch `<type>/<topic>` (e.g. `fix/merge-gate-sha`) holding only this task's commits, or the branch the host assigned. If behind the base, merge it in; never force-push.
2. Read `git log <base>..HEAD` and `git diff <base>...HEAD` in full.
3. Fill the repository's PR template if it has one. Otherwise write, in order: what changed and why in one paragraph; `Scope:` what it leaves out; `Blast radius:` what else could break, with `file:line`; `Verification:` the commands run and results. No `Test plan` heading, checkbox lists, or diff recap. Run `unslop` on it and add any attribution line the host requires.
4. Write the body to a file, `git push -u origin HEAD`, then `gh pr create --title "<type>(<scope>): <subject>" --body-file "$BODY"`, not as a draft. Bundle small changes into one PR so it is verified once.
5. Confirm with `gh pr view --json url,title,body,isDraft` and post the URL. Opening a PR does not authorize merging it.

To edit a PR on `gh` older than 2.82.1, or when `gh pr edit` fails with "Projects (classic) is being deprecated", use `gh api -X PATCH repos/{owner}/{repo}/pulls/<n> -f title='<title>' -F body=@"$BODY"`.

If the PR already exists, edit it instead of opening another. After two failed attempts, stop and report the exact `gh` error. Never paste tokens into commands.
