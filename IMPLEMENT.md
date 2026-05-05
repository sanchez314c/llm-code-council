# IMPLEMENT.md — llm-code-council

## Directive

User: "scaffold it all out in 00-WORKBENCH for now please."

Correction mid-scaffold: use `claude-x` binary in headless mode (GLM-5.1 default), not HTTP claude-proxy. Each agent = `claude-x -p` subprocess with full Claude Code tool belt.

## Scope Lock

- SCAFFOLD ONLY. Skeleton runnable end-to-end on a trivial target, but not hardened, not optimised, not multi-provider.
- Do NOT touch or integrate claude-proxy.
- Do NOT modify `~/bin/claude-x` or any global config.
- Do NOT attempt a real rewrite run on a real repo yet — that's a separate authorisation.

## Phases

### Phase 0 — Skeleton (this scaffold)
- [x] Directory tree under `00-WORKBENCH/llm-code-council/`
- [x] `council/` package with stubs for agent, consensus, apply, chunker, validate, orchestrator, schemas
- [x] `prompts/` with critique/debate/synthesis markdown
- [x] `personas/` with 5 persona system prompts
- [x] `config.yaml` with agent roster + loop params
- [x] `run.sh` entrypoint
- [x] `requirements.txt`
- [x] `README.md`
- [x] `changelog.md`
- [x] `tests/` with at least one unit test of diff application

### Phase 1 — Wire real claude-x calls
- [ ] `agent.py` actually spawns `claude-x -p` with persona system prompt
- [ ] Parse JSON stdout (handle preamble/postamble noise)
- [ ] Timeout + retry on parse fail
- [ ] Smoke test: one agent critiques one file, returns valid JSON

### Phase 2 — Single-file loop
- [ ] `orchestrator.py` wires: critique → debate → consensus → apply → validate → repeat
- [ ] Git-backed: every accepted diff = a commit, every rejected round = revert
- [ ] Convergence: zero new critiques across all personas for a round → unit done
- [ ] Max-rounds cap + escalation artifact

### Phase 3 — Multi-file
- [ ] `chunker.py` walks target repo, yields files in dependency order (callers before callees or vice versa — pick and document)
- [ ] Skip files in `.gitignore`, skip generated, skip vendor dirs
- [ ] Resume support: `runs/<ts>/state.json` tracks which units done

### Phase 4 — Repo-wide pass
- [ ] After all files done, run architectural pass: personas see module graph + signatures, propose cross-file diffs
- [ ] Same consensus/apply/validate cycle at file-set granularity

### Phase 5 — Diversity beyond personas
- [ ] Support `--model` override per agent in config (if Z.AI has multiple models worth mixing)
- [ ] Optional: wire OpenAI/Anthropic/Gemini wrappers if User authorises (out of current scope)

## Known Design Decisions

1. **Search/replace diffs, not unified diffs**: LLMs hallucinate line numbers. `{search, replace}` exact-string match is verifiable.
2. **Tree-sitter punted**: file-level chunking in Phase 0 — simpler, works for small repos. AST chunking later if needed.
3. **Single git worktree**: speculative parallel rewrites per agent deferred to Phase 5+. For now, diffs are serialised.
4. **No prompt caching**: claude-x is a subprocess cold-start per call. If cost becomes a problem, route through a persistent Claude Code session (separate project).
5. **Test gate is sacred**: if `test_cmd` returns non-zero, the diff is reverted, no exception. LLM consensus does not override a failing test.
6. **Personas written in markdown** and loaded at runtime so they're editable without touching Python.

## Risk / Open Questions

- **GLM-5.1 single-model diversity**: all agents are the same model. Persona prompts provide SOME diversity but share training blind spots. True multi-provider diversity is Phase 5.
- **claude-x startup cost**: each subprocess cold-boots a Claude Code session. On a 5-agent × 50-round × 100-file run, that's 25,000 subprocess launches. Measure before scaling.
- **Tool-use side effects**: agents have `Bash` and `Edit`. They could edit files outside the critique contract. Must constrain via `--allowed-tools` or `--dangerously-skip-permissions` + explicit prompt rules. Prompt rules alone are not a security boundary.
- **Commit noise**: every accepted diff = a commit. A real repo could get 100s of micro-commits. Post-process with `git rebase --autosquash` or accept the noise as audit trail.
