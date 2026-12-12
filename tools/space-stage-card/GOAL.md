# Goal

In `tools/space-stage-card/` only: a stdlib-only Python tool that reads
CSV or JSONL rows in the hf-space-stage-dataset columns
(`space_id,stage,classification,restart_recommended,source_shape`) and
emits a deterministic Markdown dataset-card summary with row counts by
classification/stage/source_shape and restart totals, building on the
`hf-space-stage-dataset` tool rather than repeating it.

## ARTIFACTS

- `space_stage_card.py` — CSV/JSONL/auto-detect parsing with validation,
  `--sample` embedded rows, deterministic Markdown card rendering, and
  CLI exit codes 0 (success) / 2 (usage, malformed or unreadable input,
  unwritable output).
- `self_test.py` — no-network self-test (temp files only) covering CSV
  and JSONL input, empty and malformed rows, exact counts/card output,
  determinism, and CLI exit codes.
- `README.md` — disclosure, usage, flags, input rules, a full example
  card, and untested limits.
- `GOAL.md` — this file, holding the goal and this ARTIFACTS entry.

No command was run in the writing step that produced this commit, so no
pass is claimed here; left for owner/runner: confirm the post-commit
result in SELFTEST_OUTPUT.md, written by HivemindOS from its run of
`python3 self_test.py` alone in this folder.
