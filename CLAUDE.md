@AGENTS.md

# cstack repository rules

- Before finishing, run `python scripts/build_manifests.py --check`, `python scripts/validate_plugin.py`, `python scripts/validate_skill_stack.py`, and `python -m unittest discover -s tests -p 'test_*.py'`.
- Add or update a test in `tests/` for every change to code in `scripts/` or `plugins/*/hooks/`. Check skills and other prose with the validators, not with tests that pin their wording.
- Keep comments out of code. Change only the files the task needs.
