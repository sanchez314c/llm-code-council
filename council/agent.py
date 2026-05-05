"""Agent = `claude-x -p` subprocess wrapper. Captures stdout, parses JSON.

Each agent gets a persona via --append-system-prompt-file. All agents default
to GLM-5.1 (whatever claude-x defaults to). Model override per-agent via config.
"""
from __future__ import annotations

import asyncio
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class AgentConfig:
    name: str
    persona_path: Path
    model: str
    claude_x_bin: Path
    timeout_sec: int = 300


class Agent:
    def __init__(self, cfg: AgentConfig) -> None:
        self.cfg = cfg

    async def run(self, prompt: str, cwd: Path) -> Any:
        args = [
            str(self.cfg.claude_x_bin),
            "-p", prompt,
            "--model", self.cfg.model,
            "--dangerously-skip-permissions",
            "--output-format", "text",
            "--append-system-prompt-file", str(self.cfg.persona_path),
        ]
        proc = await asyncio.create_subprocess_exec(
            *args,
            cwd=str(cwd),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            out, err = await asyncio.wait_for(
                proc.communicate(), timeout=self.cfg.timeout_sec
            )
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()
            raise RuntimeError(f"agent {self.cfg.name} timed out after {self.cfg.timeout_sec}s") from None

        if proc.returncode != 0:
            raise RuntimeError(
                f"agent {self.cfg.name} exit {proc.returncode}: {err.decode('utf-8', 'replace')[:1000]}"
            )

        return self._parse_json(out.decode("utf-8", "replace"))

    @staticmethod
    def _parse_json(text: str) -> Any:
        # Prefer fenced JSON block
        m = re.search(r"```(?:json)?\s*([\[{].*?[\]}])\s*```", text, re.DOTALL)
        if m:
            return json.loads(m.group(1))
        # Fallback: first balanced structure
        for opener, closer in (("[", "]"), ("{", "}")):
            start = text.find(opener)
            if start < 0:
                continue
            depth = 0
            for i in range(start, len(text)):
                if text[i] == opener:
                    depth += 1
                elif text[i] == closer:
                    depth -= 1
                    if depth == 0:
                        try:
                            return json.loads(text[start:i + 1])
                        except json.JSONDecodeError:
                            break
        raise ValueError(f"no JSON found in output. First 500 chars:\n{text[:500]}")
