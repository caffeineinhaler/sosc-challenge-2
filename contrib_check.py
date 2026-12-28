import os
import sys
import argparse
import configparser
import hashlib
import re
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


def state_file_for(guide_file: Path) -> Path:
    """Return a separate local state file for each contribution guide."""
    guide_key = hashlib.sha256(str(guide_file.resolve()).encode("utf-8")).hexdigest()[:16]
    return CONFIG_DIR / f"{guide_key}.ini"


def parse_checklist(file_path: Path) -> List[str]:
    """Parse Markdown checklist items containing [ ] or [x]."""
    checklist = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                match = re.match(r"^\s*[-*]\s+\[([ xX])\]\s+(.+?)\s*$", line)
                if match:
                    checklist.append(match.group(2))
    except Exception as e:
        print(f"Error reading file: {e}")
    return checklist


def load_state(state_file: Optional[Path] = None) -> dict:
    """Load completed items from local state file."""
    state_file = state_file or STATE_FILE
    state = {}
    if state_file.exists():
        config = configparser.ConfigParser()
        config.read(state_file)
        if "state" in config:
            state = dict(config["state"])
    return state


def save_state(state: dict, state_file: Optional[Path] = None):
    """Save current state to local config."""
    state_file = state_file or STATE_FILE
    ensure_config()
    config = configparser.ConfigParser()
    config["state"] = state
    with open(state_file, "w") as f:
        config.write(f)


def run_interactive(
    items: List[str], state: dict, state_file: Optional[Path] = None
):
    """Let the user toggle checklist items by number."""
    while True:
        print("\n--- Contribution checklist ---")
        for i, item in enumerate(items, 1):
            status = "[x]" if state.get(str(i)) == "done" else "[ ]"
            print(f"{i}. {status} {item}")

        choice = input("Enter a number to toggle, or q to quit: ").strip().lower()
        if choice in {"q", "quit"}:
            break
        if not choice.isdigit() or not 1 <= int(choice) <= len(items):
            print(f"Enter a number from 1 to {len(items)}, or q to quit.")
            continue

        item_number = int(choice)
        key = str(item_number)
        state[key] = "todo" if state.get(key) == "done" else "done"
        save_state(state, state_file)

    print("\nChecklist updated.")


def main():
    parser = argparse.ArgumentParser(description="Interactive contributor checklist tool.")
    parser.add_argument("--list", action="store_true", help="List items and exit.")
    parser.add_argument("--reset", action="store_true", help="Clear local completion data.")
    args = parser.parse_args()

    if args.reset:
        ensure_config()
        for state_file in CONFIG_DIR.glob("*.ini"):
            state_file.unlink()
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

    state_file = state_file_for(cont_file)
    state = load_state(state_file)

    if args.list:
        for i, item in enumerate(items, 1):
            status = "[x]" if state.get(str(i)) == "done" else "[ ]"
            print(f"{i}. {status} {item}")
        return

    print(f"Checklist source: {cont_file}")
    run_interactive(items, state, state_file)


if __name__ == "__main__":
    main()
