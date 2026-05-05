# Product Requirements Document — llm-code-council

## Overview

**Name**: llm-code-council
**Type**: Python CLI tool / library
**Status**: Phase 0 scaffold (skeleton runnable, not production)
**Created**: 2026-04-18

Multi-agent collaborative code review and rewrite system. N LLM agents (each running as a `claude-x` subprocess with a distinct persona) independently critique the same code unit, vote on each other's proposed diffs, and apply winning consensus as git commits. Tests gate acceptance. The loop repeats until no agent has substantive critique left.

## Problem Statement

Automated code review by a single LLM has blind spots from its training distribution. Multiple agents with different review personas (architecture, correctness, testing, performance, pragmatism) catch more issues through adversarial debate. The consensus mechanism filters noise and prevents style wars. The test gate ensures no accepted change breaks the build.

## Target Users

Developers who want automated, multi-perspective code review on a git repository. The tool runs against any repo with a test command that returns exit 0 on pass.

## Architecture

### Stack
- **Runtime**: Python 3.10+
- **Dependencies**: PyYAML (config parsing), pytest (test framework)
- **Agent runtime**: `claude-x` binary (GLM-5.1 default, full Claude Code tool belt per agent)
- **Async**: asyncio for parallel agent subprocess execution

### Module Map

| Module | Purpose |
|--------|---------|
| `council/orchestrator.py` | Main loop: critique > debate > consensus > apply > validate > repeat |
| `council/agent.py` | Subprocess wrapper around `claude-x -p`, JSON output parsing |
| `council/consensus.py` | Vote tally, diff conflict dedup |
| `council/apply.py` | Search/replace diff application, git commit/revert |
| `council/chunker.py` | Walk target repo, yield reviewable code file units |
| `council/validate.py` | Run test/lint/typecheck commands, return pass/fail |
| `council/schemas.py` | Dataclasses: Critique, Vote, Diff, Severity, Stance |

### Prompt Templates (Markdown, loaded at runtime)
- `prompts/critique.md` — agents emit JSON array of critiques with exact search/replace diffs
- `prompts/debate.md` — agents vote agree/disagree/counter on other agents' critiques
- `prompts/synthesis.md` — tiebreak resolution for contested critiques

### Agent Personas (Markdown, loaded at runtime)
- `personas/architect.md` — module boundaries, separation of concerns, API shape
- `personas/pragmatist.md` — working code ships, resist over-engineering
- `personas/skeptic.md` — adversarial bug finder, null derefs, off-by-one, race conditions
- `personas/tester.md` — coverage gaps, edge cases, test quality
- `personas/perf.md` — hot paths, allocations, N+1 queries, quadratic loops

### Entry Point
`run.sh` — creates `.venv` if missing, installs deps, runs `python -m council.orchestrator`

### Config
`config.yaml` — target repo path, test/lint/typecheck commands, agent roster, consensus threshold (k_approve), loop params (max_rounds, convergence), agent timeout, accepted severity levels, output directory.

## Core Loop (per file unit)

1. **Critique (parallel)**: All agents read the file, emit JSON critiques with exact search/replace diffs
2. **Debate (parallel)**: All agents see all critiques, vote agree/disagree/counter per critique
3. **Consensus**: Critiques with >= k_approve agrees land. Counters go to synthesis (not yet implemented)
4. **Apply**: Search/replace diffs applied to file. Git commit.
5. **Validate**: Run test/lint/typecheck. Fail = revert commit. Pass = keep.
6. **Converge**: Zero new critiques across all personas = unit done, move to next file.

## Key Design Decisions

1. **Search/replace diffs, not unified diffs**: LLMs hallucinate line numbers. Exact byte-string match is verifiable and atomic.
2. **Test gate is sacred**: `test_cmd` exit code is the only truth. LLM consensus does not override a failing test.
3. **Severity filtering**: `style` critiques auto-rejected unless paired with correctness/perf justification. Linter owns style.
4. **Skeptic mandate**: Skeptic persona must return at least one substantive critique OR explicit `NO_CRITIQUES:true` with reasoning. No silent empty arrays.
5. **Single git worktree**: Sequential diff application. Parallel speculative rewrites deferred.
6. **No prompt caching**: Each subprocess is a cold start. Cost optimization deferred.

## Current Limitations (Phase 0)

- File-level chunking only (no tree-sitter AST chunking)
- No cross-file / repo-wide architectural pass
- No synthesis round for contested critiques (logged and skipped)
- Single model (GLM-5.1) across all agents (persona diversity only)
- No resume support (full re-run on restart)
- No prompt caching (cold subprocess per call)
- No git worktree isolation per speculative rewrite

## Planned Phases

| Phase | Scope |
|-------|-------|
| 0 (current) | Skeleton scaffold, end-to-end runnable on trivial target |
| 1 | Wire real claude-x calls, JSON parse, timeout/retry, smoke test |
| 2 | Single-file loop with git-backed apply/revert, convergence detection |
| 3 | Multi-file with dependency-order chunking, resume support |
| 4 | Repo-wide architectural pass (module graph + signatures) |
| 5 | Multi-provider agent diversity, model override per agent |

## File Inventory

```
council/__init__.py          — empty package marker
council/agent.py             — 83 lines, AgentConfig dataclass + Agent class
council/consensus.py         — 56 lines, tally() + dedupe_overlapping()
council/apply.py             — 64 lines, apply_diff/diffs, git_head/commit/reset_hard
council/chunker.py           — 47 lines, iter_units() with git ls-files fallback
council/validate.py          — 48 lines, ValidationResult + run_validation()
council/orchestrator.py      — 237 lines, main loop, CLI arg parsing
council/schemas.py           — 43 lines, Critique/Vote/Diff dataclasses
prompts/critique.md          — critique prompt template
prompts/debate.md            — debate prompt template
prompts/synthesis.md         — synthesis prompt template
personas/architect.md        — architect persona
personas/pragmatist.md       — pragmatist persona
personas/skeptic.md          — skeptic persona
personas/tester.md           — tester persona
personas/perf.md             — perf persona
tests/test_apply.py          — 103 lines, 8 tests covering apply + consensus
config.yaml                  — agent roster + loop config
run.sh                       — entrypoint script
requirements.txt             — pyyaml, pytest
```

## Risk Register

| Risk | Impact | Mitigation |
|------|--------|------------|
| GLM-5.1 single-model blind spots | All agents share training biases | Phase 5: multi-provider diversity |
| claude-x cold-boot cost at scale | 25K+ subprocess launches on large repos | Prompt caching, persistent sessions |
| Agent tool-use side effects | Agents could edit files outside critique contract | `--allowed-tools` restriction or prompt guardrails |
| Commit noise from micro-diffs | 100s of commits on real repos | Post-process with rebase --autosquash |
| Search string not unique in file | Wrong occurrence replaced | `replace(search, replace, 1)` — first occurrence only |
