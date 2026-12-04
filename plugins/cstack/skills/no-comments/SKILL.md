---
name: no-comments
description: Sweep a diff or named files for code comments, delete them, and turn the intent they carried into names, types, extracted functions, or tests. Use for /no-comments. Comments added during a session are already flagged by cstack's comment-guard hook; this skill clears an existing branch or files.
disable-model-invocation: true
---

# No comments

Scope: the files or diff the caller names; otherwise the current branch against its base (`origin/main` by default), including uncommitted and untracked files.

## Steps

1. List the comments: run `node <cstack plugin root>/hooks/comment-guard.js --diff [base]` from the repository root. It prints `path:line: text` for every comment added since the base and exits 1 when there are any. For named files outside a diff, read them.
2. Keep a comment only if it is one of these. Record each keep with its reason.
   - A license or copyright header.
   - A tool directive (`eslint-disable`, `# noqa`, `//go:build`, `@ts-expect-error`, and the like). A suppression of a rule that catches real bugs is not kept: fix the code it hides.
   - A doc comment that defines a public API contract.
   - A constraint forced by something this repository cannot change (a vendor, platform, or protocol), best as a link to the issue or spec.
3. A comment about our own code that surprises the reader is a defect in the code, not in the comment. Delete it and fix the cause in scope: rename, extract a function, add a type, or delete the dead path. If the fix needs a design change, sketch it and report it open instead of keeping the comment.
4. A comment that guards a rule (`do not remove`, `must stay in this order`, `talk to X first`) becomes a test, type, runtime check, or lint when that is cheap and in scope. Ask before adding one in an interactive session; then delete the comment.
5. Re-run step 1 until it reports only your recorded keeps. Run the project's checks.

## Report

Comments deleted, comments kept with reasons, code reshaped, checks added, constraints left unenforced, and the command output from the last sweep.
