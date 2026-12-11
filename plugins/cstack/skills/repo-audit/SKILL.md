---
name: repo-audit
description: "Audit a whole repo or folder: bugs, security holes, load failures, untested risky code, slow paths, and what to delete, merge, or split, as one ranked report that changes nothing. Use for \"audit this codebase\" or \"what can I delete\". Not for one diff or PR (`change-review`), a threat model or secrets (`security-audit`), or what a change breaks elsewhere (`blast-radius`)."
---

Audit the repository like the developer who just inherited it and will be paged when it breaks. Use the checklist (section 2), evidence rule (section 3), and finding format (section 4) of [`change-review`](../change-review/SKILL.md), with the differences below.

## Map first

- Audit what the user names; by default the whole repository.
- Read the README, build and deploy config, dependency list, entry points (main, routes, handlers, jobs, CLI), and tests. Find the expected load and say which load you assumed.
- Trace the main flows end to end and read fully the paths where a mistake costs most: user input, money, auth, data writes, background jobs, shared state. Go deep there, not file by file.

## Differences from change-review

- Also look for the same rule applied differently in two places, callers that disagree with what a function returns, and two helpers doing one job.
- Grep the whole tree (tests, fixtures, config, string and dynamic references) before calling code unused.
- First line: `What this repo does:` in two or three sentences, with the assumed load.
- At most 20 findings, most important first; say how many smaller ones you left out.
- End with `Verdict:` (healthy, or what to fix first), `Lean: -<N> lines, -<M> dependencies possible.` when a lean finding exists, and `Not checked:` naming the parts you did not read or run. With no findings: `Healthy. Nothing to fix.` and what you checked.

## Not for

One diff, a threat model, or run-proven breakage (see description), and fixing the code.

## Done when

The report follows the format above, every finding has a real `path:Lstart-end` and a case you re-read, and `git status` shows no edit.

## If it fails

Move a finding with no concrete case, or a part you could not read, to `Not checked:` or drop it. Never pad the list.
