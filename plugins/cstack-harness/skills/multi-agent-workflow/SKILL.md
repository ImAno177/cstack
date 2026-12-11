---
name: multi-agent-workflow
description: Coordinate two or more agents for bounded parallel research, review, or implementation with isolated ownership, explicit handoffs, and independent verification. Use when delegating independent work. Not for short, sequential, or shared-state tasks (stay direct), same-task alternatives (use `arena` (cstack plugin)), or coverage slices over a large surface (use `swarm` (cstack plugin)).
---

# Multi-agent workflow

Use multiple agents only when the work splits into independent, bounded questions. Parallel agents cost about 1.5 to 4 times the tokens of one agent, often take longer end to end, and gain little on bounded tasks. They pay off on large or hard work in three shapes: complementary parts with clear ownership, alternative attempts at one problem, and independent validation of the main agent's work. When the gain you want is more checking or a fresh look, tell one agent which checks to run, or restart it with a clean context, before fanning out. Keep short tasks, ordered steps, and edits to one shared resource in the main agent. When the cstack plugin is installed, read `default-mode/references/subagents.md` in it before the first spawn for the host's spawn, worktree, and model mechanics.

## Delegate

- Split by independent question or ownership boundary. Do not send the same question to several agents unless an independent comparison is the goal.
- Prefer read-only research, review, and validation lanes. Give each agent one goal, the allowed paths, the inputs, the expected output, and a done condition.
- Start with at most three concurrent agents and one delegation level. Increase either cap only when measured quality, latency, and cost justify it; never allow unbounded nested delegation.
- Give every worker a time, retry, and output budget. A worker may not spawn another worker unless the parent explicitly grants a bounded budget.
- Start one unit through kickoff, execution, verification, and handoff before fanning out when the delegation shape is new. This catches a bad brief once instead of multiplying it.
- Every brief names the done predicate, allowed paths, forbidden actions, exact evidence, and the result schema. A worker that cannot name its proof is not ready to start.

## Isolate writes

- Never let parallel agents edit the same working tree, branch, file, or mutable state, including temp paths, fixtures, and installed tools.
- Write the shared interface or common code in the main agent before fan-out and put it in every brief; an interface no agent owns is where integration breaks.
- Give each writing agent its own worktree, branch, or output path, for example `git worktree add <path> -b <branch> <sha>`. Keep the main agent as the merge owner and apply changes sequentially.
- Keep implementation in one agent and delegate read-only work only when the host cannot provide real isolation.

## Reconcile

- Read each result as it arrives instead of waiting for the whole batch, and keep time in the budget for integration. Wait for every spawned agent or mark the missing result incomplete. A clean process exit is not evidence that the task succeeded.
- Require each result to state status, scope, changed paths, commands run, evidence, blockers, and next action. Read it, check its paths and claims against the repository, and resolve contradictions before editing.
- For a code-ready change, assign a verifier who did not write it and who checks the current head. A new head needs a new verdict unless the relevant proof is unchanged and that reuse is explicit.
- Weigh results by their evidence, not by how many agents agree; one specific, proven finding outweighs several generic ones. Carry each caveat a worker stated into your report.
- Trust the artifact and the proof, not a green checklist or a worker's summary. Drop results with missing evidence and record the gap instead of treating silence as success.
- After merging each write, run the smallest real check, and after the last merge rerun the checks on the integrated result with inputs no worker used. Remove worktrees (`git worktree remove <path>`), scratch files, logs, and generated artifacts that the repository does not own.
- Do not put secrets or unnecessary user data in prompts, shared outputs, or handoff files.

## Done when

- Every spawned agent has a result with status, changed paths, commands run, and evidence, or is recorded as incomplete.
- `git status` and `git worktree list` show only the merged changes and no leftover worker trees; the smallest real check passes on the merged result.

## If it fails

Read the worker's evidence before rerunning. Change the brief (scope, inputs, done predicate) before a retry, and allow one retry per worker. After the second failure, take the unit back into the main agent or drop it and report the gap; keep the done predicate unchanged.
