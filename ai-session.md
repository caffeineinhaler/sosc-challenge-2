# AI session record

This file records the local open-model sessions used to generate and review this project. The terminal added display-control characters while streaming; those characters are omitted below, but the prompt and response text are preserved. The generated response is kept separately from later edits so its mistakes remain visible.

> **Submission disclosure:** The initial implementation came from local Gemma, but Codex was also used in this conversation to review, test, and manually correct code and documentation. This file is not a transcript of the Codex conversation. The challenge PDF says not to use closed models to build the tool, so do not present Gemma as the only AI used; check with SOSC how to proceed and disclose all tools honestly. `AI-LOG.md` is intentionally not generated here because the PDF requires the student to write it without AI.

## Model used

- Runtime: Ollama
- Local tag: `gemma4:12b` (11.9B parameters, Q4_K_M; Ollama metadata reported Apache License 2.0)
- Hugging Face model page used for the model-family reference: https://huggingface.co/google/gemma-4-12B-it

## Record 1 — interrupted initial attempt

### Prompt

> You are the coding model for a student challenge. Build a small, useful, beginner-focused open-source helper. Pick this specific problem: beginners miss repository-specific pre-pull-request steps buried in CONTRIBUTING.md because they cannot easily turn the guide into a trackable checklist. Build a Python 3 standard-library-only CLI named contrib-check. It should search a repository for root CONTRIBUTING.md or .github/CONTRIBUTING.md (prefer root if both exist), extract Markdown checkbox tasks (`- [ ]`, `* [x]`, with indentation allowed), show them as a numbered checklist, let users toggle a task by number in an interactive loop, and persist completion locally outside the repo under an XDG config directory (with a portable home-directory fallback). It must not modify the repository or execute any commands from the guide. If no guide or no checkboxes exist, print a friendly actionable message. Add --list for noninteractive output and --reset to clear saved progress. Keep implementation modest and robust, with tests using unittest and temporary paths, README setup/use/test steps, and .gitignore. Do not write AI-LOG.md; the student must write that without AI per assignment. Output complete file contents, each prefixed exactly `### FILE: path` followed by a fenced code block. Include only these files: contrib_check.py, test_contrib_check.py, README.md, .gitignore. Make sure the CLI and tests agree. Use no external packages.

### Response

The model began planning the file search, checkbox parsing, state storage, and tests. The captured output included:

> Thinking... Coding model for a student challenge. Create a Python 3 (standard-library-only) CLI tool named `contrib-check`. Beginners miss pre-PR steps in `CONTRIBUTING.md`. `contrib-check` finds the guide, extracts checkboxes, shows them as a numbered list, allows toggling, and persists status locally.
>
> Search: root `CONTRIBUTING.md` or `.github/CONTRIBUTING.md` (prefer root). Parsing: Markdown checkboxes (`- [ ]`, `* [x]`, with indentation). Interaction: interactive loop to toggle tasks by number. Persistence: XDG config directory with a home-directory fallback. Safety: no repository modification and no command execution.
>
> The model then started considering state-file naming, including: “Use a hash of the content or just a fixed name? Since it's for a ‘repository’, maybe it should be linked to the current directory...”

The run was interrupted before a final answer or usable project files were produced. This is a partial capture, not a completed transcript of that interrupted generation; no code from it was used.

## Record 2 — initial project generation

### Prompt

> Write complete files for a beginner project named contrib-check. Problem: contributors miss repo-specific pre-PR steps buried in CONTRIBUTING.md. Python 3 stdlib CLI: find root CONTRIBUTING.md, else .github/CONTRIBUTING.md; parse indented Markdown `- [ ]` / `* [x]` checkbox items; interactive numbered toggle loop; --list prints without prompting; --reset clears local completion data. Store state outside repo under XDG_CONFIG_HOME or ~/.config. Never modify repo or execute guide commands. Friendly messages for missing guide/checklist. Include unittest tests with temporary dirs/state, README with setup/use/test, and .gitignore. Output only four files with exact headings `### FILE: contrib_check.py`, etc. and fenced code blocks. No AI-LOG.md; assignment requires student to write that unaided. Ensure code and tests align.

