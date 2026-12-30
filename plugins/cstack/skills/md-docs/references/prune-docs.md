# Prune and merge a repository's docs

Cut for duplication and drift, not for a line count. The change passes only when every rule, limit,
number, command, and link survives.

## Decide each file

- Keep platform-surfaced files (README, CONTRIBUTING, SECURITY, PR and issue templates, LICENSE,
  NOTICE) and legal notices. Trim their content only.
- Keep released CHANGELOG entries verbatim.
- Delete dead docs: dated run logs, finished plans, superseded designs. Pull requests hold them.
- Merge a small file into the doc whose section already owns its topic. Delete the source and
  repoint every inbound link in the same change.

## Cut

- Give each contract one owner file and link to its section everywhere else. A fact every session
  needs stays in the always-loaded context file.
- Apply [context-content-and-writing.md](./context-content-and-writing.md) to what context files keep.

## Prove nothing was lost

- From the repository, run this skill's [`scripts/prune_ledger.py`](../scripts/prune_ledger.py) with `--base <ref>`, `<ref>` being the last
  version before any prune of these files, not only the parent: losses compound across prunes. It lists
  each removed code span, command, flag, path, number, link, and never/always/only rule that the head
  tree no longer holds, and one line per deleted file. Restore each item, or say in the PR why it goes or
  which line owns it now.
- The ledger cannot see a rule worded without those words. Read every removed imperative sentence too.
- Check every `#anchor`, not only paths: a renamed heading breaks inbound links silently.
- A documentation-only change runs the Markdown gate, not unit tests or a build.
- Give an independent verifier the ledger output and the base ref, and have it repeat the fact and anchor
  checks on the head SHA. Restore what it reports and re-verify.

## What past prunes lost

- Rules without a code span go first: "do not guess your model", "never commit to the default branch",
  "run the new or changed tests". Treat each removed "never", "only", and "do not" as a fact.
- A rule shared by sibling files is restored in every sibling, or it survives in some and not others.
- Description trigger phrases route the skill; keep each one, or move it into the description that now
  owns the case.
- Keep gotchas learned from a real failure (a host bug, an error and its fix, a shell quirk) even when a
  model should know them. A pruned one comes back as an issue.
- Prune one file group per PR, so the ledger and the verifier's notes stay short enough to read in full.
