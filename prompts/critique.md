You are reviewing the file: {file}

Use the Read tool to read the file in full. Use Grep/Glob to find callers, related types, and existing tests as needed. Do not modify any file.

Emit a JSON object with a single key `critiques` whose value is an array. Each element has this exact shape:

```
{
  "file": "<path relative to repo root, same as input>",
  "line_start": <int>,
  "line_end": <int>,
  "issue": "<one-sentence concrete problem>",
  "severity": "bug" | "perf" | "arch" | "correctness" | "style",
  "proposed_diff": {
    "search": "<exact byte-for-byte substring currently in the file>",
    "replace": "<replacement text>"
  }
}
```

Hard rules:

1. `search` MUST be a byte-exact substring of the current file. No paraphrase, no whitespace reflow. If you can't provide one, do not emit the critique.
2. Do not propose `style`-severity critiques unless the style issue causes actual confusion or masks a bug. The linter owns style.
3. Do not refactor unrelated code. One critique = one concrete issue with one diff.
4. If you find nothing worth fixing, emit: `{"critiques": []}`.
5. Output MUST be a single JSON object wrapped in a ```json fenced code block. No prose outside the block.
