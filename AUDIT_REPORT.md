# Audit Report — llm-code-council

**Date**: 2026-05-04
**Auditor**: Master Control (pipeline step 5)

## Findings (all fixed)

### Security

| # | Severity | File | Issue | Fix |
|---|----------|------|-------|-----|
| 1 | HIGH | apply.py:15 | Path traversal via `../` in `diff.file` allows writing outside repo | Added `resolve()` + `is_relative_to()` guard |
| 2 | MEDIUM | apply.py:19 | Empty `diff.search` string would prepend text | Added empty-string rejection |

### Correctness

| # | Severity | File | Issue | Fix |
|---|----------|------|-------|-----|
| 3 | MEDIUM | orchestrator.py:96,119 | `zip(strict=False)` masks length mismatches | Changed to `strict=True` |
| 4 | MEDIUM | chunker.py:35 | `SKIP_DIRS` checked against full path parts, not relative | Changed to check only relative parts |
| 5 | LOW | orchestrator.py:29 | `yaml.safe_load()` returns `None` on empty file, unguarded | Added `isinstance` check with `ValueError` |

### Robustness

| # | Severity | File | Issue | Fix |
|---|----------|------|-------|-----|
| 6 | LOW | apply.py:18,24 | `read_text()`/`write_text()` without `encoding="utf-8"` | Added explicit encoding |
| 7 | LOW | orchestrator.py:208-210 | Prompt files read without encoding | Added `encoding="utf-8"` |

## Accepted Design Risks (not fixed)

| Risk | Reason |
|------|--------|
| `shell=True` in validate.py | By design. Config-provided commands need shell. Documented in SECURITY.md. |
| `--dangerously-skip-permissions` in agent.py | By design. Agents need tool access. Documented in README. |
| Balanced bracket JSON parser doesn't handle strings | Falls through to `json.loads()` validation. Edge case documented. |

## Tests Added

- `test_apply_diff_path_traversal` — verifies `../` escape is blocked
- `test_apply_diff_empty_search` — verifies empty search string is rejected

## Post-Audit Status

- Ruff: clean
- Mypy: clean
- Tests: 11/11 pass
