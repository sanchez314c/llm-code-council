# Development Guide

## Prerequisites

- Python 3.10+
- `claude-x` binary on PATH (for running agents against a target repo)
- A target git repository with a test command

## Setup

```bash
cd llm-code-council
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Or use the entrypoint script, which creates the venv automatically:

```bash
./run.sh --target /path/to/repo
```

## Running Tests

```bash
# All tests
pytest tests/ -v

# Specific test
pytest tests/test_apply.py -v

# With coverage (install pytest-cov first)
pytest tests/ -v --cov=council --cov-report=term-missing
```

## Project Structure

```
council/           Python package (the library)
  orchestrator.py  Main loop and CLI entrypoint
  agent.py         claude-x subprocess wrapper
  consensus.py     Vote tally and dedup
  apply.py         Diff application and git operations
  chunker.py       Target repo file walker
  validate.py      Test/lint/typecheck runner
  schemas.py       Data models (Critique, Vote, Diff)
prompts/           Prompt templates (loaded at runtime)
personas/          Agent persona definitions (loaded at runtime)
tests/             pytest test suite
runs/              Per-run output artifacts (gitignored)
config.yaml        Default configuration
run.sh             Entrypoint script
```

## Running Against a Target

```bash
# Full run (all files in target repo)
./run.sh --target /path/to/repo --config config.yaml

# Single file
./run.sh --target /path/to/repo --unit src/main.py
```

Edit `config.yaml` to set `test_cmd`, `lint_cmd`, `typecheck_cmd` for the target repo's stack.

## Adding Tests

Tests live in `tests/`. Follow the existing pattern:
- Use `tmp_repo` fixture for tests that need a git repository
- Test the council's own code, not the target repo
- Focus on: diff application, consensus tally, dedup logic, JSON parsing
