### Authoring a skill

1. Give the skill one recognizable outcome and a description that states what it does, when to use it, and which sibling skill to use instead when one overlaps. Add the sibling to `overlap_groups` in `.cstack/skill-policy.json` so the validator checks both descriptions name each other.
2. Keep `SKILL.md` as the interface. Put conditional detail in focused references, scripts, or assets, and say at the step that needs one exactly when to read it.
3. Write rules as direct imperatives ("Run `x` before y"), not conditions first ("If y, run `x`"). Name the concrete command, path, flag, or identifier each rule needs; prose that names none rarely changes behaviour.
4. Spend most words on the procedure: ordered steps of what to inspect, what is wrong, what to change, and how to confirm it. Name the file or location the task needs in each step that uses it.
5. Cover, where they apply: when the skill does not apply; required tools with a readiness check; executable invocation with arguments and expected output; ordering and how intermediate artifacts pass; the outcome an alternative method must preserve.
6. End with `Done when` criteria on the real deliverable and an `If it fails` section: what must change before a retry, when to stop or switch method. List only checks the agent can run where it works; a check that cannot run burns steps. Phrase recovery advice so the agent commits to an edit instead of exploring further. Never relax the acceptance criteria during repair.
7. Cut examples before steps or checks; they cost the most text per effect. For a fixed output format, end with exactly one worked example and check it against every rule of this skill and of any overlapping sibling. A one-sided example makes agents drop the other skill's rules when both are loaded.
8. Link every supporting file from the entrypoint and avoid copied manuals or placeholder files.
9. Validate metadata, paths, and links with the stack validators. Run representative tasks with and without the change when selection or side effects are easy to regress; keep a change only when it fired and helped across repeated runs.
10. Delete prose that does not change a decision. Before deleting a rule, confirm agents should stop following it; a deleted rule stops being followed.
11. Write for the smallest model that will load the skill.
