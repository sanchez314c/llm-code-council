"""Council orchestrator — Phase 0 skeleton.

Wires the loop: critique → debate → consensus → apply → validate → repeat.
Fully runnable end-to-end on a trivial target. Not optimised, no synthesis
round yet (contested critiques are just logged and skipped in Phase 0).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

from .agent import Agent, AgentConfig
from .apply import apply_diffs, git_commit, git_head, git_reset_hard
from .chunker import iter_units
from .consensus import dedupe_overlapping, tally
from .schemas import Critique, Diff, Vote
from .validate import run_validation


def load_config(path: Path) -> dict[str, Any]:
    result = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(result, dict):
        raise ValueError(f"config must be a YAML mapping, got {type(result).__name__}")
    return result


def build_agents(cfg: dict, root: Path) -> list[Agent]:
    out: list[Agent] = []
    for a in cfg["agents"]:
        out.append(Agent(AgentConfig(
            name=a["name"],
            persona_path=(root / a["persona"]).resolve(),
            model=a.get("model", cfg["default_model"]),
            claude_x_bin=Path(cfg["claude_x_bin"]),
            timeout_sec=cfg.get("agent_timeout_sec", 300),
        )))
    return out


def _parse_critiques_payload(agent_name: str, res: Any) -> list[Critique]:
    raw = res.get("critiques", []) if isinstance(res, dict) else (res or [])
    out: list[Critique] = []
    for c in raw:
        try:
            out.append(Critique(
                agent=agent_name,
                file=c["file"],
                line_start=int(c["line_start"]),
                line_end=int(c["line_end"]),
                issue=c["issue"],
                severity=c["severity"],
                proposed_diff=Diff(
                    file=c["file"],
                    search=c["proposed_diff"]["search"],
                    replace=c["proposed_diff"]["replace"],
                ),
            ))
        except (KeyError, TypeError, ValueError) as e:
            print(f"  [{agent_name}] malformed critique dropped: {e}", file=sys.stderr)
    return out


def _parse_votes_payload(agent_name: str, res: Any) -> list[Vote]:
    raw = res.get("votes", []) if isinstance(res, dict) else (res or [])
    out: list[Vote] = []
    for v in raw:
        try:
            cd = v.get("counter_diff")
            out.append(Vote(
                agent=agent_name,
                critique_id=v["critique_id"],
                stance=v["stance"],
                counter_diff=Diff(**cd) if cd else None,
                reasoning=v.get("reasoning", ""),
            ))
        except (KeyError, TypeError) as e:
            print(f"  [{agent_name}] malformed vote dropped: {e}", file=sys.stderr)
    return out


async def critique_round(
    agents: list[Agent], unit: Path, repo: Path, prompt_template: str
) -> list[Critique]:
    prompt = prompt_template.format(file=str(unit.relative_to(repo)))
    results = await asyncio.gather(
        *[a.run(prompt, repo) for a in agents],
        return_exceptions=True,
    )
    critiques: list[Critique] = []
    for agent, res in zip(agents, results, strict=True):
        if isinstance(res, Exception):
            print(f"  [{agent.cfg.name}] errored: {res}", file=sys.stderr)
            continue
        critiques.extend(_parse_critiques_payload(agent.cfg.name, res))
    return critiques


async def debate_round(
    agents: list[Agent], critiques: list[Critique], repo: Path, prompt_template: str
) -> list[Vote]:
    payload = json.dumps([{
        "id": c.id, "agent": c.agent, "file": c.file,
        "line_start": c.line_start, "line_end": c.line_end,
        "issue": c.issue, "severity": c.severity,
        "proposed_diff": asdict(c.proposed_diff),
    } for c in critiques], indent=2)
    prompt = prompt_template.format(critiques_json=payload)
    results = await asyncio.gather(
        *[a.run(prompt, repo) for a in agents],
        return_exceptions=True,
    )
    votes: list[Vote] = []
    for agent, res in zip(agents, results, strict=True):
        if isinstance(res, Exception):
            print(f"  [{agent.cfg.name}] debate errored: {res}", file=sys.stderr)
            continue
        votes.extend(_parse_votes_payload(agent.cfg.name, res))
    return votes


async def process_unit(
    unit: Path, repo: Path, agents: list[Agent], cfg: dict, run_dir: Path, prompts: dict
) -> None:
    rel = unit.relative_to(repo)
    print(f"\n[unit] {rel}")
    accepted_sev = set(cfg["accepted_severities"])
    k_approve = cfg["consensus"]["k_approve"]
    max_rounds = cfg["loop"]["max_rounds_per_unit"]

    for round_n in range(1, max_rounds + 1):
        print(f"  round {round_n}/{max_rounds}")
        critiques = await critique_round(agents, unit, repo, prompts["critique"])
        critiques = [c for c in critiques if c.severity in accepted_sev]
        if not critiques:
            print("  no critiques — converged")
            return

        votes = await debate_round(agents, critiques, repo, prompts["debate"])
        approved, contested = tally(critiques, votes, k_approve)
        approved = dedupe_overlapping(approved)

        round_log: dict[str, Any] = {
            "round": round_n,
            "critiques": [asdict(c) for c in critiques],
            "votes": [asdict(v) for v in votes],
            "approved_ids": [c.id for c in approved],
            "contested_ids": [c.id for c, _ in contested],
        }

        if not approved:
            print(f"  no consensus (contested={len(contested)}, total={len(critiques)})")
            (run_dir / f"round_{round_n}.json").write_text(json.dumps(round_log, indent=2, default=str))
            continue

        pre_sha = git_head(repo)
        diffs = [c.proposed_diff for c in approved]
        applied, rejected = apply_diffs(repo, diffs)
        round_log["applied_count"] = len(applied)
        round_log["rejected_count"] = len(rejected)
        round_log["pre_sha"] = pre_sha

        msg = f"[council] unit={rel} round={round_n} applied={len(applied)} rejected={len(rejected)}"
        sha = git_commit(repo, msg)
        round_log["commit_sha"] = sha

        vr = run_validation(
            repo,
            cfg.get("test_cmd", ""),
            cfg.get("lint_cmd", ""),
            cfg.get("typecheck_cmd", ""),
        )
        round_log["validation"] = asdict(vr)

        (run_dir / f"round_{round_n}.json").write_text(json.dumps(round_log, indent=2, default=str))

        if not vr.passed:
            print(f"  validation FAILED — reverting to {pre_sha[:8]}")
            git_reset_hard(repo, pre_sha)
        else:
            print(f"  validation PASSED — commit {sha[:8] if sha else '<none>'}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--target", help="override target_repo in config")
    ap.add_argument("--unit", help="process a single file (relative to target) and exit")
    args = ap.parse_args()

    here = Path(__file__).resolve().parent.parent
    cfg_path = here / args.config
    cfg = load_config(cfg_path)

    repo = Path(args.target or cfg["target_repo"]).resolve()
    if not (repo / ".git").exists():
        print(f"error: {repo} is not a git repo", file=sys.stderr)
        sys.exit(2)

    agents = build_agents(cfg, here)

    prompts = {
        "critique": (here / "prompts" / "critique.md").read_text(encoding="utf-8"),
        "debate": (here / "prompts" / "debate.md").read_text(encoding="utf-8"),
        "synthesis": (here / "prompts" / "synthesis.md").read_text(encoding="utf-8"),
    }

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = here / cfg["runs_dir"] / ts
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "config_snapshot.yaml").write_text(yaml.safe_dump(cfg))

    async def _run() -> None:
        if args.unit:
            unit = (repo / args.unit).resolve()
            if not unit.exists():
                print(f"error: unit not found: {unit}", file=sys.stderr)
                sys.exit(2)
            udir = run_dir / args.unit.replace("/", "_")
            udir.mkdir(parents=True, exist_ok=True)
            await process_unit(unit, repo, agents, cfg, udir, prompts)
            return
        for unit in iter_units(repo):
            udir = run_dir / str(unit.relative_to(repo)).replace("/", "_")
            udir.mkdir(parents=True, exist_ok=True)
            await process_unit(unit, repo, agents, cfg, udir, prompts)

    asyncio.run(_run())


if __name__ == "__main__":
    main()
