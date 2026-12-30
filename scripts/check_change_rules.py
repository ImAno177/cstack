"""Fail a change that skips the repository's change rules: a test for code, a version bump for plugin content, and no new code comments."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = (".py", ".js")
CODE_DIRS = ("scripts/", "plugins/cstack/hooks/")


def git(*args: str) -> str:
    return subprocess.run(["git", "-c", "core.quotepath=false", "-C", str(ROOT), *args], check=True, capture_output=True, text=True).stdout


def changed_files(base: str) -> list[str]:
    tracked = git("diff", "--name-only", base, "--").splitlines()
    untracked = git("ls-files", "--others", "--exclude-standard").splitlines()
    return sorted(set(tracked) | set(untracked))


def catalog_version(ref: str | None) -> str | None:
    if ref is None:
        return json.loads((ROOT / ".cstack" / "catalog.json").read_text(encoding="utf-8"))["version"]
    try:
        return json.loads(git("show", f"{ref}:.cstack/catalog.json"))["version"]
    except subprocess.CalledProcessError:
        return None


def violations(files: list[str], base_version: str | None = None, head_version: str | None = None) -> list[str]:
    errors = []
    plugin_files = [f for f in files if f.startswith("plugins/")]
    if plugin_files and base_version is not None and base_version == head_version:
        errors.append(f"plugin content changed ({', '.join(plugin_files[:5])}) but the version in .cstack/catalog.json is still "
                      f"{head_version}: bump it and run python scripts/build_manifests.py, or installed plugins never update.")
    code = [f for f in files if f.endswith(CODE) and f.startswith(CODE_DIRS) and "/skills/" not in f]
    if code and not any(f.startswith("tests/") for f in files):
        errors.append(f"code changed without a test change ({', '.join(code[:5])}): add or update a test in tests/ that fails without the change.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="origin/main", help="git ref to compare against")
    args = parser.parse_args()
    base = git("merge-base", "HEAD", args.base).strip()
    errors = violations(changed_files(base), catalog_version(base), catalog_version(None))
    sweep = subprocess.run(["node", str(ROOT / "plugins" / "cstack" / "skills" / "no-comments" / "scripts" / "find-comments.js"), base],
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