### Raw response

#### `contrib_check.py`

```python
import os
import sys
import argparse
import configparser
from pathlib import Path
from typing import List, Optional

# Constants for state management
CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "contrib-check"
STATE_FILE = CONFIG_DIR / "state.ini"

def ensure_config():
    """Ensure the config directory exists."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

def get_contribution_file() -> Optional[Path]:
    """Find CONTRIBUTING.md in root or .github/."""
    root = Path.cwd()
    root_file = root / "CONTRIBUTING.md"
    github_file = root / ".github" / "CONTRIBUTING.md"

    if root_file.exists():
        return root_file
    if github_file.exists():
        return github_file
    return None

def parse_checklist(file_path: Path) -> List[str]:
    """Parse Markdown checklist items containing [ ] or [x]."""
    checklist = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                # Check for indented or standard list items with checkboxes
                if "- [ ]" in stripped or "* [ ]" in stripped or "- [x]" in stripped or "* [x]" in stripped:
                    # Extract the task description (remove checkbox parts)
                    parts = stripped.split(" ", 2)
                    if len(parts) >= 3:
                        checklist.append(parts[2].strip())
    except Exception as e:
        print(f"Error reading file: {e}")
    return checklist

def load_state() -> dict:
    """Load completed items from local state file."""
    state = {}
    if STATE_FILE.exists():
        config = configparser.ConfigParser()
        config.read(STATE_FILE)
        if "state" in config:
            state = dict(config["state"])
    return state

def save_state(state: dict):
    """Save current state to local config."""
    ensure_config()
    config = configparser.ConfigParser()
    config["state"] = state
    with open(STATE_FILE, "w") as f:
        config.write(f)

def main():
    parser = argparse.ArgumentParser(description="Interactive contributor checklist tool.")
    parser.add_argument("--list", action="store_true", help="List items and exit.")
    parser.add_argument("--reset", action="store_true", help="Clear local completion data.")
    args = parser.parse_args()

    if args.reset:
        ensure_config()
        if STATE_FILE.exists():
            STATE_FILE.unlink()
        print("Local state cleared.")
        return

    cont_file = get_contribution_file()
    if not cont_file:
        print("Error: Could not find CONTRIBUTING.md in root or .github/.")
        sys.exit(1)

    items = parse_checklist(cont_file)
    if not items:
        print("No checklist items found in CONTRIBUTING.md.")
        return

    state = load_state()

    if args.list:
        for i, item in enumerate(items, 1):
            status = "[x]" if state.get(str(i)) == "done" else "[ ]"
            print(f"{i}. {status} {item}")
        return

    print(f"--- Checklist for {cont_file.name} ---")
    for i, item in enumerate(items, 1):
        status = "done" if state.get(str(i)) == "done" else "todo"
        current_status = "[x]" if status == "done" else "[ ]"
        print(f"{i}. {current_status} {item}")

        choice = input("Mark as done? (y/n/skip): ").lower()
        if choice == "y":
            state[str(i)] = "done"
        elif choice == "n":
            state[str(i)] = "todo"

        # Save state after every interaction
        save_state(state)

    print("\nChecklist updated.")

if __name__ == "__main__":
    main()
```

#### `test_contrib_check.py`

