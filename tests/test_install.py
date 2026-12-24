import contextlib
import io
import re
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import install  # noqa: E402


def run(*args):
    with contextlib.redirect_stdout(io.StringIO()):
        return install.main(list(args))


class InstallTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "home"
        self.out = Path(tmp.name) / "build"

    def run_install(self, *args):
        return run("--home", str(self.home), "--build", str(self.out), *args)

    def test_installs_for_the_three_tools_and_is_idempotent(self):
        self.assertEqual(self.run_install(), 0)
        self.assertEqual(self.run_install(), 0)
        for path in (".agents/skills/radagast/SKILL.md", ".claude/skills/radagast/SKILL.md",
                     ".claude/agents/radagast.md", ".gemini/config/agents/radagast.md",
                     ".codex/agents/radagast.toml"):
            self.assertTrue((self.home / path).is_file(), path)

    def test_codex_agent_has_the_required_fields(self):
        self.run_install()
        data = tomllib.loads((self.home / ".codex/agents/radagast.toml").read_text())
        self.assertEqual(data["name"], "radagast")
        self.assertTrue(data["description"])
        self.assertIn("QUEST_PROGRESS.md", data["developer_instructions"])

    def test_skill_is_self_contained(self):
        self.run_install()
        text = (self.home / ".agents/skills/radagast/SKILL.md").read_text()
        self.assertNotIn("../", text)
        self.assertNotIn("blackchii", text)
        self.assertIn("## Working rules", text)

    def test_every_agent_is_installed_for_every_tool(self):
        self.run_install()
        for agent in install.AGENTS:
            name = install.skill_name(agent)
            for path in (f".agents/skills/{name}/SKILL.md", f".claude/skills/{name}/SKILL.md",
                         f".claude/agents/{name}.md", f".gemini/config/agents/{name}.md"):
                self.assertTrue((self.home / path).is_file(), path)
            data = tomllib.loads((self.home / f".codex/agents/{name}.toml").read_text())
            self.assertEqual(data["name"], name)
            self.assertTrue(data["description"] and data["developer_instructions"], name)

    def test_skills_are_portable_and_their_files_exist(self):
        self.run_install()
        skills = list((self.home / ".agents/skills").iterdir())
        self.assertEqual(len(skills), 11)
        for skill in skills:
            text = (skill / "SKILL.md").read_text()
            self.assertTrue(text.startswith(f"---\nname: {skill.name}\n"), skill.name)
            for forbidden in ("blackchii", "/home/andre/.", "../../", "GANDALF_COUNCIL"):
                self.assertNotIn(forbidden, text, skill.name)
            for ref in re.findall(r"`(references/[\w.-]+)`", text):
                self.assertTrue((skill / ref).is_file(), f"{skill.name}: {ref}")

    def test_agents_stay_small(self):
        self.run_install()
        for skill in (self.home / ".agents/skills").iterdir():
            _, description, _ = install.split_frontmatter((skill / "SKILL.md").read_text().strip())
            self.assertLess(len(description), 200, skill.name)
            self.assertLess(len((skill / "SKILL.md").read_text()), 4500, skill.name)

    def test_obsolete_links_are_removed_but_foreign_ones_stay(self):
        self.run_install()
        root = self.home / ".claude/skills"
        (root / "old").symlink_to(self.out / "skills/old")
        (root / "mine").symlink_to(self.home)
        self.run_install()
        self.assertFalse((root / "old").is_symlink())
        self.assertTrue((root / "mine").is_symlink())

    def test_never_overwrites_or_removes_foreign_files(self):
        mine = self.home / ".claude/agents/radagast.md"
        mine.parent.mkdir(parents=True)
        mine.write_text("mine")
        self.assertEqual(self.run_install(), 1)
        self.assertEqual(self.run_install("--uninstall"), 0)
        self.assertEqual(mine.read_text(), "mine")
        self.assertFalse((self.home / ".codex/agents/radagast.toml").is_symlink())


if __name__ == "__main__":
    unittest.main()
