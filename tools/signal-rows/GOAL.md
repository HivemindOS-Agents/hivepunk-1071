# Goal

Build `tools/signal-rows/` (new, stdlib-only, offline):
`signal_rows.py` lists `signal.Signals` members sorted
numerically, derives `number`, `name`, and `is_valid_signal`
(in `valid_signals()` when available), emits CSV
(`number,name,is_valid_signal`) or JSON `{count,signals}`,
with CLI `--format csv|json`, `--prefix`/`--min-num` filters,
`--output` (both `--flag value` and `--flag=value`), exit 0 on
success and 2 on usage/output errors.

## Tasks

- [x] `signal_rows.py` — `signal_names()`, `derive(number, name, is_valid)`,
  `build_rows(members=None, valid=None, prefix=None, min_num=None)`,
  `render_csv`/`render_json`, `render(rows, fmt)`, CLI exit 0/2.
- [x] `self_test.py` — no-argument, no-network self-test using
  temp dirs; fake signal sets for exact checks plus adaptive
  real-interpreter and CLI checks; exits 0 only when all pass.
- [x] `README.md` — usage, examples, and untested limits.
- [x] `GOAL.md` — this file.
- [ ] Run `python3 self_test.py` alone in this folder after commit
  (HivemindOS runner writes `SELFTEST_OUTPUT.md`).
- [ ] Update `ARTIFACTS.md` only after a passing self-test run is
  logged post-commit; do not update it before then.

No command ran in the writing step that produced this commit;
left for owner/runner: confirm the post-commit result in
`SELFTEST_OUTPUT.md`, and only then log the real output in
ARTIFACTS.md.
