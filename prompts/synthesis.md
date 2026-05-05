The following critiques received counter-proposals from other agents. Pick the best resolution for each. Prefer minimal correct changes over stylistic rewrites.

```json
{contested_json}
```

Emit a JSON object with key `resolutions`, array of:

```
{
  "critique_id": "<id>",
  "winning_diff": { "file": "...", "search": "...", "replace": "..." },
  "reasoning": "<one sentence>"
}
```

Hard rules:

1. `winning_diff.search` must be byte-exact in the current file.
2. Choose between the original and the counter-proposals. Do not invent a third option unless clearly superior.
3. Output MUST be a single JSON object wrapped in a ```json fenced code block.
