"""Walk target repo, yield code files in stable order.

Phase 0: file-level units. Phase 2+: tree-sitter AST chunking (function-level)
so agents can review pieces of a huge file.
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Iterator

SKIP_DIRS = {
    "node_modules", "__pycache__", ".git", "venv", ".venv",
    "dist", "build", "target", ".next", ".nuxt", ".cache",
}
CODE_EXTS = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".go", ".rs", ".java", ".kt", ".rb",
    ".cpp", ".cc", ".c", ".h", ".hpp",
    ".cs", ".swift", ".php", ".ex", ".exs",
}


def iter_units(repo: Path) -> Iterator[Path]:
    # Preferred: git ls-files honors .gitignore, skips untracked
    r = subprocess.run(
        ["git", "-C", str(repo), "ls-files"],
        capture_output=True, text=True,
    )
    if r.returncode == 0:
        for line in r.stdout.splitlines():
            p = repo / line.strip()
            if not p.is_file():
                continue
            if p.suffix in CODE_EXTS and not any(d in p.parts for d in SKIP_DIRS):
                yield p
        return

    # Fallback: manual walk
    for p in sorted(repo.rglob("*")):
        if not p.is_file():
            continue
        if any(d in p.parts for d in SKIP_DIRS):
            continue
        if p.suffix in CODE_EXTS:
            yield p
