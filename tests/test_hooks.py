from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / "plugins" / "cstack"
HOOKS = ROOT / "hooks"
NODE = shutil.which("node")
SHA = "a" * 40
OTHER = "b" * 40


@unittest.skipUnless(NODE, "node is required for hook tests")
class HookTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.data = self.tmp / "data"
        self.project = self.tmp / "project"
        self.home = self.tmp / "home"
        self.project.mkdir()
        self.home.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def run_hook(self, name: str, payload: dict, **env: str) -> subprocess.CompletedProcess:
        environ = {
            **os.environ,
            "CLAUDE_PLUGIN_ROOT": str(ROOT),
            "CLAUDE_PLUGIN_DATA": str(self.data),
            "CLAUDE_PROJECT_DIR": str(self.project),
            "HOME": str(self.home),
            "USERPROFILE": str(self.home),
            "CSTACK_HOOKS": "",
            "CSTACK_HOOKS_DISABLE": "",
            "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "",
            **env,
        }
        return subprocess.run(
            [NODE, str(HOOKS / name)], input=json.dumps(payload), capture_output=True, text=True, env=environ, timeout=30
        )

    def context(self, result: subprocess.CompletedProcess) -> str:
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"] if result.stdout else ""

    def merge(self, sha: str = SHA) -> subprocess.CompletedProcess:
        cmd = f"gh pr merge 5 --squash --delete-branch --match-head-commit {sha}"
        return self.run_hook("merge-gate.js", {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": cmd}})

    def handback(self, message: str, agent_type: str = "cstack:verifier", event: str = "PostToolUse") -> subprocess.CompletedProcess:
        return self.run_hook(
            "verdict-record.js",
            {
                "hook_event_name": event,
                "session_id": "s1",
                "agent_id": "a1",
                "agent_type": agent_type,
                "tool_name": "SubagentHandback",
                "tool_input": {"message": message},
            },
        )

    def test_merge_gate_requires_sha_and_passing_verdict(self):
        no_sha = self.run_hook("merge-gate.js", {"tool_name": "Bash", "tool_input": {"command": "gh pr merge 5 --squash"}})
        self.assertEqual(no_sha.returncode, 2)
        self.assertIn("--match-head-commit", no_sha.stderr)
        self.assertEqual(self.merge().returncode, 2)
        self.assertEqual(self.handback(f"checked {SHA}\nVERDICT: PASS").returncode, 0)
        self.assertEqual(self.merge().returncode, 0)
        self.assertEqual(self.handback(f"checked {OTHER}\nVERDICT: FAIL").returncode, 0)
        failed = self.merge(OTHER)
        self.assertEqual(failed.returncode, 2)
        self.assertIn("FAIL", failed.stderr)

    def test_merge_gate_ignores_other_commands_and_bad_input(self):
        unrelated = self.run_hook("merge-gate.js", {"tool_name": "Bash", "tool_input": {"command": "gh pr view 5 && git status"}})
        self.assertEqual(unrelated.returncode, 0)
        garbage = subprocess.run([NODE, str(HOOKS / "merge-gate.js")], input="not json", capture_output=True, text=True)
        self.assertEqual(garbage.returncode, 0)

    def test_merge_gate_blocks_writes_to_verdict_records(self):
        target = str(self.data / "verdicts" / f"{SHA}.json")
        write = self.run_hook("merge-gate.js", {"tool_name": "Write", "tool_input": {"file_path": target, "content": "{}"}})
        self.assertEqual(write.returncode, 2)
        shell = self.run_hook("merge-gate.js", {"tool_name": "Bash", "tool_input": {"command": f"echo x > {target}"}})
        self.assertEqual(shell.returncode, 2)

    def test_verdict_record_needs_agent_sha_and_final_line(self):
        self.handback(f"checked {SHA}\nVERDICT: PASS\nthanks")
        self.assertFalse((self.data / "verdicts" / f"{SHA}.json").exists())
        no_agent = self.run_hook(
            "verdict-record.js",
            {"hook_event_name": "PostToolUse", "tool_name": "SubagentHandback", "tool_input": {"message": f"{SHA}\nVERDICT: PASS"}},
        )
        self.assertEqual(no_agent.returncode, 0)
        self.assertFalse((self.data / "verdicts" / f"{SHA}.json").exists())
        refused = self.handback("looks fine", agent_type="cstack:verifier", event="PreToolUse")
        self.assertEqual(refused.returncode, 2)
        self.assertIn("VERDICT", refused.stderr)

    def test_model_skill_injects_the_matching_skill(self):
        for model, skill in [
            ("claude-opus-5-5", "if-u-are-opus-5-5"),
            ("gpt-6.3-astra", "if-u-are-gpt-6-3-astra"),
            ("gemini-4-neon", "if-u-are-gemini-4-neon"),
            ("gemini-4-neon-xhigh", "if-u-are-gemini-4-neon"),
            ("gemini-helium", "if-u-are-gemini-helium"),
        ]:
            text = self.context(self.run_hook("model-skill.js", {"hook_event_name": "SessionStart", "session_id": "s", "model": model}))
            self.assertIn(skill, text)
            self.assertNotIn("\n---\n", text[:400])
        self.assertEqual(self.context(self.run_hook("model-skill.js", {"hook_event_name": "SessionStart", "model": "claude-fable-5-2[1m]"})), "")
        self.assertEqual(self.context(self.run_hook("model-skill.js", {"hook_event_name": "SessionStart", "model": "gpt-x"})), "")
        self.assertEqual(self.context(self.run_hook("model-skill.js", {"hook_event_name": "SessionStart", "model": "gpt-6.1-sol"})), "")
        self.assertEqual(self.context(self.run_hook("model-skill.js", {"hook_event_name": "SessionStart", "model": "gpt-6.2-astra"})), "")
        self.assertEqual(self.context(self.run_hook("model-skill.js", {"hook_event_name": "SessionStart", "model": "gpt-6.2-sol"})), "")
        self.assertEqual(self.context(self.run_hook("model-skill.js", {"hook_event_name": "SessionStart", "model": "gpt-5.6-luna"})), "")
        self.assertEqual(self.context(self.run_hook("model-skill.js", {"hook_event_name": "SessionStart", "model": "claude-sonnet-5-5"})), "")
        self.assertEqual(self.context(self.run_hook("model-skill.js", {"hook_event_name": "SessionStart", "model": "sonnet"})), "")
        self.assertEqual(self.context(self.run_hook("model-skill.js", {"hook_event_name": "SessionStart", "model": "gemini-3.8-flash"})), "")
        self.assertEqual(self.context(self.run_hook("model-skill.js", {"hook_event_name": "SessionStart", "model": "gemini-4-hydrogen"})), "")

    def test_model_skill_for_subagents(self):
        forced = self.run_hook(
            "model-skill.js",
            {"hook_event_name": "SubagentStart", "agent_id": "a", "agent_type": "Explore"},
            CLAUDE_CODE_SUBAGENT_MODEL="haiku",
            CLAUDE_CODE_SUBAGENT_MODEL_FORCE="1",
        )
        self.assertIn("if-u-are-haiku-5-5", self.context(forced))
        preloaded = self.run_hook(
            "model-skill.js",
            {"hook_event_name": "SubagentStart", "agent_type": "cstack:verifier"},
            CLAUDE_CODE_SUBAGENT_MODEL="haiku",
            CLAUDE_CODE_SUBAGENT_MODEL_FORCE="1",
        )
        self.assertEqual(self.context(preloaded), "")

    def test_only_verifiers_record_verdicts(self):
        self.handback(f"implemented {SHA}\nVERDICT: PASS", agent_type="cstack:implementer")
        self.handback(f"implemented {SHA}\nVERDICT: PASS", agent_type="general-purpose")
        self.assertEqual(self.merge().returncode, 2)
        allowed = self.run_hook(
            "verdict-record.js",
            {"hook_event_name": "SubagentStop", "session_id": "s", "agent_id": "g", "agent_type": "general-purpose", "last_assistant_message": f"{SHA}\nVERDICT: PASS"},
            CSTACK_VERIFIER_AGENTS="verifier,general-purpose",
        )
        self.assertEqual(allowed.returncode, 0)
        self.assertEqual(self.merge().returncode, 0)

    def test_verdict_uses_head_line_when_several_shas(self):
        self.handback(f"base {OTHER}\nHead: {SHA}\nVERDICT: PASS")
        self.assertEqual(self.merge().returncode, 0)
        self.assertEqual(self.merge(OTHER).returncode, 2)
        third = "c" * 40
        self.handback(f"base {OTHER}\nhead commit {third}\nVERDICT: PASS")
        self.assertEqual(self.merge(third).returncode, 2)
        refused = self.handback(f"base {OTHER}\nother {third}\nVERDICT: PASS", event="PreToolUse")
        self.assertEqual(refused.returncode, 2)
        self.assertIn("Head:", refused.stderr)

    def test_merge_gate_catches_wrapped_and_api_merges(self):
        bash = lambda cmd: self.run_hook("merge-gate.js", {"tool_name": "Bash", "tool_input": {"command": cmd}})
        for cmd in [
            "echo $(gh pr merge 5 --squash)",
            "(gh pr merge 5 --squash)",
            "/usr/bin/gh pr merge 5 --squash",
            '"C:\\Program Files\\GitHub CLI\\gh.exe" pr merge 5 --squash',
            'bash -c "gh pr merge 5 --squash"',
            "GH  pr   merge 5",
            "gh api repos/o/r/pulls/5/merge -X PUT",
            "curl -X PUT https://api.github.com/repos/o/r/pulls/5/merge",
            f"gh pr merge 5 --match-head-commit {SHA[:12]}",
        ]:
            self.assertEqual(bash(cmd).returncode, 2, cmd)
        self.handback(f"Head: {SHA}\nVERDICT: PASS")
        self.assertEqual(bash(f'gh pr merge 5 "--match-head-commit" "{SHA}"').returncode, 0)
        self.assertEqual(bash(f"gh pr merge 5 --match-head-commit {SHA.upper()}").returncode, 0)
        self.assertEqual(bash(f"gh api repos/o/r/pulls/5/merge -X PUT -f sha={SHA}").returncode, 0)
        self.assertEqual(bash("gh pr merge --help").returncode, 0)
        mcp = self.run_hook("merge-gate.js", {"tool_name": "mcp__github__merge_pull_request", "tool_input": {"pullNumber": 5}})
        self.assertEqual(mcp.returncode, 2)
        ok = self.run_hook("merge-gate.js", {"tool_name": "mcp__github__merge_pull_request", "tool_input": {"pullNumber": 5, "sha": SHA}})
        self.assertEqual(ok.returncode, 0)

    def test_merge_gate_ignores_quoted_text_and_rejects_two_shas(self):
        bash = lambda cmd: self.run_hook("merge-gate.js", {"tool_name": "Bash", "tool_input": {"command": cmd}})
        for cmd in [
            'git commit -m "gh pr merge 5 is next"',
            'git commit -m "run gh pr merge 5 next time with env set"',
            "echo 'gh pr merge 5 --squash'",
            "gh pr view 5",
            "gh pr checkout 5",
        ]:
            self.assertEqual(bash(cmd).returncode, 0, cmd)
        self.handback(f"Head: {SHA}\nVERDICT: PASS")
        two = bash(f"gh pr merge 5 --match-head-commit {SHA} --match-head-commit {OTHER}")
        self.assertEqual(two.returncode, 2)
        self.assertIn("exactly once", two.stderr)
        self.assertEqual(bash(f"gh pr merge 5 --squash --match-head-commit {SHA}; echo done").returncode, 0)
        self.assertEqual(bash(f"pwsh -Command \"gh pr merge 5 --squash\"").returncode, 2)
        self.assertEqual(bash('bash -c "echo \\"hi\\" && gh pr merge 5 --squash"').returncode, 2)
        self.assertEqual(bash(f'bash -c "echo \\"hi\\" && gh pr merge 5 --squash --match-head-commit {SHA}"').returncode, 0)
        self.assertEqual(bash("cat <<EOF > notes.md\nnext: gh pr merge 5 --squash\nEOF").returncode, 0)
        self.assertEqual(bash("cat > notes.md <<'EOF'\ngh pr merge 5\nEOF").returncode, 0)
        self.assertEqual(bash("bash <<EOF\ngh pr merge 5 --squash\nEOF").returncode, 2)
        self.assertEqual(bash("cat <<EOF | bash\ngh pr merge 5 --squash\nEOF").returncode, 2)
        for cmd in [
            "bash -s <<EOF\ngh pr merge 5 --squash\nEOF",
            "node -e \"require('child_process').execSync('gh pr merge 5 --squash')\"",
            "python -c \"import os; os.system('gh pr merge 5')\"",
            "xargs -I{} gh pr merge {}",
            "cmd /c gh pr merge 5",
            "ruby -e 'system(\"gh pr merge 5\")'",
            "echo $(gh pr merge 5)",
            "git commit -m \"$(gh pr merge 5)\"",
        ]:
            self.assertEqual(bash(cmd).returncode, 2, cmd)
        for cmd in [
            'git commit -m "fix: gh pr merge race"',
            "printf '%s' \"gh pr merge 5\"",
            "gh pr comment 5 --body 'run gh pr merge 5 after review'",
            "cat > notes.md <<EOF\ngh pr merge 5\nEOF",
        ]:
            self.assertEqual(bash(cmd).returncode, 0, cmd)
        self.assertEqual(bash('echo "$(gh pr merge 5)"').returncode, 2)

    def test_merge_gate_blocks_env_var_paths_to_verdicts(self):
        cmd = f'echo x > "$CLAUDE_PLUGIN_DATA/verdicts/{SHA}.json"'
        self.assertEqual(self.run_hook("merge-gate.js", {"tool_name": "Bash", "tool_input": {"command": cmd}}).returncode, 2)

    def test_merge_gate_blocks_self_certified_verdicts(self):
        def bash(cmd):
            return self.run_hook("merge-gate.js", {"tool_name": "Bash", "tool_input": {"command": cmd}})

        forged = '{"agent_type":"cstack:verifier","agent_id":"x","last_assistant_message":"Head: %s\\nVERDICT: PASS"}' % SHA
        for cmd in [
            f"printf '%s' '{forged}' | node hooks/verdict-record.js",
            f'node "$CLAUDE_PLUGIN_ROOT/hooks/verdict-record.js" < report.json',
            "node -e \"require('fs').writeFileSync(process.env.CLAUDE_PLUGIN_DATA+'/verdicts/x.json','{}')\"",
            "python -c \"import os; open(os.environ['PLUGIN_DATA']+'/verdicts/x.json','w')\"",
        ]:
            self.assertEqual(bash(cmd).returncode, 2, cmd)
        self.assertEqual(bash("git log --oneline -5 && ls verdicts").returncode, 0)

    def test_merge_gate_allows_commands_that_only_name_the_verdict_hook(self):
        def bash(cmd):
            return self.run_hook("merge-gate.js", {"tool_name": "Bash", "tool_input": {"command": cmd}})

        self.assertEqual(bash("cd plugins/cstack && grep -n VERDICT hooks/verdict-record.js").returncode, 0)
        self.assertEqual(bash("cat > /tmp/issue.md <<'EOF'\nThe hook verdict-record.js rejects it\nEOF").returncode, 0)
        self.assertEqual(bash("git clone https://example.com/cstack && ls verdicts").returncode, 0)

    def test_disable_switches(self):
        self.assertEqual(self.merge().returncode, 2)
        self.assertEqual(self.run_hook("merge-gate.js", {"tool_name": "Bash", "tool_input": {"command": "gh pr merge 5"}}, CSTACK_HOOKS="off").returncode, 0)
        self.assertEqual(self.run_hook("merge-gate.js", {"tool_name": "Bash", "tool_input": {"command": "gh pr merge 5"}}, CSTACK_HOOKS_DISABLE="merge-gate").returncode, 0)

    def test_model_skill_on_model_switch(self):
        text = self.context(self.run_hook("model-skill.js", {"hook_event_name": "PostModelSwitch", "to_model": "claude-haiku-5-5"}))
        self.assertIn("if-u-are-haiku-5-5", text)

    def test_model_skill_injects_only_the_rules(self):
        text = self.context(self.run_hook("model-skill.js", {"hook_event_name": "SessionStart", "model": "claude-opus-5-5"}))
        self.assertIn("# If you are Claude Opus 5.5", text)
        self.assertIn("Your frontend defaults look alike", text)
        for section in ("## Not for", "## Done when"):
            self.assertNotIn(section, text)

    def test_hooks_json_references_existing_scripts(self):
        config = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))
        for groups in config["hooks"].values():
            for group in groups:
                for hook in group["hooks"]:
                    script = hook["command"].split("/hooks/")[1].rstrip('"')
                    self.assertTrue((HOOKS / script).is_file(), script)


if __name__ == "__main__":
    unittest.main()
