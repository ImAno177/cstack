---
name: pull-request
description: "Open a pull request a reviewer can judge in a minute: a `type/topic` branch, a Conventional Commits title, and a body with scope, blast radius, and verification. Use when opening a PR or editing its description. Not for committing (`conventional-commit`), reviewing a diff (`change-review`), or merging (`default-mode`'s shipping playbook)."
license: MIT
compatibility: Requires GitHub CLI (gh) authenticated and available
metadata:
  version: 1.3.0
---

# Pull request

Requires `gh auth status` to exit 0. Order: commit, check the branch, read the diff, write the body to a file, push, create.

## Steps

1. Commit everything that belongs in the PR with `conventional-commit`; leave unrelated work out.
2. Check the branch against the default branch (`gh repo view --json defaultBranchRef --jq '.defaultBranchRef.name'`): a task branch, not the default, with only this task's commits (`git log <base>..HEAD`). Name a new branch `<type>/<topic>`, the commit type plus two to four lowercase hyphenated words (`feat/skills-audit`, `fix/merge-gate-sha`); use the host's or user's branch name when one is assigned. When the branch is behind the base, merge the base in; never force-push.
3. Read `git log <base>..HEAD` and `git diff <base>...HEAD` in full before writing.
4. Write the body. Fill the repository's template when one exists (`.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE/`, `docs/pull_request_template.md`). Otherwise, in this order:
   1. What changed and why, in one short paragraph; rejected alternatives only when they matter.
   2. `Scope:` what the PR leaves out.
   3. `Blast radius:` what else could be affected, with `file:line` evidence.
   4. `Verification:` the real commands you ran and their outcomes.

   Link issues only when one exists, name areas that need careful review, and write no `Test plan` heading, no checkbox lists, and no summary that repeats the diff. Run `unslop` on the prose, keep long evidence in a linked artifact, and end with the attribution line the host or user requires, if any.
5. Write the body to a file (`BODY=$(mktemp)`) so quoting cannot mangle it, then `git push -u origin HEAD` and `gh pr create --title "<type>(<scope>): <subject>" --body-file "$BODY"`, ready for review (no `--draft`). The title follows `conventional-commit`'s types and subject rules. Keep one concern per PR; split unrelated changes.
6. Run `gh pr view --json url,title,body,isDraft`, confirm it, and post the URL. Opening a PR does not authorize a merge.

To edit an existing PR, check `gh --version`: on 2.82.1 or newer use `gh pr edit <n> --title ... --body-file "$BODY"`; on older versions, or when `gh pr edit` fails with "Projects (classic) is being deprecated", use `gh api -X PATCH repos/{owner}/{repo}/pulls/<n> -f title='<title>' -F body=@"$BODY"`.

## Not for

- Committing, reviewing or merging; those have their own skills (see description).

## Done when

- `gh pr view --json url,title,body,isDraft` shows a ready (not draft) PR whose title is `type(scope): subject` and whose body follows step 4.

## If it fails

- No upstream or unpushed commits: `git push -u origin HEAD`, then retry. The PR already exists: edit it, do not create a second. Auth errors: fix the login with `gh auth status`; never paste tokens into commands.
- Change the cause before retrying, and stop and report after two failed attempts with the exact `gh` error. Do not relax the format to get the PR created.

## Example

```
fix(billing): bill late orders on the shop's local day
```

```markdown
Orders placed after local midnight were billed on the previous day, because the nightly job read "today" from the UTC server clock. The job now computes the day in the shop's time zone, so accounting no longer corrects those orders by hand. Fixes #<issue>.

Scope: only `billing/close_day.py` and its test. The invoice template and CSV export are untouched.

Blast radius: `close_day()` has one caller (`billing/jobs.py:L18`). Reports read stored dates, so they do not change.

Review closely: the time zone comes from `SHOP_TZ` in `billing/config.py:L5`.

Verification: `pytest tests/billing/test_close_day.py` failed before the fix and passes after (4 passed). `ruff check billing` reports no issues.

<attribution line required by the host, if any>
```
