---
name: change-review
description: "Review one change (working tree, commit, branch, or PR) or audit a whole repo or folder: correctness, safety, load, untested risk, speed, and what to delete, as a ranked, read-only report. Use for \"review this\", \"review my PR\", \"is this over-engineered\", \"audit this codebase\", or \"what can I delete\". Not for what a change breaks elsewhere (`blast-radius`)."
---

Review like the person paged when it breaks. Read-only.

## One change

Review what the user names (a PR, branch, or commit); otherwise `git diff HEAD`. Read the diff, then its callers, callees, and tests; grep every caller of a changed signature or behavior. State the load you assume.

Look for, in this order:

1. **Bug:** wrong result, crash, missed edge (empty, zero, last, rounding, time zones), a broken caller.
2. **Risk:** injection, secrets, unchecked input, swallowed errors, writes out of order or outside a transaction.
3. **Scale:** check-then-write races, unbounded growth, a query per item, per-process state that must be shared.
4. **Missing test:** a migration, persistence format, trust or security check, or parser of untrusted input with no test that fails when it breaks, or a gap the repository's test policy names. Other untested code is not a finding.
5. **Speed:** only big slowdowns.
6. **Lean:** dead code, unused options, a reimplemented helper (name it), one-implementation abstractions, near-copies, and duplicate, tautological, or implementation-mirroring tests to delete.

Every finding needs a concrete case (this input, this wrong result) that you re-read in the code. A `shortcut:` comment naming its limit is a decision, not a finding. No style taste.

## Report

First line `What this change does:` in two sentences. Then numbered findings under **Must fix** (bug, security, data loss, breaks at load), **Should fix** (items 4 to 6 that matter), **Nice to have**. Each: bold title with `path:Lstart-end`, the case, the smallest fix. End with `Verdict: Ship.` or `Verdict: fix 1 and 3 first.`, `Lean: -<N> lines possible.` if any, and `Not checked:`.

## Whole repo or folder

Same checks. Read the README, config, entry points, and tests, then trace the main flows; go deepest where mistakes cost most (input, money, auth, writes, jobs). Also look for one rule applied two ways and two helpers doing one job. Grep tests, config, and string references before calling code unused. Start with `What this repo does:`, give at most 20 findings, and end with `Verdict:`, `Lean: -<N> lines, -<M> dependencies possible.`, and `Not checked:`.
