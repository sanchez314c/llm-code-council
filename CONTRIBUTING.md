# Contributing to llm-code-council

## Development Setup

```bash
git clone <repo-url>
cd llm-code-council
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running Tests

```bash
pytest tests/ -v
```

## Code Style

- Python 3.10+ type hints on all public functions
- No third-party linting framework enforced yet. Keep code readable.
- Docstrings on modules, not on every function. Function names should be self-documenting.

## Submitting Changes

1. Fork the repo
2. Create a feature branch from `main`
3. Write tests for new functionality
4. Run `pytest` and confirm all tests pass
5. Open a pull request with a clear description of what changed and why

## Adding a New Persona

1. Create a new markdown file in `personas/`
2. Follow the structure of existing personas: state the bias, the non-bias, critique guidance, and debate guidance
3. Add the persona to `config.yaml` under `agents`
4. No Python changes needed. Personas are loaded at runtime from markdown.

## Adding a New Prompt Template

1. Create or edit a markdown file in `prompts/`
2. Use `{variable}` placeholders that match what the orchestrator passes via `.format()`
3. Keep the JSON schema instructions strict. Agents must output fenced JSON blocks.

## Reporting Issues

Open a GitHub issue with:
- What you expected
- What happened
- Steps to reproduce
- Python version and OS
