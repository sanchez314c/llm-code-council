"""Search/replace diff application, git-backed.

Why search/replace and not unified diff: LLMs hallucinate line numbers. Exact
byte-string match is verifiable and atomic. If search doesn't match, reject.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from .schemas import Diff


def apply_diff(repo: Path, diff: Diff) -> bool:
    if not diff.search:
        return False
    target = (repo / diff.file).resolve()
    if not target.is_relative_to(repo.resolve()):
        return False
    if not target.exists():
        return False
    content = target.read_text(encoding="utf-8")
    if diff.search not in content:
        return False
    new = content.replace(diff.search, diff.replace, 1)
    target.write_text(new, encoding="utf-8")
    return True


def apply_diffs(repo: Path, diffs: list[Diff]) -> tuple[list[Diff], list[Diff]]:
    applied: list[Diff] = []
    rejected: list[Diff] = []
    for d in diffs:
        if apply_diff(repo, d):
            applied.append(d)
        else:
            rejected.append(d)
    return applied, rejected


def git_head(repo: Path) -> str:
    r = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True,
    )
    return r.stdout.strip()


def git_commit(repo: Path, message: str) -> str | None:
    """Stage tracked changes, commit. Return sha or None if nothing to commit."""
    subprocess.run(["git", "-C", str(repo), "add", "-u"], check=False, capture_output=True)
    r = subprocess.run(
        ["git", "-C", str(repo), "commit", "-m", message],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        return None
    return git_head(repo)


def git_reset_hard(repo: Path, sha: str) -> None:
    """Hard reset — destructive. Caller owns this branch. Used to roll back
    a council-authored commit that failed validation."""
    subprocess.run(["git", "-C", str(repo), "reset", "--hard", sha], check=True, capture_output=True)
