# llm-code-council

Collaborative multi-agent code review + rewrite. N agents (all GLM-5.1 via `claude-x`, each with a different persona system prompt) independently critique the same code unit, vote on each other's proposed diffs, winning consensus lands as a git commit, tests gate acceptance, loop until no agent has substantive critique left.

## Status

Scaffold. Skeleton runnable. Not production.

## Runtime

- Python 3.10+
- `claude-x` (`~/bin/claude-x`) — GLM-5.1 default, full Claude Code tool belt (Read/Edit/Grep/Bash) per agent
- Target repo must be a git repo with a test command that returns exit 0 on pass
- No cross-provider yet — all agents are GLM-5.1, persona diversity only. Wire other wrappers later if desired.

## Layout

```
llm-code-council/
  council/
    __init__.py
    agent.py         # subprocess wrapper around `claude-x -p`, JSON output parse
    consensus.py     # vote tally, diff conflict resolution
    apply.py         # search/replace diff application, git-backed
    chunker.py       # walk repo, emit reviewable units
    validate.py      # run tests/lint/typecheck, return pass/fail + stdout
    orchestrator.py  # the loop
    schemas.py       # dataclasses for Critique / Vote / Diff
  prompts/
    critique.md      # CRITIQUE_PROMPT — emit JSON array of critiques
    debate.md        # DEBATE_PROMPT — vote on other agents' critiques
    synthesis.md     # SYNTHESIS_PROMPT — tiebreak when consensus partial
  personas/
    architect.md     # cares about module boundaries, API design
    pragmatist.md    # cares about simplicity, working code
    skeptic.md       # adversary — find what's wrong
    tester.md        # cares about coverage, edge cases
    perf.md          # cares about perf hotspots, allocations
  runs/              # per-run artifacts (transcripts, vote tallies, diffs)
  tests/             # pytest for the council itself
  config.yaml        # agent roster, k_approve, max_rounds, target repo
  run.sh             # entrypoint
  requirements.txt
  IMPLEMENT.md
  changelog.md
```

## Run

```bash
cd /home/user/RAID/Development/Projects/portfolio/00-WORKBENCH/llm-code-council
./run.sh --target /path/to/repo --config config.yaml
```

## Core Loop (per file)

1. **Critique (parallel)**: every persona spawns `claude-x -p`, reads the file, emits JSON critiques.
2. **Debate (parallel)**: every persona sees all critiques, votes agree/disagree/counter per critique id.
3. **Consensus**: critiques with >= `k_approve` agrees land in the diff set. Counters get synthesis round.
4. **Apply**: search/replace diffs applied in descending line order to avoid offset shift. Commit to git.
5. **Validate**: run tests + lint. Fail → revert commit, feed failure into next round.
6. **Converge**: zero new critiques across all personas → unit done, move on.

## Gotchas

- **Line numbers hallucinate**: diffs are `{search, replace}` exact strings, not unified diff. Scaffold rejects diffs whose `search` isn't byte-exact in file.
- **Scope creep**: personas prompted to only propose changes tied to a concrete issue, no "while I'm here" refactors.
- **Style wars**: linter/formatter owns style. Critiques marked `severity: style` that have no correctness/perf angle are auto-rejected.
- **Rubber stamping**: `skeptic` persona must return at least one substantive critique OR an explicit `"NO_CRITIQUES":true` with reasoning — no silent empty arrays.
- **Cost**: every round = N agents × full unit read + debate. Chunk aggressively, cap `max_rounds`, compact transcripts.
- **Test gate is deterministic**: LLM "LGTM" is discarded. Only `subprocess.run(test_cmd).returncode == 0` advances state.

## Not yet built

- Tree-sitter AST chunking (file-level only for now)
- Cross-file / repo-wide pass (per-unit only)
- Git worktree per speculative rewrite (single worktree, sequential)
- Prompt caching (every subprocess is cold for now)
- Cross-provider agents (requires additional wrappers like `claude-gpt`, `claude-gemini`)

See `IMPLEMENT.md` for phased plan.
