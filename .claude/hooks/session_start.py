#!/usr/bin/env python3
"""SessionStart hook: get each checkout ready before Claude starts working.

1. In the main checkout only, on a fresh start: run scripts/tidy.py, which removes
   worktrees and local branches whose PR is merged on GitHub.
2. In any checkout (main folder or a `claude -w` worktree): if dependencies
   aren't installed yet, run `make install`.

Whatever it prints is shown to Claude as context, so it stays to one line per action.
Always exits 0: a failed install or cleanup must never stop a session from starting.
Standard library only.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

INSTALL_TIMEOUT_S = 540


def repo_root(data: dict) -> Path | None:
    start = data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or "."
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=start,
        capture_output=True,
        text=True,
    )
    return Path(result.stdout.strip()) if result.returncode == 0 else None


def is_main_checkout(root: Path) -> bool:
    def rev_parse(flag: str) -> str:
        out = subprocess.run(
            ["git", "rev-parse", flag], cwd=root, capture_output=True, text=True
        )
        return str((root / out.stdout.strip()).resolve())

    return rev_parse("--git-dir") == rev_parse("--git-common-dir")


def has_target(makefile: Path, target: str) -> bool:
    if not makefile.is_file():
        return False
    return bool(
        re.search(
            rf"^{re.escape(target)}\s*:",
            makefile.read_text(errors="ignore"),
            re.MULTILINE,
        )
    )


def deps_missing(root: Path) -> bool:
    core, web = root / "services" / "core", root / "apps" / "web"
    return (core.is_dir() and not (core / ".venv").is_dir()) or (
        web.is_dir() and not (web / "node_modules").is_dir()
    )


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        data = {}

    root = repo_root(data)
    if root is None:
        return 0

    if data.get("source", "startup") == "startup" and is_main_checkout(root):
        tidy = root / "scripts" / "tidy.py"
        if tidy.is_file():
            try:
                out = subprocess.run(
                    [sys.executable, str(tidy), "--quiet"],
                    cwd=root,
                    capture_output=True,
                    text=True,
                    timeout=90,
                )
                for line in out.stdout.strip().splitlines():
                    print(f"Tidy: {line}")
            except subprocess.TimeoutExpired:
                print("Tidy: skipped, GitHub took too long to answer.")

    if deps_missing(root) and has_target(root / "Makefile", "install"):
        try:
            result = subprocess.run(
                ["make", "install"],
                cwd=root,
                capture_output=True,
                text=True,
                timeout=INSTALL_TIMEOUT_S,
            )
            if result.returncode == 0:
                print("Installed dependencies with `make install`.")
            else:
                tail = (result.stdout + result.stderr).strip().splitlines()[-5:]
                print(
                    "`make install` failed; run it yourself to see why. Last lines:\n"
                    + "\n".join(tail)
                )
        except subprocess.TimeoutExpired:
            print(
                "`make install` took over 9 minutes and was stopped; run it yourself."
            )

    return 0


if __name__ == "__main__":
    sys.exit(main())
