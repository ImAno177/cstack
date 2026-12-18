---
name: change-review
description: "Review a diff, commit, branch or PR for correctness, safety, load, test gaps, speed and unnecessary code. Trace callers and verify each finding. Use for \"review this\", \"review my PR\", or \"is this over-engineered\". Not for a whole repo (`repo-audit`), threats or secrets (`security-audit`), or proving what it breaks elsewhere (`blast-radius`)."
---

Review the change yourself. Prioritize correctness, safety and behavior
under load. Report findings without editing the worktree, posting comments
or approving the PR.

## 1. Establish the scope and expected behavior

- Honor the named files, revisions and scope. Use `git diff --cached` for
  staged changes and `git diff <base>...<head>` for a branch or PR. Read
  supporting files at the matching revision. Unstaged edits can mask a
  staged bug, so verify the index separately when the two differ.
- With no target, check `git status --short` and `git diff HEAD`. If a file
  has both staged and unstaged edits, also read `git diff --cached` and
  `git diff` separately. The edits can cancel out. Label any finding that
  applies only to the index. Inspect relevant untracked files separately.
  Use the last commit only on a clean tree.
- For an empty review scope, report what you compared and stop without a verdict.
  For an unavailable target, report an incomplete review and say what is
  missing. Never silently switch targets.
- Read the request, diff, applicable repo rules, tests and docs. Identify
  what behavior should change and what must still hold. If you wrote the
  change, reconstruct that expectation from the requirements and callers.
- For each behavior change, trace a real input through the changed code
  to the observable result or stored state. Search for all callers when a
  contract changes. Check unchanged consumers, defaults and error paths.
  For a large diff, group files by behavior and track any uncovered paths.
- Find the expected load (README, deploy config) and say which load you assumed.
- If an independent review is requested and available, give the reviewer
  the same scope, requirements and a specific question without suggesting
  a verdict. Form your own assessment before reading theirs. Verify their
  leads using step 3 and resolve disagreements with code or a test.
  You own the final verdict even when reviewers agree.

## 2. Look for

1. **Bug:** wrong result, crash, missed edge case (empty, zero, last item, rounding, time zones), a broken caller, a fix in one caller while the shared function stays broken.
2. **Risk:** injection, weak randomness, secrets, unchecked user input, swallowed errors, writes out of order or outside a transaction.
3. **Scale:** check-then-write races, work repeated by every process, unbounded growth, a query per item, O(n^2) on big input, per-process state that must be shared.
4. **Missing test:** risky new logic (branch, parser, money, security, data writes, bug fix) with no test that fails when it breaks. Name the missing assertion.
5. **Speed:** tie slowdowns to a workload and hot path. Small wins are suggestions.
6. **Lean:** dead code, unused options, a reimplemented helper (name its path), a new dependency the stdlib covers, one-implementation abstractions, near-copies, a function with unrelated jobs.

## 3. Try to disprove each candidate

- For a bug, compare the same reachable case before and after the change.
  Identify the changed line that introduces or exposes the failure, the
  expected result and the actual result. For new behavior use its contract.
  Drop unrelated pre-existing issues and intentional changes consistent
  with the contract. A documented shortcut still has to honor that contract.
- Look for a reason the case cannot happen, such as an upstream guard,
  a default, a rollback or a different call order. Follow it to the end.
- When a safe focused test or reproduction can settle the question, run
  it against the relevant snapshots in isolation. Check why it failed.
  A setup error proves nothing about the change. Otherwise show the
  exact code path and label it as traced. Never claim an unrun test passed.
- Drop disproved claims, style preferences and speculation. Report a
  material unresolved question under `Not checked`. Merge symptoms with
  one root cause and propose the smallest fix that addresses them.

## 4. Output

Start with `What this change does:` and a short summary. Number findings
across groups in order of impact. Skip empty groups.

- **Must fix:** confirmed bugs, safety failures, data loss or breakage
  at the expected load.
- **Should fix:** risky test gaps, real slowness or unnecessary complexity.
- **Nice to have:** small, demonstrable simplifications or speed-ups.

Anchor each finding to a changed line with `path:Lstart-end`. Cite the affected caller when it
explains the impact. Use plain language and distinguish execution from
inspection. Example for a hypothetical diff:

1. **Free delivery incurs a fee** (`billing/price.py:L42`)
   - **What this is:** Checkout now defaults a missing fee to $5.
   - **Problem:** Traced `checkout()` passing 0 for free delivery. The old
     check accepted 0. The new `fee or 5` replaces it with 5.
   - **Fix:** Default only when `fee is None`. Test both 0 and None.
   - **If we skip it:** Customers pay $5 for free delivery.

End with the scope checked, including focused commands and results.
When no findings survive, name a failure case you ruled out if applicable.
Use `Not checked:` for material gaps and explain their impact. Keep
`Lean: -<N> lines possible.` when you can substantiate the count.

- With **Must fix** findings, use `Verdict: fix 1 and 3 first.` with the actual numbers.
- With no blockers and a material gap, use `Verdict: review incomplete.`
- Otherwise use `Verdict: Ship.` If there are no findings, say so explicitly.

## Not for

Whole repos, threat models, or run-proven breakage (see description), and fixing the code.

## Done when

The report follows section 4, every finding has a real `path:Lstart-end` and a case you re-read, and `git status` matches the starting state.
