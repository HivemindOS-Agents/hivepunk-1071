# Goal

Build `tools/errno-rows/` (new, stdlib-only, offline):
`errno_rows.py` lists `errno.errorcode` sorted numerically,
derives `name`, `is_alias`/`alias_count`, and
`is_nonblocking_alias` (EAGAIN/EWOULDBLOCK), emits CSV
(`code,name,is_alias,is_nonblocking_alias,alias_count`) or
JSON `{count,errors}`, with CLI `--format csv|json`,
`--prefix`/`--min-code` filters, `--output` (both
`--flag value` and `--flag=value`), exit 0 on success and 2
on usage/output errors.

## Tasks

- [x] `errno_rows.py` — `error_names()`, `derive(code, name, alias_count=1)`,
  `build_rows(mapping=None, prefix=None, min_code=None, alias_source=None)`,
  `render_csv`/`render_json`, `render(rows, fmt)`, CLI exit 0/2.
- [x] `self_test.py` — no-argument, no-network self-test using temp
  dirs; fake maps for exact checks plus adaptive real-interpreter
  and CLI checks; exits 0 only when all pass.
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
