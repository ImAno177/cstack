# Source playbooks

Each investigator owns one evidence category and searches it with that source's own tools, using its section below. Source control uses its own playbook, [`code-archaeology.md`](./sources/code-archaeology.md). Add [`incident-postmortem.md`](./sources/incident-postmortem.md) when the target looks defensive (null checks, retry, timeout, rate limit, feature flag, egress guard, OOM handler).

For every category: bound the search to the author and a window around the merge date, read whole documents and threads rather than previews, and report "not searchable" when the source is unauthenticated instead of guessing. No data from the relevant window (retention cliff, notebooks that cannot be queried) is a gap, not a null result: name it so the synthesizer does not read "no results" as "no activity". A correlation in time is not causation, and instrumenting a number is not evidence it caused the change: check neighboring PRs and commit dates.

## Issue or ticket tracker (Linear, Jira, GitHub Issues, Shortcut)

- Fetch the ticket IDs in seed commits and PRs first, with comments. Walk from a sub-issue to its parent: parents carry the why. Follow duplicate-of links back to the canonical ticket. Read project docs, labels (`incident-followup`, `compliance`, `customer:<name>`), and milestones.
- Watch for scope drift (a ticket closed and reopened with a new scope), boilerplate "Why" sections ("improve user experience" is not an answer), and stale tickets older than the code's ship date.

## Long-form documents (Notion, Confluence, Google Docs)

- Search by feature, symbol, and author; design docs often predate the code. Follow child pages for alternatives considered, and check meeting notes from the PR's date range and the author's personal space. Many design docs are not linked from the code, so search rather than follow links; among several drafts, prefer the finalized or latest one.
- Good evidence: a problem statement, an "Alternatives considered" section, an ADR filled in non-trivially, a postmortem that names the code. Specs are often written before the code and never updated: flag a spec that says X when the code does Y.

## Team chat (Slack, Discord, Teams)

- Search the PR author's messages around the merge date, the PR URL or `/pull/<n>`, and error strings the code handles. Always fetch the whole thread.
- DMs and messages past the retention cliff are not searchable; say so. A joke is not a decision.

## Observability (Datadog, Grafana, Honeycomb, New Relic)

- Find the owning service, then its dashboards and monitors. A monitor threshold is often the answer to "why is this clamped at N?"
- A metric that spikes just before the merge and settles after is strong supporting evidence. Compare about 30 days before and after the change, and search incidents from the week the code was added. Narrow logs; never dump them. A metric's existence shows someone thought it worth watching, but a chart reflects its maker's framing: do not overfit to the one you found.

## Error tracking (Sentry, Rollbar, Bugsnag)

- Search issues by the target's symbols and errors, narrowed by release and time window, and read a full event. Check whether the frequency stops at the target's ship date, and which releases landed near it. Report issue ID, first and last seen, event count, affected releases, and a verbatim stack excerpt.
- Use an AI root-cause summary (Seer) sparingly: it is a hypothesis, not evidence.

## Analytics warehouse (Databricks, Snowflake, BigQuery)

- Probe schemas before trusting a table name, time-bound every query to about 30 days either side of the merge, and prefer typed models over raw event tables, which hold duplicates and untyped properties.
- Useful queries: daily usage of the relevant event across the merge (a step from zero suggests a launch, a decay to zero a deprecation); the p99 of a property in the 14 days before the PR (matching a threshold constant suggests where the number came from); flag exposure by variant (rows marked shipped or concluded show the experiment's outcome); query history for migrations and backfills. Hand a model's git history back to the source-control investigator.
- Report compact summaries (counts, percentiles, first and last seen), not raw rows. Properties drift: a column on today's model may not have existed when the target was written, and older data may hold it only in the raw properties, and a table you never confirmed exists proves nothing. Check for instrumentation PRs in the window before reading a ramp as a launch. When typed models lag their refresh, fall back to raw events and deduplicate by id.
