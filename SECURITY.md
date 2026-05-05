# Security Policy

## Scope

llm-code-council spawns LLM agent subprocesses (`claude-x`) that have access to the Bash tool and can read/write files. The tool operates on a target git repository.

## Known Security Considerations

- **Agent tool use**: Agents run with `--dangerously-skip-permissions`, meaning they can execute arbitrary shell commands in the target repo directory. This is by design for code review/rewrite, but means the tool should only be run on repos you own.
- **Shell injection via config**: `test_cmd`, `lint_cmd`, and `typecheck_cmd` in `config.yaml` are passed to `subprocess.run(..., shell=True)`. Only use trusted config files.
- **Search/replace scope**: Diffs are applied via exact string match with `str.replace()`. A malicious agent could craft a `search` string that matches in an unintended location. The `replace(search, replace, 1)` limit (first occurrence only) mitigates but does not eliminate this.

## Reporting Vulnerabilities

For security issues, open a GitHub issue or contact the maintainer directly. This is a development tool, not a production service, so responsible disclosure timelines are flexible.

## Supported Versions

Only the latest version on `main` is supported.
