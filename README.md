# contrib-check

## The problem

First-time contributors can miss repository-specific checks because required steps are mixed into a long `CONTRIBUTING.md` guide.

## What this tool does

`contrib-check` finds the root `CONTRIBUTING.md` (or `.github/CONTRIBUTING.md` if there is no root file), collects Markdown checkbox tasks, and presents them as a small numbered checklist. You can toggle tasks and keep your progress between runs.

The program only reads the contribution guide. It does not edit the target repository or run commands written in the guide. It needs Python 3 and has no third-party dependencies. It currently recognizes checkbox lines such as `- [ ] Run tests` and `* [x] Update docs`.

## AI Tools used

I used gemma4::12b model from ollama through the codex extension available in the vscode


## Download and run

1. Install Python 3 if it is not already installed. Check with `python3 --version` (on Windows, `py --version`).
2. Download this project:

   ```bash
   git clone https://github.com/caffeineinhaler/sosc-challenge-2.git
   ```

   Replace `caffeineinhaler` with the GitHub username that owns the repository if you are using a fork.
3. Open a terminal in the open-source project you want to contribute to. If you have not downloaded it yet, clone that project first:

   ```bash
   git clone <target-project-git-url>
   cd <target-project-folder>
   ```

4. Run the script from the target project’s root. Replace the example path with the location where you cloned this project:

   ```bash
   python3 /path/to/sosc-challenge-2/contrib_check.py
   ```

   On Windows, use `py` instead of `python3` if that is the command that starts Python.
5. At the prompt, enter an item number to toggle it between incomplete and complete. Enter `q` to quit.

## Other commands

Run from the target project’s root, using the same script path as above:

```bash
python3 /path/to/sosc-challenge-2/contrib_check.py --list
python3 /path/to/sosc-challenge-2/contrib_check.py --reset
```

`--list` displays the checklist without prompting. `--reset` clears all saved progress for this tool.

Progress is stored outside the target repository, under `$XDG_CONFIG_HOME/contrib-check/` when `XDG_CONFIG_HOME` is set, or `~/.config/contrib-check/` otherwise. Each contribution guide gets a separate local state file, so checklists from different repositories do not share completion status.

If the target repository has neither supported guide file, the tool explains what it could not find. If the guide has no Markdown checkboxes, it reports that no checklist items were found.

## Tests

From this project’s directory, run:

```bash
python3 -m unittest -v
```

## Challenge files

The AI session transcript is in [ai-session.md](ai-session.md). The assignment requires `AI-LOG.md` to be written by the student without AI, so add that file yourself before submitting.
