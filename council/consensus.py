"""Vote tally + conflict dedup.

- Author of a critique implicitly AGREES with it (counts as 1 vote).
- Other agents' AGREE votes add to the tally.
- COUNTER votes send the critique to a synthesis round (caller responsibility).
- DISAGREE votes don't subtract — they just fail to add.
"""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

from .schemas import Critique, Diff, Vote


def tally(
    critiques: Iterable[Critique],
    votes: Iterable[Vote],
    k_approve: int,
) -> tuple[list[Critique], list[tuple[Critique, list[Diff]]]]:
    votes_by_cid: dict[str, list[Vote]] = defaultdict(list)
    for v in votes:
        votes_by_cid[v.critique_id].append(v)

    approved: list[Critique] = []
    contested: list[tuple[Critique, list[Diff]]] = []
    for c in critiques:
        vs = votes_by_cid.get(c.id, [])
        agrees = 1 + sum(1 for v in vs if v.stance == "agree")
        counters = [v.counter_diff for v in vs if v.stance == "counter" and v.counter_diff]
        if counters:
            contested.append((c, counters))
        elif agrees >= k_approve:
            approved.append(c)
    return approved, contested


def dedupe_overlapping(critiques: list[Critique]) -> list[Critique]:
    """Drop later critiques whose diff.search is a substring of an earlier
    kept diff's search (or vice-versa) in the same file. Crude but safe — real
    overlap resolution needs line-range math, deferred to Phase 2+."""
    kept: list[Critique] = []
    by_file: dict[str, list[Critique]] = defaultdict(list)
    for c in critiques:
        clash = False
        for prior in by_file[c.file]:
            ps = prior.proposed_diff.search
            cs = c.proposed_diff.search
            if ps in cs or cs in ps:
                clash = True
                break
        if not clash:
            kept.append(c)
            by_file[c.file].append(c)
    return kept
