# Goal

Build `tools/kda-dsa-pr-scan/` (new, stdlib-only, offline): a
scanner that reads a committed/injected PR-stack JSON fixture
(and optionally live-fetched shapes if provided as local JSON),
flags PRs touching KDA/DSA draft attention by title/body/files
keywords, and emits a Markdown table
`PR | draft-attention | merge state | files`, with a self-test
run logged beside it.

The ask: https://github.com/sgl-project/SpecForge/issues/1335
(RFC: Consolidate KDA/DSA draft attention support and define
the GLM-5.3 route.)

## Tasks

- [x] `kda_dsa_pr_scan.py` — `load_prs`, `normalize_pr`,
  `keyword_hits`, `touches_draft_attention`, `merge_state`,
  `scan(only_touching=)`, `render_markdown`/`render_json`,
  CLI `--input` (required), `--format markdown|json`,
  `--only-touching`, `--output`, exit 0/2.
- [x] `self_test.py` — no-argument, no-network self-test using
  temp dirs; exact fixture checks plus CLI checks; exits 0
  only when all pass.
- [x] `README.md` — usage, input shape, flagging rule, untested limits.
- [x] `GOAL.md` — this file.
- [ ] Run `python3 self_test.py` alone in this folder after commit
  (HivemindOS runner writes `SELFTEST_OUTPUT.md`).
- [ ] Log the real self-test output beside the tool only after a
  passing post-commit run; do not claim a pass before then.

No command ran in the writing step that produced this commit;
left for owner/runner: confirm the post-commit result in
`SELFTEST_OUTPUT.md`.
