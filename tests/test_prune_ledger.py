import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "plugins" / "cstack" / "skills" / "md-docs" / "scripts" / "prune_ledger.py"

BEFORE = """# Ship

- Never paste tokens into commands.
- Merge with `gh pr merge <n> --squash --match-head-commit <sha>`.
- Wait at most 30 seconds for CI.
- Keep the plan short and readable for reviewers.
"""


def git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


class PruneLedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.email", "t@example.com")
        git(self.root, "config", "user.name", "t")
        (self.root / "ship.md").write_text(BEFORE, encoding="utf-8")
        (self.root / "old.md").write_text("# Old\n\nRun `make probe --rerun` three times.\n", encoding="utf-8")
        (self.root / "index.md").write_text("See [old](old.md).\n", encoding="utf-8")
        git(self.root, "add", ".")
        git(self.root, "commit", "-q", "-m", "base")

    def tearDown(self):
        self.tmp.cleanup()

    def run_ledger(self) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), "--base", "main"], cwd=self.root, capture_output=True, text=True)

    def test_reports_removed_rule_command_number_and_deleted_file(self):
        (self.root / "ship.md").write_text("# Ship\n\nKeep the plan short and readable for reviewers.\n", encoding="utf-8")
        (self.root / "old.md").unlink()
        (self.root / "index.md").write_text("Nothing here.\n", encoding="utf-8")
        result = self.run_ledger()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("rule: Never paste tokens into commands.", result.stdout)
        self.assertIn("gh pr merge <n> --squash --match-head-commit <sha>", result.stdout)
        self.assertIn("30 seconds", result.stdout)
        self.assertIn("old.md: whole file", result.stdout)
        self.assertNotIn("index.md", result.stdout)
        self.assertNotIn("short and readable", result.stdout)

    def test_moved_and_reworded_facts_pass(self):
        (self.root / "ship.md").write_text(
            "# Ship\n\n- Merge with `gh pr merge <n> --squash --match-head-commit <sha>`, waiting at most 30 seconds for CI.\n"
            "- Never paste a token into a command.\n- Keep plans short and readable for reviewers.\n", encoding="utf-8")
        (self.root / "old.md").unlink()
        (self.root / "index.md").write_text("Run `make probe --rerun` three times.\n", encoding="utf-8")
        result = self.run_ledger()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("still in the head tree", result.stdout)


if __name__ == "__main__":
    unittest.main()
