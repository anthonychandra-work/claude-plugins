"""Exercise the real installer with an isolated user profile (Python 3.11+)."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest

INSTALLER = Path(__file__).resolve().with_name("install.py")
PLUGIN = INSTALLER.parent.parent / "plugins/mission-loop"


class InstallTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "test user"
        self.skills = self.home / ".agents/skills"
        self.codex = self.home / "custom codex"
        self.agents = self.codex / "agents"

    def run_cli(self, action, success=True):
        result = subprocess.run(
            [sys.executable, INSTALLER, action], text=True, capture_output=True,
            env=dict(os.environ, HOME=str(self.home), CODEX_HOME=str(self.codex)),
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result

    def test_skills_and_roles(self):
        self.run_cli("install")
        for command in ("setup", "intent", "start", "status"):
            skill = self.skills / ("mission-loop-" + command)
            body = (skill / "SKILL.md").read_text()
            self.assertIn("name: " + skill.name + "\n", body)
            self.assertNotIn("/mission-loop:", body)
            self.assertNotIn("$ARGUMENTS", body)
            for filename in ("AGENTS.md", "AGENTS.override.md", "CLAUDE.md"):
                self.assertIn(f"`{filename}`", body)
            if command == "setup":
                self.assertIn("`CLAUDE.local.md`", body)
                self.assertIn("`AGENTS.local.md`", body)
            policy = skill / "agents/openai.yaml"
            self.assertEqual(policy.exists(), command == "start")
            if policy.exists():
                self.assertIn("allow_implicit_invocation: false", policy.read_text())
        for path in ("intent/intent-template.md", "start/references/file-shapes.md"):
            self.assertEqual((PLUGIN / "skills" / path).read_bytes(),
                             (self.skills / ("mission-loop-" + path)).read_bytes())
        for role in ("reader", "planner", "executor", "validator"):
            name = "mission-loop-" + role
            skill = self.skills / ("mission-loop-intent" if role == "reader" else "mission-loop-start")
            agent = tomllib.loads((self.agents / (name + ".toml")).read_text())
            self.assertEqual(agent["name"], name)
            self.assertIn(f"`{name}`", (skill / "SKILL.md").read_text())
            prompt = agent["developer_instructions"]
            self.assertEqual(prompt, (skill / "references" / (role + ".md")).read_text())
            self.assertIn((PLUGIN / "agents" / (role + ".md")).read_text().split("\n---\n")[1].strip(), prompt)

    def test_reinstall_and_remove(self):
        self.run_cli("install")
        other = self.skills / "mission-loop-start" / "my-notes.md"
        other.write_text("keep")
        self.run_cli("install")
        self.run_cli("check")
        self.run_cli("uninstall")
        self.assertEqual(other.read_text(), "keep")
        self.assertFalse(list(self.skills.glob("*/SKILL.md")))
        self.assertFalse(list(self.agents.glob("*.toml")))
        self.assertFalse((self.codex / "mission-loop.json").exists())

    def test_existing_agent_aborts_before_writes(self):
        self.agents.mkdir(parents=True)
        existing = self.agents / "mission-loop-validator.toml"
        existing.write_text("custom")
        self.run_cli("install", False)
        self.assertFalse(self.skills.exists())
        self.assertEqual(existing.read_text(), "custom")

    def test_preserve_local_edits(self):
        self.run_cli("install")
        edited = self.skills / "mission-loop-setup/SKILL.md"
        edited.write_text("my version")
        for action in ("check", "install", "uninstall"):
            self.run_cli(action, False)
            self.assertEqual(edited.read_text(), "my version")
        self.assertTrue((self.agents / "mission-loop-reader.toml").exists())

    def test_linked_skill_is_protected(self):
        self.skills.mkdir(parents=True)
        linked = self.skills / "mission-loop-intent"
        linked.symlink_to(self.home, target_is_directory=True)
        self.run_cli("install", False)
        self.assertFalse((self.home / "SKILL.md").exists())


if __name__ == "__main__":
    unittest.main()
