> **IN PROGRESS. USE AT YOUR OWN RISK.**
> This project is unfinished and changes without notice.

# llm-code-council

Multi-agent collaborative code review and rewrite. N LLM agents (each with a different persona) independently critique the same code, vote on proposed diffs, and apply winning consensus as git commits. Tests gate every change.

## How It Works

1. **Critique**: Each agent reads a file and emits structured critiques with exact search/replace diffs
2. **Debate**: Agents vote agree/disagree/counter on each other's critiques
3. **Consensus**: Critiques passing the approval threshold get applied
4. **Validate**: Tests run after each change. Fail = revert. Pass = keep.
5. **Converge**: Loop repeats until no agent has new critiques

## Quick Start

```bash
# Clone and setup
git clone <repo-url>
cd llm-code-council

# Run against a target repository
./run.sh --target /path/to/your/repo
```

The entrypoint creates a `.venv` and installs dependencies automatically.

## Requirements

- Python 3.10+
- `claude-x` binary on PATH (provides the LLM agents)
- A target git repository with a test command that returns exit 0 on pass

## Configuration

Edit `config.yaml` to set:
- **target_repo**: path to the repo under review
- **test_cmd / lint_cmd / typecheck_cmd**: validation commands
- **agents**: persona roster (add/remove agents here)
- **consensus.k_approve**: votes needed to land a diff (default: 3 of 5)
- **loop.max_rounds_per_unit**: max rounds per file (default: 5)

See [CONFIGURATION.md](CONFIGURATION.md) for the full reference.

## Agent Personas

| Persona | Focus |
|---------|-------|
| Architect | Module boundaries, separation of concerns, API shape |
| Pragmatist | Working code ships. Resists over-engineering. |
| Skeptic | Adversarial bug finder. Null derefs, off-by-one, race conditions. |
| Tester | Coverage gaps, edge cases, test quality |
| Perf | Hot paths, allocations, quadratic loops, N+1 queries |

Personas are plain markdown files in `personas/`. Add your own without touching Python.

## Status

Phase 0 scaffold. Skeleton is runnable end-to-end on a trivial target but not hardened or optimized. See [IMPLEMENT.md](IMPLEMENT.md) for the phased roadmap.

## Docs

- [Architecture](ARCHITECTURE.md)
- [Configuration](CONFIGURATION.md)
- [Development](DEVELOPMENT.md)
- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [PRD](PRD.md)

## License

[MIT](LICENSE)
