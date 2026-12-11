# Changelog

## Unreleased

- Breaking: remove `agent-harness`; its harness audit moves to `prompt-audit/references/harness-audit.md`.
- Rewrite the multi-agent skills from 2026 studies of parallel subagents: `swarm`, `multi-agent-workflow`, and `default-mode` check that a fan-out pays before starting one, give the main agent the shared interface, read results as they arrive, weigh evidence over agreement, and recheck the merged result; `arena` decides on evidence, not votes; `architect` runs `arena` only for one-way doors, and `how` and `why` investigate inline unless delegation pays; `subagents.md` adds fork workers and deadlines.
- `find-skills` checks a candidate for overlap with installed skills and for prompt-injection or exfiltration before recommending it. Drop product-specific leftovers from `blast-radius`, `md-docs`, `technical-writing`, and `scientific-slides`.
- Replace `if-u-are-gpt-6-astra` and `if-u-are-gpt-6-1-sol` with `if-u-are-gpt-6-2-astra` and `if-u-are-gpt-6-2-sol`, written from OpenAI's GPT-6.2 guide and system card and from user reports on Hacker News and the Codex issue tracker; keep `if-u-are-gpt-5-6-luna`. The `model-skill` hook maps the new ids.
- Apply findings from 2026 skill-effectiveness studies to the skill-authoring playbook (procedure first, runnable checks only, cut examples first); update `peft-lora-qlora` and `bitsandbytes-quantization` for PEFT 0.22, Transformers 5.27, and bitsandbytes 0.50; add user-reported habits to `if-u-are-gpt-5-6-luna` and `if-u-are-fable-5-2`.
- Remove `docs/`, `benchmarks/`, `scripts/evaluate_skill_routing.py`, and the benchmark CI steps: the repository holds skills and the tooling that ships them.
- Remove the stale, unlicensed vendored `android-testing-setup`; install `android/skills` instead. Sync `frontend-design` to anthropics/skills, add a host-neutral harness audit to `agent-harness`, fail validation when a skill's `license` names a missing file.
- Make skills host- and product-neutral: drop the LFM3/Pi reference and product names from `agent-harness`, host lists from `default-mode`, `prompt-audit`, and `continual-learning`; rewrite vague or promotional descriptions of `conventional-commit`, `create-pr`, `typescript-best-practices`, `peft-lora-qlora`, and `bitsandbytes-quantization`; `create-pr` names new branches `<type>/<topic>`.
- Breaking: rename `create-pr` to `pull-request`, and remove the vendored `frontend-design`; install it from anthropics/skills.
- Add `if-u-are-sonnet-5-5` from Anthropic's Sonnet 5.5 migration guide; the `model-skill` hook injects it for `claude-sonnet-5-5` and `sonnet`.
- Drop source links from skills: the `Sources` and `Reported by users` sections of the `if-u-are-<model>` skills and the citation lines in `prompt-audit` and `conventional-commit`. Attribution stays in `THIRD_PARTY_NOTICES.md`.
- Shorten `conventional-commit` (90 to 37 lines), `change-review` (122 to 47), and `repo-audit` (126 to 32, reusing `change-review`'s checklist and format).

## 0.10.0

Applies pstack 0.15.51's `/no-prose` to cstack itself and makes comment-free code the default. Evidence and decisions: `docs/prose-audit-2026-12-04.md`.

- Add the `comment-guard` hook: it flags every code comment an agent adds, once, with the exceptions and the fix. It reads Write, Edit, MultiEdit, and apply_patch input, and after a shell command compares the git working tree with a baseline taken at session start, so comments written with `cat`, `sed`, or a script are caught and the user's earlier uncommitted work is not. `comment-guard.js --diff [base]` sweeps a branch.
- Add the `prose-guard` hook: when an agent grows `AGENTS.md`, `CLAUDE.md`, a `SKILL.md`, or a rule file, by a tool edit or a shell command, it injects the no-prose rule and the path to the skill.
- Add `no-prose` (from pstack 0.15.51) with `scripts/inventory.py`, and `no-comments`; both user-started and routed from `default-mode`.
- Bring pstack 0.15.51's eval controls into `default-mode/playbooks/eval.md`: preregistration, paired and negative controls, ablation, deterministic checks before a judge, swapped-order judging, pilots, repeat trials, transcript audits, plus a delivery canary.
- Breaking: cut `AGENTS.md` from 7,614 to 1,337 bytes, keeping only authority and destructive-action guards, after a pre-registered blinded ablation found the full text scored 1.5 points below four domain rules. Drop the enforced merge and check rules from `standing-rules.md`.
- Add this repository's `CLAUDE.md` domain rules, which beat a one-line instruction by 2 points in the same ablation.
- Add `scripts/check_change_rules.py` and run it on pull requests: a CHANGELOG line, a test for code changes, and no new comments.
- `validate_skill_stack.py` enforces byte budgets for always-on text from `.cstack/skill-policy.json`.
- Add `benchmarks/ablation/` (pre-registration, harness, graders, results). Remove the restated validator rules from `CONTRIBUTING.md`.
- Cut always-on text from 13,460 to 11,309 bytes of listed descriptions: unlist five `if-u-are-<model>` skills (the hook injects them), cap listed descriptions at 400 characters, and shorten the seven over it. A routing probe scored 10 of 21 before and after, case by case.
- `model-skill` injects only a model skill's rules, without its Not for, Done when, and Sources sections (18 to 23% less text each session).
- `validate_plugin.py` fails when an agent preloads a skill marked `disable-model-invocation`, which Claude Code silently does not preload.
- The git-based comment and prose checks read paths with `core.quotepath=false` and drop the tab git appends to a spaced path in a diff header, so files with non-ASCII names or spaces are checked too.

## 0.9.0

Breaking: the repository is now a marketplace of three plugins instead of one plugin at the root. See `docs/architecture.md` for the research behind each change.

- Split the skills into `plugins/cstack` (engineering workflow, agents, hooks), `plugins/cstack-harness` (building and running agents), and `plugins/cstack-research` (research and ML). `cstack@cstack` still installs the core plugin; install the other two by name.
- Move `agents/` and `hooks/` into `plugins/cstack/`, where Claude Code loads plugin components.
- Cut the skills listed to the model from 76 to 27 in `cstack`. Sixteen user-started workflows (`arena`, `swarm`, `interrogate`, `figure-it-out`, `show-me-your-work`, `teach`, `correct`, `reflect`, `shortcut-debt`, `statechart`, `technical-writing`, the four verification skills, and `principle-fix-root-causes`) now set `disable-model-invocation`; `default-mode` links to them.
- Remove the 18 vendored Cloudflare, Hugging Face, Kaggle, and Colab skills with the upstream sync workflow, script, lockfile, and Apache license copy. The README gives the owners' install commands.
- Generate every host manifest, marketplace, `skills.sh.json`, and the Grok index from `.cstack/catalog.json` with `scripts/build_manifests.py`; it replaces `generate_grok_plugin_index.py`. Add Cursor manifests under `.cursor-plugin/` and drop the root `plugin.json`.
- `validate_plugin.py` checks the catalog against `plugins/`, generated files, skill name and folder, description length, agent preloads, and hook script paths. `validate_skill_stack.py` checks every plugin and fails when a plugin lists more than 30 skills or a link leaves its plugin.
- Replace cross-plugin links in `recall`, `agent-harness`, and `multi-agent-workflow` with skill names, and label each mention of a `cstack` skill from the other two plugins with its plugin. Remove ten routing cases: nine for removed skills, and `current-chat-recap`, because `ketchup` is user-started and the model never routes to it. Cases whose skill is now user-started expect `default-mode`, which links to it.
- CI runs on every pull request and sets up Node.js for the hook tests.

## 0.8.2

- Add `reframe` from pstack 0.15.48: a user-invoked skill (`/reframe`) that names the expert terms for what the user is building, borrows terms from neighboring fields, and rewrites the description. Record the 0.15.46 to 0.15.48 upstream review in `docs/pstack-audit-2026-11-21.md`.

## 0.8.1

- Review pstack 0.15.46 end to end: 58 skills, 22 playbooks, its agents, PR watcher, statechart scripts, and Benny automations. Document the reuse and exclusions in `docs/pstack-audit-2026-11-21.md`.
- Add portable `recall` to reconstruct prior project work without reading unrelated workspaces.
- Add seven default-mode playbooks: `session-pickup`, `pause-safely`, `hillclimb`, `runtime-forensics`, `trace-forensics`, `visual-parity`, and `autonomous-run`.
- Add routing scenarios and regenerate the Grok skill index. Preserve native skill discovery and avoid Cursor-specific hooks and model slugs.

## 0.8.0

Enforcement grounded in 2026 work on instruction decay and agent policy enforcement: prohibitions weaken with session length (arXiv 2604.20911, 2605.10039), compaction drops in-context rules and re-injecting them restores compliance (arXiv 2606.22528), and blocks that explain themselves are followed far more often than opaque ones (arXiv 2606.25189).

- Breaking: cstack now ships hooks in `hooks/hooks.json`, loaded with the plugin. `CSTACK_HOOKS=off` turns them all off; `CSTACK_HOOKS_DISABLE` takes a comma-separated list of hook names.
- `model-skill` injects the `if-u-are-<model>` skill for the model the host reports, including Codex's GPT models and subagents on a forced subagent model.
- `standing-rules` re-injects five standing rules after every compaction and every 8 prompts, and pinned rules at session start, after compaction, and into subagents.
- `check-gate` blocks a stop once when code in the project changed with no check after it; `merge-gate` and `verdict-record` require a recorded verifier `PASS` for the exact SHA before `gh pr merge`.
- `usage-log` and `scripts/skill_usage_report.py` show which skills were injected and opened.
- Add the `pin-rule` skill for rules the user states in chat.
- `AGENTS.md` states two prohibitions as the action to take instead, and tells agents to follow a hook's block message.
- `docs/skill-effect-benchmark.md` gains what a given task count can detect, the cost of visible skills, and the effect of context files.

## 0.7.0

- Add six model-specific skills, each loaded only by the model it names: `if-u-are-fable-5-2`, `if-u-are-opus-5-5`, `if-u-are-haiku-5-5`, `if-u-are-gpt-6-astra`, `if-u-are-gpt-6-1-sol`, and `if-u-are-gpt-5-6-luna`. Each pairs a behavior the vendor documented for that model with the correction, and links its sources. The Sol and Luna skills say where the vendor publishes only family-level guidance.
- Each skill keeps vendor-documented behavior apart from a "Reported by users" section drawn from developer posts on Hacker News and the OpenAI developer forum, with a link per claim. Reddit and X could not be read for this review.
- `AGENTS.md` tells an agent to open the skill for its exact model once before non-trivial work.
- The `verifier`, `researcher`, and `implementer` agents, which run on Haiku, preload `if-u-are-haiku-5-5`.
- Not measured: whether these skills change task outcomes. Run the protocol in `docs/skill-effect-benchmark.md` per model before relying on them.

## 0.6.0

Changes from a review against the Claude Code, Codex, and Grok Build documentation and pstack's shipping playbook as of 2026-11-16.

- Breaking: replace the `pr-reviewer` agent with `verifier`. It runs the change the way a user would, parent against head, and ends with `VERDICT: PASS`, `VERDICT: PASS+NOTES`, or `VERDICT: FAIL`. A read of the diff is no longer a merge verdict. `AGENTS.md` and the shipping playbook name `cstack:verifier`.
- The merge policy in `AGENTS.md` asks for the repository's required gate (CI where it runs on pull requests, otherwise the documented local gate) instead of always waiting for CI.
- Mark 22 of the 24 principle skills `disable-model-invocation`. With 90 listed descriptions the always-on skill listing overflowed its budget and hosts dropped descriptions of other skills. `principle-prove-it-works` and `principle-fix-root-causes` stay listed; the rest are opened by path from the principles index.
- `subagents.md`: resume a Claude Code worker with `SendMessage`, state the model resolution order, and respect a user's pinned subagent model.
- README: Claude Code does not load a plugin's instruction files, so it documents the `~/.claude/CLAUDE.md` import, the listing budget setting, and Grok Build's Claude Code compatibility.
- Document `claude plugin eval`, `/skill-doctor`, and `claude plugin validate`.

## 0.5.0

- Add Claude Code subagents in `agents/`: `pr-reviewer` (now on Haiku, ends with `VERDICT: CLEAN` or `VERDICT: PROBLEMS`), `researcher` (read-only, cited report), and `implementer` (branch, checks, and pull request; never merges).
- `default-mode` gains operating lessons: denied tools end the action, one CI watch instead of polling, list-then-delete cleanup, no `git commit -a` in repositories with submodules, Windows Git Bash path and line-ending rules.
- Narrow the descriptions of `find-skills` (only when asked to find or install a skill), `principle-build-the-lever`, `principle-prove-it-works`, and `unslop` (when rewriting AI-sounding prose).
- `AGENTS.md` names the `cstack:pr-reviewer` agent, which runs on Haiku, for the pre-merge review step.
- Add `CONTRIBUTING.md` with contributor guidance for this repository: validators, upstream-synced skills, host sync, and validator-enforced skill rules.

## 0.4.0

Changes from paired Haiku runs of 0.2.0 against 0.3.0 (14 runs, three tasks): agents skipped the owning skill in a third of review runs, three of four built services exposed sequential ids and dropped the connection on a non-ASCII URL, and one baseline agent ran a recursive delete outside its workspace.

- AGENTS.md names the skill that owns each phase (review, bug fix, build, commit, PR, done) and tells agents to open it before acting and to follow its output format exactly.
- AGENTS.md and `principle-boundary-discipline` add safe defaults: unguessable public identifiers, one error format for every request, deliberate handling of each input class, absolute paths for destructive commands.
- `principle-prove-it-works` and the feature playbook add hostile-input probes through the real interface (empty, oversized, non-ASCII, duplicate, concurrent, unsupported, restart).
- `change-review` leads its description with the trigger and requires `What this change does:` as the first line.

## 0.3.0

Changes grounded in 2026 skill-utility research (arXiv 2610.25064, 2610.11647, 2611.04367, 2610.08875, 2610.04832, 2610.14216):

- AGENTS.md policies are direct imperatives instead of condition-first sentences, and agents name the skill that shaped the work.
- The 51 cstack-owned skills other than `frontend-design` and the principles gain `Not for`, `Done when`, and `If it fails` sections where they apply, imperative-first rules, concrete commands, and, for fixed output formats, exactly one worked example that follows every rule of the skill. `conventional-commit` keeps one example instead of six; `create-pr` agrees with `conventional-commit` and `opening-a-pr`.
- `validate_skill_stack.py` enforces `overlap_groups` in `.cstack/skill-policy.json`: overlapping skills must name each other in their descriptions.
- The authoring playbook carries the evidence-based checklist, and `docs/skill-effect-benchmark.md` documents paired, repeated, exposure-aware measurement; the Codex A/B runner records which skills each run opened and per-pair deltas.

## 0.2.0

- Breaking: every skill now lives at `skills/<name>/`, the one-level layout Claude Code, Codex, Cursor, Grok, and the `skills` CLI all scan. The `cloudflare/`, `kaggle/`, `colab/`, `huggingface/`, and `frontend/` group folders are gone, and `.claude-plugin/plugin.json` no longer lists extra skill roots.
- Breaking: remove `skills-router`. Hosts choose skills from their descriptions; overlapping skills now name each other and say when to use which.
- Cloudflare skills are copied verbatim from `cloudflare/skills` by the upstream sync, like Kaggle, Colab, and Hugging Face. `sandbox-sdk` is replaced by upstream's `sandbox-stable`, `sandbox-next`, and `sandbox-migrate-to-next`, and `cf-cli` is added because `wrangler` now defers to it.
- Document installs for Cursor (Agent Plugin) and other Agent Skills hosts through `npx skills add`; ship the Apache-2.0 license text for the synced upstream skills.
## 0.1.7

- Replace `doc`, which carried another project's instructions (AgentOps, an `ocppoc` cluster, missing Council and explorer skills), with `md-docs`, adapted from iliaal/ai-skills, for README.md, AGENTS.md, CLAUDE.md, CONTRIBUTING.md, and DOCS.md.
- Add a principles index (`default-mode/references/principles.md`) with when to apply each of the 24 principles and how to resolve tensions between them; name principles by their skill names.
- Safety: `find-skills` installs only after the user reviews the skill and never passes `-y`; `scientific-slides` no longer reads `.env` from parent directories and asks before sending private decks to OpenRouter.
- Fixes: `create-pr` uses repository PR templates and plain skill references; `swarm` follows `multi-agent-workflow`'s concurrency cap; `ketchup` no longer names a nonexistent `/visualize` command; PEFT and bitsandbytes guides use `dtype` and the current bitsandbytes build.
- Restore pstack depth in `architect`, `arena`, `swarm`, `interrogate`, `how`, `why`, `reflect`, `show-me-your-work`, and `figure-it-out` (phases, rubrics, reviewer prompts, `log.sh`), with host-neutral delegation in `default-mode/references/subagents.md`.
- Hide AI attribution in commits and PRs for Claude Code sessions in this repository with `.claude/settings.json` (`attribution` off).

## 0.1.6

- Add `literature-review`, `security-audit`, and `webapp-testing`; port `tdd`, `create-verification-skill`, and `maintain-verification-skill` from pstack; add the `opening-a-pr`, `babysit`, and `shipping` playbooks to `default-mode`; route them all from `skills-router` and add five routing benchmark cases.
- Credit pstack (MIT, Lauren Tan) in `THIRD_PARTY_NOTICES.md` with its license text, and document where cstack diverges from it.
- Fix audit findings: `doc` no longer requires the missing `code-map-standard` skill and has a usable description; `doc` and `scientific-slides` call bundled scripts relative to the skill directory, not the repository root; rename the Android-only `testing-setup` to `android-testing-setup`; `web-perf` documents adding the Chrome DevTools MCP server on Claude Code and a Lighthouse fallback.
- Claude Code: keep slash-only skills (`ketchup`, `ketchup-video`, `sharpen`, `in-your-own-words`) out of always-on context with `disable-model-invocation`, scope `typescript-best-practices` to `.ts`/`.tsx` files with `paths`, and add a `pr-reviewer` subagent for the pre-merge review.
- Add a root `CLAUDE.md` that imports `AGENTS.md`, and list `.claude-plugin/plugin.json` in the release checklist.
- Add a Claude Code `plugin.json` that exposes all nested skill groups, validate that every skill is discoverable by Claude Code, and give the router Claude equivalents for document skills.
- Propose upstream updates through reviewed pull requests instead of direct pushes to `main`.
- Preserve installed skills on failed upstream replacements and record source revisions in an upstream lockfile.
- Remove the redundant session-start routing hook; keep the optional skills-router for ambiguous tasks and add a 32-case empirical routing benchmark.
- Add release documentation, third-party source notices, license text, and full manifest-path CI coverage.

## 0.1.5

- Current version declared by root, Codex, Grok, and Claude marketplace manifests.
- Existing portable skill catalog and plugin infrastructure.
