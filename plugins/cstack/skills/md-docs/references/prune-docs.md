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

- Give each contract one owner file and link to its section everywhere else.
- Drop restatements of what a linter or repository check enforces; name the check.
- In AGENTS.md or CLAUDE.md, keep only what the agent cannot read from the repository: rules, exact
  commands, non-obvious conventions, and safety limits. Drop file indexes, tours, and hook internals.
- Keep each rule's modal strength, conditions, and actor.

## Prove nothing was lost

- For every removed sentence, find the fact in the head tree or list it as lost. Check numbers, code
  spans, and commands first.
- Check every `#anchor`, not only paths: a renamed heading breaks inbound links silently.
- A documentation-only change runs the Markdown gate, not unit tests or a build.
- Have an independent verifier repeat the fact and anchor checks on the head SHA. Restore what it
  reports and re-verify.
