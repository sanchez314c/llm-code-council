# Configuration Reference

All configuration lives in `config.yaml` (or a custom path via `--config`).

## Fields

### target_repo
**Type**: string (absolute path)
**Required**: yes (or override via `--target` CLI flag)

Path to the git repository under review. Must have a `.git` directory.

### test_cmd / lint_cmd / typecheck_cmd
**Type**: string (shell command)
**Default**: empty string (skipped if empty)

Commands run in the target repo after diffs are applied. Exit 0 = pass. All three must pass for a diff set to be kept. If any fails, the commit is reverted.

### claude_x_bin
**Type**: string (absolute path)
**Default**: `/home/user/bin/claude-x`

Path to the `claude-x` binary used to spawn agent subprocesses.

### default_model
**Type**: string
**Default**: `glm-5.1`

Model used by all agents unless overridden per-agent.

### agents
**Type**: array of objects

Each object has:
- `name` (string): agent identifier, used in logs and vote attribution
- `persona` (string): relative path to persona markdown file
- `model` (string, optional): override `default_model` for this agent

### consensus.k_approve
**Type**: integer
**Default**: `3`

Minimum number of agreeing votes (including the author's implicit agree) for a critique's diff to be applied. With 5 agents, 3 = majority.

### loop.max_rounds_per_unit
**Type**: integer
**Default**: `5`

Maximum critique/debate rounds per file before the orchestrator moves on. Prevents infinite loops on contentious files.

### loop.convergence_silent_rounds
**Type**: integer
**Default**: `1`

Number of consecutive rounds where all agents emit empty critique arrays before declaring the unit converged.

### agent_timeout_sec
**Type**: integer
**Default**: `300`

Per-subprocess timeout in seconds. Agents that exceed this are killed and the round continues without their input.

### accepted_severities
**Type**: array of strings
**Default**: `[bug, perf, arch, correctness]`

Severity levels accepted into consensus. `style` is excluded by default because the linter owns style decisions.

### runs_dir
**Type**: string
**Default**: `runs`

Directory for per-run artifacts (transcripts, vote tallies, applied diffs). A timestamped subdirectory is created for each run.

## Example

```yaml
target_repo: /path/to/your/project
test_cmd: "pytest tests/ -v"
lint_cmd: "ruff check ."
typecheck_cmd: "mypy council/"
claude_x_bin: /usr/local/bin/claude-x
default_model: glm-5.1

agents:
  - name: architect
    persona: personas/architect.md
  - name: pragmatist
    persona: personas/pragmatist.md
  - name: skeptic
    persona: personas/skeptic.md

consensus:
  k_approve: 2

loop:
  max_rounds_per_unit: 3
  convergence_silent_rounds: 1

agent_timeout_sec: 180
accepted_severities: [bug, perf, correctness]
runs_dir: runs
```