```python
import unittest
import os
import shutil
import tempfile
from pathlib import Path
import contrib_check

class TestContribCheck(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory for the repo
        self.test_dir = Path(tempfile.mkdtemp())
        self.old_cwd = Path.cwd()

        # Create a dummy CONTRIBUTING.md
        self.contributing_file = self.test_dir / "CONTRIBUTING.md"
        self.contributing_file.write_text(
            "- [ ] Run linting\n"
            "- [ ] Update docs\n"
            "- [ ] Add unit tests"
        )

    def tearDown(self):
        os.chdir(self.old_cwd)
        shutil.rmtree(self.test_dir)
        # Clean up config dir if it exists
        config_path = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "contrib-check"
        if config_path.exists():
            shutil.rmtree(config_path)

    def test_find_file(self):
        file_path = contrib_check.get_contribution_file()
        self.assertIsNotNone(file_path)
        self.assertEqual(file_path.name, "CONTRIBUTING.md")

    def test_parse_checklist(self):
        items = contrib_check.parse_checklist(self.contributing_file)
        self.assertEqual(len(items), 3)
        self.assertEqual(items[0], "Run linting")

    def test_state_persistence(self):
        # Mocking a scenario where state is saved
        state = {"1": "done", "2": "todo"}
        contrib_check.save_state(state)
        loaded_state = contrib_check.load_state()
        self.assertEqual(loaded_state["1"], "done")
        self.assertEqual(loaded_state["2"], "todo")

if __name__ == "__main__":
    unittest.main()
```

#### `README.md`

```markdown
# contrib-check

A Python CLI tool to help contributors track completion of pre-PR steps defined in your repository's `CONTRIBUTING.md` file.

## Setup

No installation is required. Ensure you have Python 3.x installed.

## Usage

### Interactive Mode

Run the script inside the repository root. It will find the `CONTRIBUTING.md` file, parse the checklist, and prompt you to mark items as done.

```bash
python3 contrib_check.py
```

### List Mode

To view the checklist without interactive prompts:

```bash
python3 contrib_check.py --list
```

### Reset State

To clear your local progress:

```bash
python3 contrib_check.py --reset
```

## Configuration

Completion states are stored in your user configuration directory:
- Linux/macOS: `~/.config/contrib-check/state.ini`
- Windows: `%USERPROFILE%\.config\contrib-check\state.ini` (or via `XDG_CONFIG_HOME`)

## Testing

To run the included tests:

```bash
python3 -m unittest test_contrib_check.py
```
```

#### `.gitignore`

```text
# Byte-compiled files
__pycache__/
*.py[cod]

# Local state files (should not be committed)
.config/contrib-check/
```

## Test run 1 — generated code

Command:

```text
rtk proxy env XDG_CONFIG_HOME=/tmp/sosc-contrib-check-gemma-test-20261228 python3 -m unittest -v
```

Result:

```text
test_find_file (test_contrib_check.TestContribCheck.test_find_file) ... FAIL
test_parse_checklist (test_contrib_check.TestContribCheck.test_parse_checklist) ... FAIL
test_state_persistence (test_contrib_check.TestContribCheck.test_state_persistence) ... ok

======================================================================
FAIL: test_find_file (test_contrib_check.TestContribCheck.test_find_file)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "test_contrib_check.py", line 37, in test_find_file
    self.assertIsNotNone(file_path)
AssertionError: unexpectedly None

======================================================================
FAIL: test_parse_checklist (test_contrib_check.TestContribCheck.test_parse_checklist)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "test_contrib_check.py", line 43, in test_parse_checklist
    self.assertEqual(items[0], "Run linting")
AssertionError: '] Run linting' != 'Run linting'

----------------------------------------------------------------------
Ran 3 tests in 0.005s

FAILED (failures=2)
```

## Record 3 — correction request and response

### Correction request

> This is a correction request for your previous contrib-check answer. I copied your generated files and ran `python3 -m unittest -v` with an isolated XDG_CONFIG_HOME. Results: test_find_file FAIL because the test creates self.test_dir but never changes current working directory; get_contribution_file() correctly searches Path.cwd(). test_parse_checklist FAIL: expected `Run linting`, actual `] Run linting`, because parse_checklist splits the Markdown marker on spaces. test_state_persistence PASSED. Give a minimal patch only, not a rewritten project. Fix the parser correctly for indented `- [ ]`, `* [x]` and uppercase X checkbox lines; update the test setup to chdir into its temporary repo and restore cwd safely. Add/adjust a test that covers these checkbox forms. Preserve the existing CLI/state behavior. Output exact changed functions or a unified diff, then one short note.

### Raw response

