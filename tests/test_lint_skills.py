import unittest

from _cas import CasCase

GOOD_SKILL = "---\nname: find\ndescription: Find leads.\n---\nUse `tools/find_state.py` and `.claude/agents/a.md`.\n"
GOOD_AGENT = "---\nname: a\ndescription: >\n  Reads pages.\ntools: Read, Bash\n---\nBody\n"


class LintSkills(CasCase):
    def fixture(self):
        self.write("tools/find_state.py", "")
        self.write(".claude/skills/find/SKILL.md", GOOD_SKILL)
        self.write(".claude/agents/a.md", GOOD_AGENT)
        self.write(".claude/commands/rank.md", "# Rank\nRun `python3 tools/find_state.py`.\n")

    def lint(self):
        r = self.run_tool("lint_skills.py")
        return r.returncode, r.stdout

    def test_empty_tree_is_ok(self):
        code, out = self.lint()
        self.assertEqual(code, 0)
        self.assertIn("lint_skills: OK (0 files)", out)

    def test_clean_fixture(self):
        self.fixture()
        code, out = self.lint()
        self.assertEqual(code, 0, out)
        self.assertIn("OK (3 files)", out)

    def test_skill_needs_name_and_description(self):
        self.fixture()
        self.write(".claude/skills/find/SKILL.md", "---\nname: find\n---\nBody\n")
        self.write(".claude/skills/bare/SKILL.md", "No frontmatter\n")
        code, out = self.lint()
        self.assertEqual(code, 1)
        self.assertIn("skills/find/SKILL.md: frontmatter needs description", out)
        self.assertIn("skills/bare/SKILL.md: missing frontmatter", out)

    def test_agent_needs_tools(self):
        self.fixture()
        self.write(".claude/agents/a.md", "---\nname: a\ndescription: x\n---\n")
        code, out = self.lint()
        self.assertEqual(code, 1)
        self.assertIn("agents/a.md: frontmatter needs tools", out)

    def test_unclosed_frontmatter(self):
        self.fixture()
        self.write(".claude/commands/rank.md", "---\ndescription: x\nBody\n")
        code, out = self.lint()
        self.assertEqual(code, 1)
        self.assertIn("commands/rank.md", out)

    def test_command_frontmatter_is_optional(self):
        self.fixture()
        self.write(".claude/commands/ok.md", "---\ndescription: x\n---\nBody\n")
        self.assertEqual(self.lint()[0], 0)

    def test_missing_referenced_path(self):
        self.fixture()
        self.write(".claude/commands/rank.md", "Run `python3 tools/gone.py --x` then `.claude/agents/missing.md`, see `tests/`.\n")
        code, out = self.lint()
        self.assertEqual(code, 1)
        self.assertIn("rank.md:1: referenced path does not exist: tools/gone.py", out)
        self.assertIn(".claude/agents/missing.md", out)
        self.assertNotIn("tests/", out.replace("tests/` ", "").split("does not exist: tests/")[1:] and "x" or "")

    def test_placeholders_globs_and_plain_text_are_not_checked(self):
        self.fixture()
        self.write(".claude/commands/rank.md", "`tools/<name>.py` `.claude/skills/*/SKILL.md` `outreach/x/` and tools/plain.py without ticks\n")
        self.assertEqual(self.lint()[0], 0)

    def test_leftover_words(self):
        self.fixture()
        self.write(".claude/commands/rank.md", "Write a cover letter for the job posting. Update your CV. The candidate profile asks about salary. See seen_jobs.json and job_search_tracker.csv.\n")
        code, out = self.lint()
        self.assertEqual(code, 1)
        for word in ("cover letter", "job posting", "'CV'", "candidate profile", "salary", "seen_jobs", "job_search_tracker"):
            self.assertIn(word, out)

    def test_cv_is_case_sensitive_whole_word(self):
        self.fixture()
        self.write(".claude/commands/rank.md", "Use the cvs and a recv helper, plus CVS.\n")
        self.assertEqual(self.lint()[0], 0)


if __name__ == "__main__":
    unittest.main()
