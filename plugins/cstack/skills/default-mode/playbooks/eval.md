### Agent evaluation

Evaluate a model and its harness together. Scale the design to the change: skip a full eval for a mechanical fix, and use only the controls that could change the decision.

1. Preregister before any run: freeze the variants, tasks, environment, tools, model configuration, deterministic checks, exclusion rule, and the threshold for promoting a variant, and commit them.
2. Pair the variant with an unmodified control on identical `(task, model)` cells. Add a negative-control task when the change could over-trigger or bloat unrelated work. For a change with several parts, ablate (minimal subset or leave-one-out) so dead parts do not ride along.
3. Use clean isolated workspaces and organic prompts. Do not leak the rubric, the checks, or variant names, and do not tell a candidate other candidates exist. Pilot the baseline once to rule out a floor or ceiling.
4. Verify delivery before trusting a run: a canary passed the same way as the variant must come back, because a host can silently skip an instruction file.
5. Run `k >= 2` independent trials per cell when variance could flip the verdict (3 for a prune decision). Interleave arms, report the spread, and call a gap inside the noise inconclusive.
6. Grade deterministically first. Use a judge only for what checks cannot decide: a different model, from another vendor where available, seeing outputs under random labels with SHAs, branch names, and agent notes removed. For pairwise judging, run both orders and count a flip as a tie, and check whether winners are just longer.
7. Audit transcripts, not self-reports: confirm the treatment arm opened what it was meant to, the control never read sibling variants, git history, or other runs, and nothing came from outside the workspace. With dropouts, report totals over all assigned runs before any per-protocol slice.
8. Read every output yourself and compare it to the judge. When the output is prose or judgment a person reads, include blinded baseline-versus-variant pairs.

**Reply:** variant, checks and rubric, per-run scores and spread, judge verdict if run, audit findings, and whether to promote, trim, or reject the variant under the preregistered rule.
