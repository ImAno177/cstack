# cstack

Skills for coding agents, as three Claude Code plugins. Install only the ones you need. Any agent that reads [Agent Skills](https://github.com/vercel-labs/skills) can load the skills through `npx skills`.

| Plugin | Install id | What it holds | Skills (listed / total) |
| --- | --- | --- | --- |
| `cstack` | `cstack@cstack` | Engineering workflow: `default-mode` and its task playbooks, test-first fixes, change review and audits, commit and PR conventions, user-started workflows (`/cstack:arena`, `/cstack:swarm`, `/cstack:interrogate`, …), the principles, the verifier, researcher, and implementer subagents, and the merge hooks. | 17 / 64 |
| `cstack-harness` | `cstack-harness@cstack` | Building and running agents: long-run context, completion checks, multi-agent work, evaluation, prompt and skill audits. | 7 / 7 |
| `cstack-research` | `cstack-research@cstack` | Research and ML: literature reviews with verified citations, Kaggle benchmarks, LoRA fine-tuning, quantization. | 4 / 4 |

"Listed" skills have their description in the model's context on every turn, and the model picks them on its own. The others run only when you type them (`/cstack:<name>`) or when a listed skill, usually `default-mode`, links to them. The `model-skill` hook injects the `if-u-are-<model>` skill for the model the host reports; `if-u-are-haiku-5-5` stays listed because the Haiku subagents preload it.

## Install

```sh
claude plugin marketplace add ImAno177/cstack
claude plugin install cstack@cstack
claude plugin install cstack-harness@cstack
claude plugin install cstack-research@cstack
```

Claude Code updates a plugin only when its version changes, and third-party marketplaces do not auto-update by default. Turn on auto-update for `cstack` under `/plugin`, Marketplaces, or run `claude plugin marketplace update cstack` and `claude plugin update cstack@cstack`.

Skills load as `/cstack:<skill>`, and subagents as `cstack:verifier`, `cstack:researcher`, and `cstack:implementer`. Plugins do not load instruction files; to use `AGENTS.md` everywhere, add `@~/.claude/plugins/marketplaces/cstack/AGENTS.md` to `~/.claude/CLAUDE.md`.

Other agents (Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot):

```sh
npx skills add ImAno177/cstack
npx skills add ImAno177/cstack --skill tdd change-review
```

## Skills from their owners

Install these from the source rather than copying them here: `cloudflare/skills` (with `web-perf` and the security audit), `huggingface/skills`, `Kaggle/kaggle-cli`, `googlecolab/google-colab-cli`, `android/skills` (`testing-setup`), `K-Dense-AI/claude-scientific-skills` (`scientific-slides`, `scientific-visualization`), and `anthropics/skills` (`frontend-design`, `mcp-builder`, `skill-creator`), each with `npx skills add <owner/repo>`.

## Hooks

| Hook | What it does |
| --- | --- |
| `model-skill` | Injects the `if-u-are-<model>` skill for the model the host reports. |
| `merge-gate` | Blocks `gh pr merge` and API or MCP merges unless they name the full head SHA and a verifier recorded `PASS` or `PASS+NOTES` for it. |
| `verdict-record` | Records the final `VERDICT:` line of a `cstack:verifier` report against the SHA on its `Head:` line. |

`CSTACK_HOOKS=off` turns every hook off, and `CSTACK_HOOKS_DISABLE=merge-gate` turns off named ones. The hooks need Node.js.

## Develop

`.cstack/catalog.json` holds the plugin names, descriptions, and version. `python scripts/build_manifests.py` generates `.claude-plugin/`, each plugin's `.claude-plugin/plugin.json`, and `skills.sh.json` from it. [CONTRIBUTING.md](CONTRIBUTING.md) has the checks and the rules for adding a skill.

## License

[MIT](LICENSE). Adapted skills keep their upstream notices; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