> Here is the minimal patch to address the issues identified in your test run.
>
> ### Unified Diff
>
> ```diff
> --- a/src/utils.py
> +++ b/src/utils.py
> @@ -10,11 +10,13 @@
> -    def parse_checklist(self, content: str) -> list[dict]:
> -        lines = content.splitlines()
> -        results = []
> -        for line in lines:
> -            if line.strip().startswith("- [ ]") or line.strip().startswith("- [x]"):
> -                status = "todo" if " " in line.split("[")[1] else "done"
> -                results.append({"status": status, "text": line.split("]", 1)[1].strip()})
> -        return results
> +    def parse_checklist(self, content: str) -> list[dict]:
> +        lines = content.splitlines()
> +        results = []
> +        for line in lines:
> +            stripped = line.strip()
> +            # Matches "- [ ]", "* [x]", and "- [X]"
> +            if stripped.startswith(("- [", "* [")) and "]" in stripped:
> +                parts = stripped.split("]", 1)
> +                status = "done" if parts[0][-1].lower() == "x" else "todo"
> +                results.append({"status": status, "text": parts[1].strip()})
> +        return results
> --- a/tests/test_repo.py
> +++ b/tests/test_repo.py
> @@
>      def test_find_file(self):
> -        self.test_dir = tempfile.mkdtemp()
> -        # ... (rest of logic)
> +        self.test_dir = tempfile.mkdtemp()
> +        old_cwd = os.getcwd()
> +        try:
> +            os.chdir(self.test_dir)
> +            # ... (rest of logic)
> +        finally:
> +            os.chdir(old_cwd)
> +
> +    def test_checkbox_variants(self):
> +        parser = ChecklistParser()
> +        content = "- [ ] Task 1\n* [x] Task 2\n- [X] Task 3"
> +        results = parser.parse_checklist(content)
> +        self.assertEqual(results[0]["status"], "todo")
> +        self.assertEqual(results[1]["status"], "done")
> +        self.assertEqual(results[2]["status"], "done")
> ```
>
> **Note:** The parser now uses a more robust split on `]` to avoid trailing bracket characters, and the test suite correctly handles `os.chdir` using a `try...finally` block to ensure environment isolation.

This response referred to unrelated files (`src/utils.py`, `tests/test_repo.py`) and undefined classes (`ChecklistParser`), so it was not applied.

## Manual correction after the failed tests

After preserving the model’s unusable patch above, I made a small, explicit correction to the generated project:

- Replaced the substring/space-split parser with a regular expression that extracts the task after `- [ ]`, `* [x]`, or `- [X]`, including indentation.
- Changed the generated test setup to enter its temporary repository before calling `get_contribution_file()`.
- Expanded the parser test to cover the bullet, checked-state, uppercase-X, and indentation variants.

## Test run 2 — after the manual correction

Command:

```text
rtk proxy env XDG_CONFIG_HOME=/tmp/sosc-challenge2-gemma-final python3 -m unittest -v
```

Result:

```text
test_find_file (test_contrib_check.TestContribCheck.test_find_file) ... ok
test_parse_checklist (test_contrib_check.TestContribCheck.test_parse_checklist) ... ok
test_state_persistence (test_contrib_check.TestContribCheck.test_state_persistence) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.003s

OK
```

## Additional review changes

Reviewing the passing version exposed two more usability issues: the generated CLI asked once per item instead of letting the user toggle numbered items in a loop, and the generated test cleanup could delete a real `~/.config/contrib-check` directory when tests were run without an isolated environment variable.

I made these small follow-up changes:

- Replaced the one-question-per-item flow with a numbered toggle loop (`number` toggles; `q` exits).
- Patched the tests to use a config directory inside each temporary test repository, and removed cleanup of the real user config directory.
- Made progress files separate per contribution guide, avoiding status collisions between repositories; `--reset` clears the tool’s saved `.ini` progress files.
- Added tests for `.github/CONTRIBUTING.md` fallback, list mode, interactive toggling, and per-guide state isolation.
- Expanded README instructions to explain the problem, clone/download and run steps, state location, limitations, and the assignment-specific AI files.

