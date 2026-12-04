import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "plugins" / "cstack" / "skills" / "no-prose" / "scripts" / "inventory.py"


class InventoryTests(unittest.TestCase):
    def run_inventory(self, root: Path, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(root), *args], cwd=root, capture_output=True, text=True)

    def test_counts_always_on_files_and_listed_descriptions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text("- règle\n", encoding="utf-8")
            listed = root / "skills" / "a" / "SKILL.md"
            listed.parent.mkdir(parents=True)
            listed.write_text("---\nname: a\ndescription: Does a.\n---\nbody\n", encoding="utf-8")
            hidden = root / "skills" / "b" / "SKILL.md"
            hidden.parent.mkdir(parents=True)
            hidden.write_text("---\nname: b\ndescription: Does b.\ndisable-model-invocation: true\n---\n", encoding="utf-8")
            (root / "README.md").write_text("not agent-facing\n", encoding="utf-8")
            (root / "node_modules" / "x").mkdir(parents=True)
            (root / "node_modules" / "x" / "AGENTS.md").write_text("vendored\n", encoding="utf-8")
            result = self.run_inventory(root, ".", "--json")
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(result.stdout)
            paths = [f["path"] for f in data["files"]]
            self.assertEqual(paths[0], "AGENTS.md")
            self.assertEqual(sorted(paths), ["AGENTS.md", "skills/a/SKILL.md", "skills/b/SKILL.md"])
            self.assertEqual(data["totals"]["always_on_bytes"], len("- règle\n".encode()) + len("Does a."))

    def test_missing_path_and_empty_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            missing = self.run_inventory(root, "nope")
            self.assertEqual(missing.returncode, 2)
            self.assertIn("no such path", missing.stderr)
            empty = self.run_inventory(root)
            self.assertEqual(empty.returncode, 0)
            self.assertIn("0 files, 0 bytes", empty.stdout)


if __name__ == "__main__":
    unittest.main()
