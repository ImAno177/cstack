# Source playbooks

Each investigator owns one evidence category and searches it with that source's own tools. Source control has its own playbook, [`code-archaeology.md`](./sources/code-archaeology.md). Add [`incident-postmortem.md`](./sources/incident-postmortem.md) when the target looks defensive (null checks, retry, timeout, rate limit, feature flag, egress guard, OOM handler).

For every category: bound the search to the author and a window around the merge date, read whole documents and threads rather than previews, and report "not searchable" when the source is unauthenticated instead of guessing.

## Issue or ticket tracker (Linear, Jira, GitHub Issues, Shortcut)

- Fetch the ticket IDs in seed commits and PRs first, with comments. Walk from a sub-issue to its parent: parents carry the why. Read project docs, labels (`incident-followup`, `compliance`, `customer:<name>`), and milestones.
- Watch for scope drift (a ticket closed and reopened with a new scope), boilerplate "Why" sections, and stale tickets older than the code's ship date.

## Long-form documents (Notion, Confluence, Google Docs)

- Search by feature, symbol, and author; design docs often predate the code. Follow child pages for alternatives considered, and check meeting notes from the PR's date range.
- Good evidence: a problem statement, an "Alternatives considered" section, an ADR filled in non-trivially, a postmortem that names the code. Flag a spec that says X when the code does Y.

## Team chat (Slack, Discord, Teams)

- Search the PR author's messages around the merge date, the PR URL or `/pull/<n>`, and error strings the code handles. Always fetch the whole thread.
- DMs and messages past the retention cliff are not searchable; say so. A joke is not a decision.

## Observability (Datadog, Grafana, Honeycomb, New Relic)

- Find the owning service, then its dashboards and monitors. A monitor threshold is often the answer to "why is this clamped at N?"
- A metric that spikes just before the merge and settles after is strong supporting evidence. Search incidents from the week the code was added. Narrow logs; never dump them.

## Error tracking (Sentry, Rollbar, Bugsnag)

- Search issues by the target's symbols and errors, narrowed by release and time window, and read a full event. Report issue ID, first and last seen, event count, affected releases, and a verbatim stack excerpt.
- An AI root-cause summary is a hypothesis, not evidence.

## Analytics warehouse (Databricks, Snowflake, BigQuery)

- Probe schemas before trusting a table name, time-bound every query to about 30 days either side of the merge, and prefer typed models over raw event tables.
- Useful queries: daily usage of the relevant event across the merge (a step from zero suggests the feature); the p99 of a property before the PR (matching a threshold constant suggests where the number came from); flag exposure by variant; query history for migrations and backfills. Hand a model's git history back to the source-control investigator.
- Report compact summaries (counts, percentiles, first and last seen), not raw rows. Properties drift: a column on today's model may not have existed when the target was written, and a table you never confirmed exists proves nothing.