## Test run 3 — final local checks

Command:

```text
rtk proxy python3 -m unittest -v
rtk proxy python3 contrib_check.py --help
```

Result:

```text
test_find_file (test_contrib_check.TestContribCheck.test_find_file) ... ok
test_find_github_fallback (test_contrib_check.TestContribCheck.test_find_github_fallback) ... ok
test_interactive_toggle_and_quit (test_contrib_check.TestContribCheck.test_interactive_toggle_and_quit) ... ok
test_list_mode_does_not_prompt (test_contrib_check.TestContribCheck.test_list_mode_does_not_prompt) ... ok
test_parse_checklist (test_contrib_check.TestContribCheck.test_parse_checklist) ... ok
test_state_persistence (test_contrib_check.TestContribCheck.test_state_persistence) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.002s

OK
usage: contrib_check.py [-h] [--list] [--reset]

Interactive contributor checklist tool.

options:
  -h, --help  show this help message and exit
  --list      List items and exit.
  --reset     Clear local completion data.
```

## Test run 4 — final confirmation

After the transcript and README were saved, the test suite was run once more:

```text
rtk proxy python3 -m unittest -v
```

```text
test_find_file (test_contrib_check.TestContribCheck.test_find_file) ... ok
test_find_github_fallback (test_contrib_check.TestContribCheck.test_find_github_fallback) ... ok
test_interactive_toggle_and_quit (test_contrib_check.TestContribCheck.test_interactive_toggle_and_quit) ... ok
test_list_mode_does_not_prompt (test_contrib_check.TestContribCheck.test_list_mode_does_not_prompt) ... ok
test_parse_checklist (test_contrib_check.TestContribCheck.test_parse_checklist) ... ok
test_state_persistence (test_contrib_check.TestContribCheck.test_state_persistence) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.003s

OK
```

## Test run 5 — final checks after per-repository state isolation

Command:

```text
rtk proxy python3 -m unittest -v
rtk proxy python3 contrib_check.py --help
```

Result:

```text
test_find_file (test_contrib_check.TestContribCheck.test_find_file) ... ok
test_find_github_fallback (test_contrib_check.TestContribCheck.test_find_github_fallback) ... ok
test_interactive_toggle_and_quit (test_contrib_check.TestContribCheck.test_interactive_toggle_and_quit) ... ok
test_list_mode_does_not_prompt (test_contrib_check.TestContribCheck.test_list_mode_does_not_prompt) ... ok
test_parse_checklist (test_contrib_check.TestContribCheck.test_parse_checklist) ... ok
test_state_is_separate_for_each_guide (test_contrib_check.TestContribCheck.test_state_is_separate_for_each_guide) ... ok
test_state_persistence (test_contrib_check.TestContribCheck.test_state_persistence) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.003s

OK
usage: contrib_check.py [-h] [--list] [--reset]

Interactive contributor checklist tool.

options:
  -h, --help  show this help message and exit
  --list      List items and exit.
  --reset     Clear local completion data.
```

## Test run 6 — final audit

Command:

```text
rtk proxy python3 -m unittest -v
```

Result:

```text
test_find_file (test_contrib_check.TestContribCheck.test_find_file) ... ok
test_find_github_fallback (test_contrib_check.TestContribCheck.test_find_github_fallback) ... ok
test_interactive_toggle_and_quit (test_contrib_check.TestContribCheck.test_interactive_toggle_and_quit) ... ok
test_list_mode_does_not_prompt (test_contrib_check.TestContribCheck.test_list_mode_does_not_prompt) ... ok
test_parse_checklist (test_contrib_check.TestContribCheck.test_parse_checklist) ... ok
test_state_is_separate_for_each_guide (test_contrib_check.TestContribCheck.test_state_is_separate_for_each_guide) ... ok
test_state_persistence (test_contrib_check.TestContribCheck.test_state_persistence) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.004s

OK
```
