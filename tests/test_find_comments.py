import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

NODE = shutil.which("node")
SCRIPT = Path(__file__).resolve().parents[1] / "plugins" / "cstack" / "skills" / "no-comments" / "scripts" / "find-comments.js"


@unittest.skipUnless(NODE, "node is required")
class FindCommentsTests(unittest.TestCase):
    def test_lists_comments_added_since_a_ref(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git = lambda *a: subprocess.run(["git", "-C", str(root), *a], check=True, capture_output=True)
            sweep = lambda: subprocess.run([NODE, str(SCRIPT), "HEAD"], cwd=root, capture_output=True, text=True)
            git("init", "-q")
            (root / "a.py").write_text("x = 1\n", encoding="utf-8")
            (root / "sp ace.py").write_text("x = 1\n", encoding="utf-8")
            git("add", "-A")
            git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "base")
            (root / "a.py").write_text("x = 1\n# explain x\ny = 2\n# SPDX-License-Identifier: MIT\n", encoding="utf-8")
            (root / "sp ace.py").write_text("x = 1\n# spaced\n", encoding="utf-8")
            (root / "new.js").write_text("// fresh\nlet z = '// not a comment';\n", encoding="utf-8")
            (root / "ñandú.py").write_text("# acento\n", encoding="utf-8")
            (root / "notes.md").write_text("# heading\n", encoding="utf-8")
            found = sweep()
            self.assertEqual(found.returncode, 1, found.stderr)
            for line in ["a.py:2: # explain x", "new.js:1: // fresh", "sp ace.py:2: # spaced", "ñandú.py:1: # acento", "4 comments added"]:
                self.assertIn(line, found.stdout)
            self.assertNotIn("SPDX", found.stdout)
            self.assertNotIn("not a comment", found.stdout)
            for name in ["new.js", "ñandú.py"]:
                (root / name).unlink()
            (root / "a.py").write_text("x = 1\n", encoding="utf-8")
            (root / "sp ace.py").write_text("x = 1\n", encoding="utf-8")
            self.assertEqual(sweep().returncode, 0)


if __name__ == "__main__":
    unittest.main()
