@AGENTS.md

# cstack repository rules

- Before finishing, run `python scripts/build_manifests.py --check`, `python scripts/validate_plugin.py`, `python scripts/validate_skill_stack.py`, and `python -m unittest discover -s tests -p 'test_*.py'`.
- Add one line to `CHANGELOG.md` under `## Unreleased` for a change to scripts, validators, skills, hooks, or CI.
- Add or update a test in `tests/` for every behavior change.
- Keep comments out of code. Change only the files the task needs.
