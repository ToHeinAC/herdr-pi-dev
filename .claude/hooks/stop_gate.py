"""Stop hook: keep Claude working while changed Python code fails the quality gate.

Runs the pre-commit gate only if .py files are modified or untracked, in the tree
Claude works in: $CLAUDE_PROJECT_DIR stays on the main checkout after Claude enters a
worktree, only the event's `cwd` follows. Exit code 2
blocks the stop and feeds the failure tail back to Claude; the `stop_hook_active`
guard allows at most one forced continuation per stop.
"""

import json
import os
import subprocess
import sys
from typing import TextIO

GATE = ["uv", "run", "pre-commit", "run", "--all-files"]
TAIL_LINES = 40


def git_paths(directory: str) -> list[str]:
    """[checkout root, git dir shared by all worktrees], or [] outside a repository."""
    found = subprocess.run(
        [
            *("git", "-C", directory, "rev-parse", "--path-format=absolute"),
            "--show-toplevel",
            "--git-common-dir",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    return found.stdout.splitlines() if found.returncode == 0 else []


def enter_checkout(cwd: str) -> None:
    """Move to the root of cwd's checkout if it belongs to this repository."""
    here, there = git_paths("."), git_paths(cwd)
    if here and there and here[1] == there[1]:
        os.chdir(there[0])


def python_changed() -> bool:
    status = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all", "--", "*.py"],
        capture_output=True,
        text=True,
        check=False,
    )
    return status.returncode == 0 and bool(status.stdout.strip())


def main(stdin: TextIO = sys.stdin) -> int:
    event = json.load(stdin)
    if event.get("stop_hook_active"):
        return 0
    if cwd := event.get("cwd"):
        enter_checkout(cwd)
    if not python_changed():
        return 0
    gate = subprocess.run(GATE, capture_output=True, text=True, check=False)
    if gate.returncode == 0:
        return 0
    lines = (gate.stdout + gate.stderr).splitlines()
    tail = [ln for ln in lines if not ln.endswith(("Passed", "Skipped"))][-TAIL_LINES:]
    print("Quality gate failed. Fix it before finishing:\n" + "\n".join(tail), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
