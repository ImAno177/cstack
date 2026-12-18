---
name: change-review
description: "Review a diff, commit, branch or PR for correctness, safety, load, test gaps, speed and unnecessary code. Trace callers and verify each finding. Use for \"review this\", \"review my PR\", or \"is this over-engineered\". Not for a whole repo (`repo-audit`), threats or secrets (`security-audit`), or proving what it breaks elsewhere (`blast-radius`)."
---

Review the change yourself. Leave the worktree and PR untouched. If asked for an independent review, give the reviewer the same scope and a neutral question. Assess the change before reading their findings and verify each one yourself.

## Scope

- Honor the named files and revisions. Use `git diff --cached` for staged work and `git diff <base>...<head>` for branches or PRs. Read and test the matching snapshot.
- Without a target, check `git status --short`, `git diff HEAD` and relevant untracked files. Use the last commit only on a clean tree.
- Mixed edits can cancel out. Compare `git diff --cached` and `git diff` separately and label staged-only issues.
- Empty diff after these checks? State the scope and stop without a verdict. Unavailable target? Report an incomplete review and explain why.

## Verify

1. Establish expected behavior from requirements, repo rules, tests and docs. Trace a real input to its result or stored state. Check every caller when a contract changes.
2. Prioritize wrong results, safety, data loss and races. Check edge cases, error paths and scaling at the expected load. For test gaps, name the missing assertion. For slowdowns or duplication, identify the hot path or existing helper.
3. Compare the same case before and after the change, or use the contract for new behavior. Try to disprove it through guards, defaults, rollback or call order. Run a safe focused test in isolation when it can decide the issue. Distinguish setup failures from regressions.
4. Drop speculation, style preferences and unrelated existing issues. Group symptoms by root cause.

## Report

Start with `What this change does:` and a short summary. Number findings across nonempty groups.

- **Must fix** — confirmed bugs, safety failures or breakage under expected load.
- **Should fix** — risky test gaps, real slowdowns or needless complexity.
- **Nice to have** — small, demonstrable improvements.

Give each finding a title, changed `path:Lstart-end`, trigger, expected and actual behavior, impact and smallest fix. Distinguish traced paths from executed checks. Include `Lean: -<N> lines possible.` only for verified savings.

State what you checked and the results, even with no findings. List material gaps under `Not checked:`. End with the first applicable verdict.

1. Blockers → `Verdict: fix 1 and 3 first.` using the actual numbers.
2. Material gaps → `Verdict: review incomplete.`
3. Otherwise → `Verdict: Ship.`
