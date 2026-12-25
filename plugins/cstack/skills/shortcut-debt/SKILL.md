---
name: shortcut-debt
description: List every `shortcut:` comment as a debt ledger. One-shot report, changes nothing.
  Use for "shortcut debt" or "list the shortcuts".
disable-model-invocation: true
---

List every `shortcut: <ceiling>, <upgrade path>` comment as one ledger so deferrals do not become permanent.

Scan with `git grep --no-index --exclude-standard -nE '(#|//|/[*]) ?shortcut:'`, adding the stack's other comment prefixes (`--`, `;`, `<!--`), or the user's own marker word. Skip hits that are not deferrals.

Output one row per marker, grouped by file:

`<file>:<line>, <what was simplified>. ceiling: <limit>. upgrade: <trigger>.`

Tag a marker with no upgrade trigger `no-trigger`; those rot. Add owners with `git blame -L<line>,<line>` only when asked. End with `<N> markers, <M> with no trigger.`, or `No shortcut debt. Clean ledger.` Report only; write a ledger file only when asked.
