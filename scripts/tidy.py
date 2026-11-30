#!/usr/bin/env python3
"""Remove worktrees and local branches whose pull request is merged on GitHub.

Run by hand with `make tidy` (`make tidy DRY=1` to preview), and automatically by
the SessionStart hook in the main checkout.

What it removes:
- a worktree whose branch has a merged PR, when the worktree has no uncommitted
  changes and its branch tip is exactly the merged PR's head commit
- a local branch with a merged PR, under the same tip rule, when no worktree uses it
- an empty `worktree-*` branch left behind by `claude -w` (no commits beyond
  origin/main) when no worktree uses it

What it never touches: `main`, the folder you run it from, a worktree with
uncommitted changes, or a branch with commits that aren't in its merged PR.
If GitHub can't be reached (`git fetch` or `gh` fails), it removes nothing.

Standard library only. Exit code is always 0 unless the arguments are wrong.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

PROTECTED = {"main", "master"}


def git(*args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def merged_pr_head(branch: str, cwd: Path) -> str | None:
    """Head commit of the merged PR for this branch, or None if there's none or gh fails."""
    if not shutil.which("gh"):
        return None
    result = subprocess.run(
        [
            "gh",
            "pr",
            "list",
            "--head",
            branch,
            "--state",
            "merged",
            "--json",
            "headRefOid",
            "--limit",
            "1",
        ],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=30,
    )
    if result.returncode != 0:
        return None
    try:
        prs = json.loads(result.stdout or "[]")
    except json.JSONDecodeError:
        return None
    return prs[0]["headRefOid"] if prs else None


def worktrees(cwd: Path) -> list[dict[str, str]]:
    """Each worktree as {'path': ..., 'branch': ...}; the first one is the main checkout."""
    out = git("worktree", "list", "--porcelain", cwd=cwd).stdout
    found: list[dict[str, str]] = []
    for block in out.strip().split("\n\n"):
        entry: dict[str, str] = {}
        for line in block.splitlines():
            key, _, value = line.partition(" ")
            if key == "worktree":
                entry["path"] = value
            elif key == "branch":
                entry["branch"] = value.removeprefix("refs/heads/")
        if entry.get("path"):
            found.append(entry)
    return found


def tip(ref: str, cwd: Path) -> str:
    return git("rev-parse", ref, cwd=cwd).stdout.strip()


def is_clean(path: str) -> bool:
    status = git("status", "--porcelain", cwd=Path(path))
    return status.returncode == 0 and not status.stdout.strip()


def tidy(dry_run: bool, quiet: bool) -> list[str]:
    here = Path.cwd()
    top = git("rev-parse", "--show-toplevel", cwd=here)
    if top.returncode != 0:
        return [] if quiet else ["Not inside a git repository; nothing to do."]
    current = Path(top.stdout.strip()).resolve()

    if git("fetch", "--quiet", "--prune", "origin", cwd=current).returncode != 0:
        return (
            []
            if quiet
            else ["Couldn't reach GitHub (git fetch failed); removed nothing."]
        )

    actions: list[str] = []
    kept: list[str] = []
    trees = worktrees(current)
    in_use: set[str] = set()

    for tree in trees[1:]:  # trees[0] is the main checkout
        path, branch = tree["path"], tree.get("branch")
        if Path(path).resolve() == current or not branch or branch in PROTECTED:
            if branch:
                in_use.add(branch)
            continue
        head = merged_pr_head(branch, current)
        if head is None:
            in_use.add(branch)
            continue
        if not is_clean(path):
            kept.append(
                f"kept worktree {path}: PR merged but it has uncommitted changes"
            )
            in_use.add(branch)
            continue
        if tip(branch, current) != head:
            kept.append(
                f"kept worktree {path}: {branch} has commits that aren't in its merged PR"
            )
            in_use.add(branch)
            continue
        actions.append(f"removed worktree {path} ({branch}, PR merged)")
        if not dry_run:
            git("worktree", "remove", path, cwd=current)

    if trees and trees[0].get("branch"):
        in_use.add(trees[0]["branch"])

    branches = git(
        "for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=current
    ).stdout.split()
    for branch in branches:
        if branch in PROTECTED or branch in in_use:
            continue
        if branch.startswith("worktree-"):
            extra = git(
                "rev-list", "--count", f"origin/main..{branch}", cwd=current
            ).stdout.strip()
            if extra == "0":
                actions.append(f"deleted branch {branch} (empty, left by claude -w)")
                if not dry_run:
                    git("branch", "-D", branch, cwd=current)
            continue
        head = merged_pr_head(branch, current)
        if head is None:
            continue
        if tip(branch, current) != head:
            kept.append(
                f"kept branch {branch}: has commits that aren't in its merged PR"
            )
            continue
        actions.append(f"deleted branch {branch} (PR merged)")
        if not dry_run:
            git("branch", "-D", branch, cwd=current)

    if not dry_run:
        git("worktree", "prune", cwd=current)

    lines = [("would have " + a) if dry_run else a for a in actions]
    if (
        quiet
    ):  # session start: report changes only, not the same "kept" notes every time
        return lines
    lines += kept
    return lines or ["Nothing to tidy."]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--dry-run", action="store_true", help="list what would change, change nothing"
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="print only what changed (used at session start)",
    )
    args = parser.parse_args()
    for line in tidy(args.dry_run, args.quiet):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
