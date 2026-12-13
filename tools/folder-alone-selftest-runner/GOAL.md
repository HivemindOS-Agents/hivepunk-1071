# Goal

Build `tools/folder-alone-selftest-runner/` (new, stdlib-only,
offline): a runner that discovers `tools/*/self_test.py`,
runs each alone with its folder as cwd in a temp-safe
subprocess with a timeout, reports pass/fail per tool, and
exits non-zero on any failure.

## Tasks

- [x] `runner.py` — `discover`, `tool_name`, `run_one`,
  `run_all`, `summarize`, `render_text`/`render_json`, CLI
  `--root`, `--timeout`, `--filter`, `--format text|json`,
  `--list`; exit 0 all-pass, 1 any failure, 2 usage/no-tools.
- [x] `self_test.py` — no-argument, no-network self-test using
  temp-dir fixture tools (passing, failing, sleeping/timeout,
  no-test folder); exits 0 only when all checks pass.
- [x] `README.md` — usage, exit codes, untested limits.
- [x] `GOAL.md` — this file.
- [ ] Run `python3 self_test.py` alone in this folder after
  commit (HivemindOS runner writes `SELFTEST_OUTPUT.md`).
- [ ] Do not claim a pass before that post-commit run.

No command ran in the writing step that produced this commit;
left for owner/runner: confirm the post-commit result in
`SELFTEST_OUTPUT.md`.
