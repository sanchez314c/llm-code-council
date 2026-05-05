Other agents critiqued the same file. Here are all critiques from this round:

```json
{critiques_json}
```

For each critique you did NOT author, emit a vote. Produce a JSON object with a single key `votes` whose value is an array. Each element has this exact shape:

```
{
  "critique_id": "<id from input>",
  "stance": "agree" | "disagree" | "counter",
  "counter_diff": null | { "file": "...", "search": "...", "replace": "..." },
  "reasoning": "<one sentence>"
}
```

Hard rules:

1. Skip critiques you authored. Do not self-vote.
2. Use `counter` ONLY when you have a concretely better diff. Vague suggestions do not count.
3. For `counter`, the `counter_diff.search` must be a byte-exact substring of the current file.
4. Do not game the vote. If multiple critiques target the same line range with different fixes, vote your honest preference.
5. Output MUST be a single JSON object wrapped in a ```json fenced code block.
