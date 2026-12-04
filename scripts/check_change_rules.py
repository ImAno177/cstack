"""Fail a change that skips the repository's change rules: a CHANGELOG line, a test for code, and no new code comments."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USER_VISIBLE = ("plugins/", "scripts/", ".github/", ".cstack/", "benchmarks/")
CODE = (".py", ".js")
CODE_DIRS = ("scripts/", "plugins/cstack/hooks/", "benchmarks/")


def git(*args: str) -> str:
    return subprocess.run(["git", "-c", "core.quotepath=false", "-C", str(ROOT), *args], check=True, capture_output=True, text=True).stdout


def changed_files(base: str) -> list[str]:
    tracked = git("diff", "--name-only", base, "--").splitlines()
    untracked = git("ls-files", "--others", "--exclude-standard").splitlines()
    return sorted(set(tracked) | set(untracked))


def violations(files: list[str]) -> list[str]:
    errors = []
    if any(f.startswith(USER_VISIBLE) for f in files) and "CHANGELOG.md" not in files:
        errors.append("this change touches plugins, scripts, CI, policy, or benchmarks but not CHANGELOG.md: "
                      "add one line under '## Unreleased' that says what changed for a user.")
    code = [f for f in files if f.endswith(CODE) and f.startswith(CODE_DIRS) and "/skills/" not in f]
    if code and not any(f.startswith("tests/") for f in files):
        errors.append(f"code changed without a test change ({', '.join(code[:5])}): add or update a test in tests/ that fails without the change.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="origin/main", help="git ref to compare against")
    args = parser.parse_args()
    base = git("merge-base", "HEAD", args.base).strip()
    errors = violations(changed_files(base))
    sweep = subprocess.run(["node", str(ROOT / "plugins" / "cstack" / "hooks" / "comment-guard.js"), "--diff", base],
                           cwd=ROOT, capture_output=True, text=True)
    if sweep.returncode:
        errors.append("code comments added; say it with names, types, or tests, or keep only a license, tool directive, "
                      "public API contract, or external constraint:\n" + sweep.stdout.strip())
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"change rules hold against {base[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
