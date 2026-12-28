import io
import unittest
import os
import shutil
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import contrib_check


class TestContribCheck(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory for the repo
        self.test_dir = Path(tempfile.mkdtemp())
        self.old_cwd = Path.cwd()
        self.config_dir = self.test_dir / "config" / "contrib-check"
        self.config_patcher = patch.multiple(
            contrib_check,
            CONFIG_DIR=self.config_dir,
            STATE_FILE=self.config_dir / "state.ini",
        )
        self.config_patcher.start()
        self.addCleanup(self.config_patcher.stop)

        # Create a dummy CONTRIBUTING.md
        self.contributing_file = self.test_dir / "CONTRIBUTING.md"
        self.contributing_file.write_text(
            "- [ ] Run linting\n"
            "* [x] Update docs\n"
            "  - [X] Add unit tests\n",
            encoding="utf-8",
        )
        os.chdir(self.test_dir)

    def tearDown(self):
        os.chdir(self.old_cwd)
        shutil.rmtree(self.test_dir)

    def test_find_file(self):
        file_path = contrib_check.get_contribution_file()
        self.assertIsNotNone(file_path)
        self.assertEqual(file_path.name, "CONTRIBUTING.md")

    def test_find_github_fallback(self):
        self.contributing_file.unlink()
        github_file = self.test_dir / ".github" / "CONTRIBUTING.md"
        github_file.parent.mkdir()
        github_file.write_text("- [ ] Run tests\n", encoding="utf-8")

        self.assertEqual(contrib_check.get_contribution_file(), github_file)

    def test_parse_checklist(self):
        items = contrib_check.parse_checklist(self.contributing_file)
        self.assertEqual(len(items), 3)
        self.assertEqual(items[0], "Run linting")
        self.assertEqual(items[1], "Update docs")
        self.assertEqual(items[2], "Add unit tests")

    def test_list_mode_does_not_prompt(self):
        output = io.StringIO()
        with patch("sys.argv", ["contrib_check.py", "--list"]):
            with patch("builtins.input", side_effect=AssertionError("prompted")):
                with redirect_stdout(output):
                    contrib_check.main()

        self.assertIn("1. [ ] Run linting", output.getvalue())
        self.assertIn("3. [ ] Add unit tests", output.getvalue())

    def test_state_persistence(self):
        # Mocking a scenario where state is saved
        state = {"1": "done", "2": "todo"}
        contrib_check.save_state(state)
        loaded_state = contrib_check.load_state()
        self.assertEqual(loaded_state["1"], "done")
        self.assertEqual(loaded_state["2"], "todo")

    def test_state_is_separate_for_each_guide(self):
        other_repo = self.test_dir / "other-repo"
        other_repo.mkdir()
        other_guide = other_repo / "CONTRIBUTING.md"
        other_guide.write_text("- [ ] Run checks\n", encoding="utf-8")

        first_state_file = contrib_check.state_file_for(self.contributing_file)
        second_state_file = contrib_check.state_file_for(other_guide)
        contrib_check.save_state({"1": "done"}, first_state_file)
        contrib_check.save_state({"1": "todo"}, second_state_file)

        self.assertNotEqual(first_state_file, second_state_file)
        self.assertEqual(contrib_check.load_state(first_state_file)["1"], "done")
        self.assertEqual(contrib_check.load_state(second_state_file)["1"], "todo")

    def test_interactive_toggle_and_quit(self):
        answers = iter(["2", "2", "q"])
        output = io.StringIO()
        with patch("builtins.input", side_effect=lambda _: next(answers)):
            with redirect_stdout(output):
                contrib_check.run_interactive(
                    ["Run linting", "Update docs"], {"1": "done"}
                )

        state = contrib_check.load_state()
        self.assertEqual(state["1"], "done")
        self.assertEqual(state["2"], "todo")
        self.assertIn("Checklist updated.", output.getvalue())


if __name__ == "__main__":
    unittest.main()
