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

- For every removed sentence, find the fact in the head tree or list it as lost. Check numbers, code
  spans, and commands first, and compare against the last version before any prune, not only the
  parent: losses add up across prunes.
- Rules with no code span go first. Count each removed "never", "only", or "do not" sentence as a fact,
  and restore a shared rule in every file that had it.
- Keep description trigger phrases and gotchas learned from a real failure, even ones a model should know.
- Check every `#anchor`, not only paths: a renamed heading breaks inbound links silently.
- A documentation-only change runs the Markdown gate, not unit tests or a build.
- Have an independent verifier repeat the fact and anchor checks on the head SHA. Restore what it
  reports and re-verify.
