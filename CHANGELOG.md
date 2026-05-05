# changelog

## 2026-04-18

- Initial scaffold at `00-WORKBENCH/llm-code-council/`
- Layout: `council/` (Python package), `prompts/`, `personas/`, `runs/`, `tests/`
- Agent runtime: `claude-x -p` subprocess, GLM-5.1 default, persona via `--append-system-prompt-file`
- Core modules stubbed: agent.py, consensus.py, apply.py, chunker.py, validate.py, orchestrator.py, schemas.py
- Prompts: critique.md, debate.md, synthesis.md
- Personas: architect, pragmatist, skeptic, tester, perf
- Config: config.yaml
- Tests: diff application unit test
- Corrected mid-scaffold from claude-proxy (HTTP) to claude-x (subprocess) per User direction
