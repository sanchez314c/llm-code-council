"""Dataclasses for critiques, votes, and diffs exchanged between agents."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Literal, Optional

Severity = Literal["bug", "perf", "arch", "correctness", "style"]
Stance = Literal["agree", "disagree", "counter"]


@dataclass
class Diff:
    file: str
    search: str
    replace: str


@dataclass
class Critique:
    agent: str
    file: str
    line_start: int
    line_end: int
    issue: str
    severity: Severity
    proposed_diff: Diff
    id: str = ""

    def __post_init__(self) -> None:
        if not self.id:
            key = f"{self.file}|{self.line_start}|{self.line_end}|{self.issue}"
            self.id = hashlib.sha1(key.encode("utf-8")).hexdigest()[:12]


@dataclass
class Vote:
    agent: str
    critique_id: str
    stance: Stance
    counter_diff: Optional[Diff] = None
    reasoning: str = ""
