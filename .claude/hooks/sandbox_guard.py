"""UserPromptSubmit hook: refuse prompts when Claude could read the private vault.

The boundary is the sandbox of `factory cloud`; this catches the habit of typing
plain `claude`. Silent on machines without a vault, and costs no tokens.
"""

import os
import sys
from pathlib import Path


def readable(canary: Path) -> bool:
    try:
        canary.read_bytes()
    except OSError:  # missing, or denied by the sandbox
        return False
    return True


def main() -> int:
    vault = Path(os.environ.get("DF_VAULT", Path.home() / "DarkFactoryVault"))
    if os.environ.get("DF_ALLOW_UNSANDBOXED") or not readable(vault / ".canary"):
        return 0
    print(
        "Blocked: this session can read your private vault. Exit and start with "
        "`factory cloud` (or set DF_ALLOW_UNSANDBOXED=1 to override).",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
