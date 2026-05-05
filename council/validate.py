"""Deterministic validator — runs configured test/lint/typecheck commands
in the target repo. Returns pass/fail + truncated output. This is the truth
source for whether a diff set lands or reverts."""
from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ValidationResult:
    passed: bool
    test_rc: int
    test_output: str
    lint_rc: int
    lint_output: str
    typecheck_rc: int
    typecheck_output: str


def _run(cmd: str, cwd: Path, timeout: int = 600) -> tuple[int, str]:
    if not cmd:
        return 0, ""
    r = subprocess.run(
        cmd, cwd=str(cwd), shell=True, capture_output=True, text=True, timeout=timeout,
    )
    out = (r.stdout + r.stderr)[-4000:]
    return r.returncode, out


def run_validation(
    repo: Path,
    test_cmd: str = "",
    lint_cmd: str = "",
    typecheck_cmd: str = "",
    timeout: int = 600,
) -> ValidationResult:
    t_rc, t_out = _run(test_cmd, repo, timeout)
    l_rc, l_out = _run(lint_cmd, repo, timeout)
    tc_rc, tc_out = _run(typecheck_cmd, repo, timeout)
    return ValidationResult(
        passed=(t_rc == 0 and l_rc == 0 and tc_rc == 0),
        test_rc=t_rc, test_output=t_out,
        lint_rc=l_rc, lint_output=l_out,
        typecheck_rc=tc_rc, typecheck_output=tc_out,
    )
