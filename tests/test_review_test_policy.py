import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / "plugins" / "cstack"
HIGH_RISK = "a migration, persistence format, trust or security check, or parser of untrusted input"


class ReviewTestPolicyTests(unittest.TestCase):
    def read(self, relative: str) -> str:
        return (PLUGIN / relative).read_text(encoding="utf-8")

    def test_verifier_treats_untested_helpers_as_notes(self):
        text = self.read("agents/verifier.md")
        self.assertNotIn("new logic with no test", text)
        self.assertIn("a missing test is a note, not a problem", text)
        self.assertIn(HIGH_RISK, text)
        self.assertIn("own test policy", text)
        self.assertIn("`VERDICT: PASS+NOTES` when it passes and you have non-blocking observations, such as untested internal helpers.", text)

    def test_change_review_narrows_missing_test_and_flags_test_bloat(self):
        text = self.read("skills/change-review/SKILL.md")
        self.assertNotIn("risky new logic", text)
        self.assertIn(f"**Missing test:** {HIGH_RISK}", text)
        self.assertIn("is not a finding", text)
        self.assertIn("implementation-mirroring tests to delete", text)

    def test_implementer_adds_tests_only_where_required(self):
        self.assertIn(HIGH_RISK, self.read("agents/implementer.md"))


if __name__ == "__main__":
    unittest.main()
