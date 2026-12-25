---
name: change-review
description: "Review one change (working tree, commit, branch, or PR) or audit a whole repo or folder: correctness, safety, load, untested risk, speed, and what to delete, as a ranked, read-only report. Use for \"review this\", \"review my PR\", \"is this over-engineered\", \"audit this codebase\", or \"what can I delete\". Not for threats or secrets (`security-audit`) or what a change breaks elsewhere (`blast-radius`)."
---

Review a change like the developer who will be paged when it breaks. Priority: correct, safe, holds under load, tested, fast, lean.

## 1. Understand first

- Review what the user names (`gh pr diff <n>` for a PR); otherwise `git diff HEAD`, or `git show` when nothing is uncommitted.
- Read the diff, then its callers, callees, tests, and docs. Grep every caller when a signature, return value, or behavior changes.
- Find the expected load (README, deploy config) and say which load you assumed.

## 2. Look for

1. **Bug:** wrong result, crash, missed edge case (empty, zero, last item, rounding, time zones), a broken caller, a fix in one caller while the shared function stays broken.
2. **Risk:** injection, weak randomness, secrets, unchecked user input, swallowed errors, writes out of order or outside a transaction.
3. **Scale:** check-then-write races, work repeated by every process, unbounded growth, a query per item, O(n^2) on big input, per-process state that must be shared.
4. **Missing test:** a migration, persistence format, trust or security check, or parser of untrusted input with no test that fails when it breaks, or a gap the repository's own test policy names. Other untested code, such as internal helpers, caches, and performance changes, is not a finding.
5. **Speed:** big slowdowns are problems; small wins are suggestions.
6. **Lean:** duplicate, tautological, or implementation-mirroring tests to delete, dead code, unused options, a reimplemented helper (name its path), a new dependency the stdlib covers, one-implementation abstractions, near-copies, a function with unrelated jobs.

## 3. Check before you report

Every finding needs a concrete case: this input leads to this wrong result. Re-read the lines to confirm it. A `shortcut:` comment that names its limit is a decision, not a finding, unless the expected load crosses it. Propose the smallest fix, preferring deletion. No style taste, no "consider", no vague worries.

## 4. Output

Plain, short sentences for a reader who has never seen the code. First line: `What this change does:` and two or three sentences. Then numbered findings across three groups, skipping empty ones:

- **Must fix:** bug, security, data loss, breaks at the expected load.
- **Should fix:** a missing test from item 4, real slowness, duplication, mixed jobs, code that should not exist.
- **Nice to have:** small speed-ups, shorter forms.

Each finding: bold title with `path:Lstart-end`, then **What this is**, **Problem** (the case), **Fix** (smallest change), **If we skip it**, one or two sentences each. End with `Verdict: Ship.` or `Verdict: fix 1 and 3 first.`, `Lean: -<N> lines possible.` when a lean finding exists, and `Not checked:` for anything that mattered but could not be checked. With no findings: `What this change does:`, then `Looks good. Ship.` and what you checked.

## Whole repository or folder

When the user asks for an audit instead of one change, keep sections 2 to 4 with these differences (section 1's load rule still applies):

- Audit what the user names; by default the whole repository. Read the README, build and deploy config, dependency list, entry points (main, routes, handlers, jobs, CLI), and tests, then trace the main flows end to end. Read fully the paths where a mistake costs most: user input, money, auth, data writes, background jobs, shared state. Go deep there, not file by file.
- Also look for the same rule applied differently in two places, callers that disagree with what a function returns, and two helpers doing one job.
- Grep the whole tree (tests, fixtures, config, string and dynamic references) before calling code unused.
- First line: `What this repo does:` in two or three sentences, with the assumed load.
- At most 20 findings, most important first; say how many smaller ones you left out.
- End with `Verdict:` (healthy, or what to fix first), `Lean: -<N> lines, -<M> dependencies possible.` when a lean finding exists, and `Not checked:` naming the parts you did not read or run. With no findings: `Healthy. Nothing to fix.` and what you checked.

## Not for

Threat models or run-proven breakage (see description), and fixing the code.

## Done when

The report follows section 4, every finding has a real `path:Lstart-end` and a case you re-read, and `git status` shows no edit.

## If it fails

Move a finding with no concrete case, or a file you could not read, to `Not checked:` or drop it. Never pad the list.
