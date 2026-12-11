import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from check_change_rules import violations


class ChangeRuleTests(unittest.TestCase):
    def test_skill_change_needs_no_changelog(self):
        self.assertEqual(violations(["plugins/cstack/skills/tdd/SKILL.md"]), [])
        self.assertEqual(violations([".github/workflows/validate-cstack.yml", ".cstack/catalog.json"]), [])

    def test_code_change_needs_test_change(self):
        errors = violations(["scripts/build_manifests.py"])
        self.assertEqual(len(errors), 1)
        self.assertIn("scripts/build_manifests.py", errors[0])
        self.assertEqual(violations(["plugins/cstack/hooks/lib.js", "tests/test_hooks.py"]), [])

    def test_skill_scripts_and_docs_only_changes(self):
        self.assertEqual(violations(["plugins/cstack/skills/x/scripts/run.py"]), [])
        self.assertEqual(violations(["README.md", "CONTRIBUTING.md"]), [])
        self.assertEqual(violations(["notes/run.py"]), [])
        self.assertEqual(violations([]), [])


if __name__ == "__main__":
    unittest.main()
