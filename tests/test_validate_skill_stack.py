import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import tempfile

from validate_skill_stack import validate_overlap_groups, validate_prose_budget


class OverlapGroupTests(unittest.TestCase):
    def check(self, groups, descriptions):
        errors: list[str] = []
        validate_overlap_groups(groups, descriptions, errors)
        return errors

    def test_members_naming_each_other_pass(self):
        descriptions = {"a-skill": "Not for x; use b-skill.", "b-skill": "Not for y; use `a-skill`."}
        self.assertEqual(self.check([["a-skill", "b-skill"]], descriptions), [])

    def test_missing_sibling_reported(self):
        descriptions = {"a-skill": "Does a.", "b-skill": "Use a-skill instead."}
        self.assertEqual(
            self.check([["a-skill", "b-skill"]], descriptions),
            ["description of a-skill does not name overlapping skill b-skill"],
        )

    def test_prefix_of_longer_name_does_not_count(self):
        descriptions = {"review": "Use change-review-x.", "change-review-x": "Use review."}
        self.assertEqual(
            self.check([["review", "change-review-x"]], descriptions),
            [],
        )
        descriptions = {"review": "Use change-review.", "change-review-x": "Use review."}
        self.assertIn(
            "description of review does not name overlapping skill change-review-x",
            self.check([["review", "change-review-x"]], descriptions),
        )

    def test_unknown_and_invalid_groups_reported(self):
        errors = self.check([["ghost", "a"], ["solo"]], {"a": "ghost"})
        self.assertIn("overlap group names unknown skill: ghost", errors)
        self.assertIn("invalid overlap group: ['solo']", errors)


class ProseBudgetTests(unittest.TestCase):
    def test_file_and_listing_over_budget_name_the_fix(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text("ü" * 60, encoding="utf-8")
            errors: list[str] = []
            policy = {"prose_budget_bytes": {"AGENTS.md": 100, "missing.md": 0}, "max_listed_description_bytes_per_plugin": 50}
            validate_prose_budget(root, policy, {"p": 51, "q": 50}, errors)
            self.assertEqual(len(errors), 2)
            self.assertIn("AGENTS.md is 120 bytes; its always-on budget is 100", errors[0])
            self.assertIn("p lists 51 bytes", errors[1])
            self.assertIn("no-prose", errors[0])

    def test_within_budget_and_no_policy_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text("x" * 100, encoding="utf-8")
            errors: list[str] = []
            validate_prose_budget(root, {"prose_budget_bytes": {"AGENTS.md": 100}}, {"p": 10**6}, errors)
            validate_prose_budget(root, {}, {"p": 10**6}, errors)
            self.assertEqual(errors, [])



class ListedDescriptionCapTests(unittest.TestCase):
    def run_stack(self, description: str, hidden: bool) -> "subprocess.CompletedProcess":
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".cstack").mkdir()
            (root / ".cstack" / "skill-policy.json").write_text('{"max_listed_description_chars": 40}', encoding="utf-8")
            skill = root / "plugins" / "p" / "skills" / "s"
            skill.mkdir(parents=True)
            extra = "disable-model-invocation: true\n" if hidden else ""
            (skill / "SKILL.md").write_text(f"---\nname: s\ndescription: {description}\n{extra}---\n# S\n", encoding="utf-8")
            script = Path(__file__).resolve().parents[1] / "scripts" / "validate_skill_stack.py"
            return subprocess.run([sys.executable, str(script), "--root", str(root)], capture_output=True, text=True)

    def test_long_listed_description_fails_with_the_fix(self):
        result = self.run_stack("x" * 41, hidden=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("listed description is 41 characters; the cap is 40", result.stderr)

    def test_short_or_unlisted_description_passes(self):
        self.assertEqual(self.run_stack("x" * 40, hidden=False).returncode, 0)
        self.assertEqual(self.run_stack("x" * 400, hidden=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
