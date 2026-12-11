# Skills audit, 2026-12-11

What cstack holds, what it lacks, and what it carried without need, checked against pstack and anthropics/skills.

Sources: cstack `6635f71`; [cursor/plugins](https://github.com/cursor/plugins) `8b41f68` (2026-12-10), pstack 0.15.51; [anthropics/skills](https://github.com/anthropics/skills) `c82f95b` (2026-12-04); [android/skills](https://github.com/android/skills) default branch on 2026-12-11.

## 1. Inventory

| Plugin | Skills before | After | Listed after |
| --- | --- | --- | --- |
| `cstack` | 72 | 71 | 21 |
| `cstack-harness` | 9 | 9 | 9 |
| `cstack-research` | 6 | 6 | 6 |

Third-party content found in the tree and where it came from:

| Skill | Source | Notice before | State before |
| --- | --- | --- | --- |
| `frontend-design` | anthropics/skills | `LICENSE.txt` in folder | Copy of the June 2026 text; upstream rewrote it on 2026-09-03 (#1713) |
| `android-testing-setup` | android/skills `testing/testing-setup` (Google, Apache-2.0) | None; frontmatter pointed at a `LICENSE.txt` the folder lacked | Behind upstream in four files, missing `compose-screenshot-testing-with-testsuites.md` |
| `prompt-audit` | anthropics/skills `claude-api/shared/prompt-audit.md` (Apache-2.0) | Inline link only | Adapted |
| `scientific-slides`, `scientific-visualization` | K-Dense-AI/claude-scientific-skills (MIT) | `LICENSE` in `scientific-slides` only | Adapted |
| pstack-derived skills and playbooks | cursor/plugins pstack (MIT) | Listed | In sync with 0.15.51 except the deferrals in section 3 |

## 2. Changes in this pass

| Change | Reason |
| --- | --- |
| Remove `android-testing-setup` | A stale vendored copy with no license notice. Google publishes it with updates as a Claude Code and Codex marketplace, the same reason 0.9.0 removed the Cloudflare and Hugging Face copies. The README gives the install command. |
| Sync `frontend-design` to anthropics/skills `41bbe19` | Upstream added the SaaS-card and template-chrome tells, the typographic defaults to avoid, and a plan-then-review process. The file is a verbatim copy, so it is replaced, not merged. |
| Add `agent-harness/references/harness-audit.md` | Anthropic added a harness audit to `claude-api` on 2026-12-04: classify each piece of the loop, tools, context handling, sub-agents and settings as a guard the model now supplies, a per-model setting, a measured value, or a fact; scan four groups of stale patterns; keep safety and deterministic checks; verify each change as a hypothesis. cstack's `prompt-audit` covered only the text. It is a reference of an existing listed skill, so the listing does not grow. `prompt-audit` points at it. |
| `validate_plugin.py` fails when a skill's `license` names a file the folder lacks | The `android-testing-setup` defect, made impossible. |
| THIRD_PARTY_NOTICES gains Anthropic and K-Dense sections | Apache-2.0 and MIT attribution that was missing. |

## 3. pstack

No file under `pstack/` changed between `aa9d1df` (0.15.51, already reviewed in [pstack-audit-2026-11-21.md](pstack-audit-2026-11-21.md)) and `8b41f68`. The only later cursor/plugins change near skills is a repository script that routes pull requests adding skills or rules to a person (`412e5b3`), which is about that repository's review process.

Still deferred from earlier reviews, each needing its own PR with tests:

- `/statechart` Lean 4 proof compilation (#1366) and its prose update (#1389).
- The native-Windows statechart fix (#1292).
- `worktree-audit.sh` as a read-only audit, and the `watch-pr` policy ideas.
- `autopilot-full` and `autopilot-stack` playbooks.

Still not copied: `automate-me`, `setup-pstack`, `poteto-help`, `make-bot-ui`, `bro`, for the reasons in the 2026-11-21 review.

## 4. anthropics/skills

| Skill | Since | Decision |
| --- | --- | --- |
| `claude-api` `harness-audit` guide | 2026-12-04 | Adapted into `agent-harness` (section 2). |
| `claude-api` `prompt-audit` guide | updated through 2026-12-04 | `prompt-audit` keeps its host-neutral contract; the update is Claude API wording (effort, thinking, caching) that does not apply across hosts. |
| `frontend-design` | 2026-09-03 | Synced. |
| `discernment-nudge` | 2026-08-17 | Not added. It adds follow-up questions to advice in chat and excludes code the user will run, which is cstack's whole scope. |
| `academy-guide` | 2026-08-17 | Not added: a guide to Anthropic's courses. |
| `mcp-builder` | v2 TypeScript SDK on 2026-10-28 | Not vendored. A real gap for `cstack-harness`, filled by installing it from anthropics/skills (README). |
| `skill-creator` | | Not vendored. Its eval and description-tuning loop goes beyond `default-mode`'s `authoring-a-skill` playbook; install it from anthropics/skills. |
| `webapp-testing` | | cstack's `webapp-testing` is its own text (MIT), not a copy; no change. |
| `docx`, `pptx`, `xlsx`, `pdf`, `doc-coauthoring`, `internal-comms`, art, theme, Slack GIF, `web-artifacts-builder`, `brand-guidelines` | | Out of scope for engineering, agents, and research. |

Claude Code also ships built-in `/code-review`, `/security-review`, `/simplify`, and `/run`. They overlap `change-review`, `security-audit`, `unslop`, and `webapp-testing` on Claude Code only; cstack keeps its own because Codex, Grok Build, and Cursor do not have them.

## 5. Remaining findings, not acted on

- `ketchup-video`, `shortcut-debt`, `sharpen`, `teach`, and `in-your-own-words` are user-started and linked from no route. That matches their design (typed commands), not a defect.
- `pin-rule` is listed but linked from no skill; only the README names it, and its description carries the routing.
- The listed `typescript-best-practices`, `md-docs`, and the three research ML skills have no route from `default-mode`; they rely on their descriptions. The 2026-12-04 ablation saw no listed skill opened on out-of-scope tasks, so pruning them needs an in-scope ablation first.
- Routing has not been re-measured for this change; it removes one listed skill and changes no description.

## 6. Second pass: generality

A scan of all 86 skills for product names, host lists, model ids, and vague or promotional descriptions.

| Change | Reason |
| --- | --- |
| `agent-harness` description names the work instead of five products (Codex, Claude Code, DSH, Pi, Prime Agent); `references/lfm3-pi.md` and the Node/Pi coding line removed | One model's integration notes and one runtime's file conventions are not general harness guidance. `harness-matrix.md` keeps the product comparison as reference. |
| `default-mode`, `prompt-audit`, `continual-learning` say "the current host" instead of listing four hosts; the Git Bash and `adb` line leaves `default-mode` | A host list goes stale when a host is added; a single-tool Windows tip does not belong in the always-relevant router. |
| Descriptions of `conventional-commit`, `create-pr` (now `pull-request`), `typescript-best-practices` say what the skill produces, not "best conventions" or "best practices" | The model routes on the description; a vague one cannot be told apart from a neighbor. |
| `peft-lora-qlora` and `bitsandbytes-quantization` descriptions lose upstream marketing figures ("25+ methods", "50-75%") and point at each other | Unverified numbers in a routing text; the two skills overlap on QLoRA. |
| `create-pr` (now `pull-request`) names new branches `<type>/<topic>` unless the host or user assigns one | Branch names were left to chance. |

Kept on purpose: `if-u-are-<model>` skills (model-specific by design), "on Claude Code, …" hints that sit beside a host-neutral instruction, the `frontend-design` text (verbatim upstream), and `write-kaggle-benchmarks` (a tool-specific skill in the research plugin). Listed descriptions in `cstack` stay under the 6,600-byte budget.

## 7. Third pass: outdated content and length

| Change | Reason |
| --- | --- |
| Remove the vendored `frontend-design` | `CONTRIBUTING.md` forbids copying a skill another project publishes, and Anthropic publishes it in `example-skills@anthropic-agent-skills`. The first pass synced it; this pass applies the repository's own rule. |
| Rename `create-pr` to `pull-request` | The name describes the artifact, not one command, and the skill also edits descriptions. |
| Add `if-u-are-sonnet-5-5` | Sonnet 5.5 is a current model, and the 2026-12-04 ablation saw agents look for this skill. Its rules come from Anthropic's Sonnet 5.5 migration guide. `if-u-are-fable-5-2` was checked against the 2026-12-01 Fable 5.2 guide and still matches. |
| Remove `Sources` and `Reported by users` sections and citation lines from skills | At the user's request: skills carry instructions, not citations. Attribution stays in `THIRD_PARTY_NOTICES.md`. |
| Shorten `conventional-commit`, `change-review`, `repo-audit` | The same rules in fewer lines; `repo-audit` now reuses `change-review`'s checklist and format instead of restating it. |
| `docs/architecture.md`: current listed count; `no-comments` no longer listed as not ported | Stale since 0.10. |

`references/` folders stay. Other long entrypoints (`technical-writing`, `statechart`, `md-docs`, `show-me-your-work`, `reflect`) are candidates for the same treatment.
