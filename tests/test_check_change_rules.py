import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from check_change_rules import violations


class ChangeRuleTests(unittest.TestCase):
    def test_user_visible_change_needs_changelog(self):
        errors = violations(["plugins/cstack/skills/tdd/SKILL.md"])
        self.assertEqual(len(errors), 1)
        self.assertIn("CHANGELOG.md", errors[0])
        self.assertEqual(violations(["plugins/cstack/skills/tdd/SKILL.md", "CHANGELOG.md"]), [])

    def test_code_change_needs_test_change(self):
        errors = violations(["scripts/build_manifests.py", "CHANGELOG.md"])
        self.assertEqual(len(errors), 1)
        self.assertIn("scripts/build_manifests.py", errors[0])
        self.assertEqual(violations(["plugins/cstack/hooks/lib.js", "tests/test_hooks.py", "CHANGELOG.md"]), [])

    def test_skill_scripts_and_docs_only_changes(self):
        self.assertEqual(violations(["plugins/cstack/skills/x/scripts/run.py", "CHANGELOG.md"]), [])
        self.assertEqual(violations(["README.md", "CONTRIBUTING.md"]), [])
        self.assertEqual(violations(["notes/run.py"]), [])
        self.assertEqual(violations([]), [])


if __name__ == "__main__":
    unittest.main()
