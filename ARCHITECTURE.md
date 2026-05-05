# Architecture

## System Overview

```
User
  |
  v
run.sh → orchestrator.py
  |
  ├── chunker.py ──→ yields code files from target repo
  |
  └── per file unit:
       |
       ├── agent.py ──→ spawns N claude-x subprocesses (parallel)
       |     each agent has: persona prompt + critique/debate template
       |
       ├── consensus.py ──→ tallies votes, dedupes overlapping diffs
       |
       ├── apply.py ──→ search/replace diffs → git commit
       |
       └── validate.py ──→ runs test/lint/typecheck → pass/fail
             |
             ├── pass → keep commit, next round
             └── fail → git reset --hard, feed failure into next round
```

## Data Flow

```
[Critique Round]
  Agent(persona=architect) ──┐
  Agent(persona=pragmatist) ─┤
  Agent(persona=skeptic) ────┤──→ List[Critique] (JSON)
  Agent(persona=tester) ─────┤
  Agent(persona=perf) ───────┘

[Debate Round]
  All agents see all critiques ──→ List[Vote] (agree/disagree/counter)

[Consensus]
  tally(critiques, votes, k_approve) ──→ approved + contested

[Apply]
  apply_diffs(repo, approved_diffs) ──→ git commit

[Validate]
  run_validation(repo, test_cmd, ...) ──→ pass/fail
    fail → git_reset_hard(repo, pre_sha)
```

## Key Abstractions

### Critique
A structured issue report with an exact search/replace diff. Identified by a SHA1 hash of file + line range + issue text. Agents produce these independently.

### Vote
An agent's stance (agree/disagree/counter) on another agent's critique. Counter votes include an alternative diff. The author of a critique implicitly agrees with it (counted as 1 vote).

### Diff
A `{file, search, replace}` triple. `search` must be a byte-exact substring of the target file. No line numbers, no unified diff format. This eliminates the LLM line-number hallucination problem.

## Concurrency Model

Agents run as parallel `asyncio` subprocess tasks within each round. Rounds are sequential. No concurrent file modification: diffs from a single round are applied serially in the order they were approved.

## Git Integration

Every accepted diff set becomes a git commit. Every failed validation triggers a hard reset to the pre-round SHA. The target repo's git history serves as both an undo mechanism and an audit trail.

## Extension Points

- **New personas**: Add a markdown file to `personas/`, add to `config.yaml`. No code changes.
- **New prompt templates**: Add/edit markdown in `prompts/`. Use `{variable}` placeholders.
- **Custom validation**: Change `test_cmd`/`lint_cmd`/`typecheck_cmd` in config. Any command that returns exit 0 on success works.
- **Model diversity**: Override `model` per agent in `config.yaml` (requires the model to be available via `claude-x`).
