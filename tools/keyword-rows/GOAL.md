# Goal

Build `tools/keyword-rows/` (new, stdlib-only, offline):
`keyword_rows.py` lists `keyword.kwlist` plus `keyword.softkwlist`
sorted deterministically, derives `is_soft_keyword` /
`is_hard_keyword`, emits CSV (`name,is_soft_keyword,is_hard_keyword`)
or JSON `{count,keywords}`, with CLI `--format csv|json`,
`--prefix` filter, `--output` (both `--flag value` and
`--flag=value`), exit 0 on success and 2 on usage/output errors.

## Tasks

- [x] `keyword_rows.py` — `keywords()`, `derive(name, hard, soft)`,
  `build_rows(hard=None, soft=None, prefix=None)`,
  `render_csv`/`render_json`, `render(rows, fmt)`, CLI exit 0/2.
- [x] `self_test.py` — no-argument, no-network self-test using temp
  dirs; fake hard/soft lists for exact checks plus adaptive
  real-interpreter and CLI checks; exits 0 only when all pass.
- [x] `README.md` — usage, examples, and untested limits.
- [x] `GOAL.md` — this file.
- [ ] Run `python3 self_test.py` alone in this folder after commit
  (HivemindOS runner writes `SELFTEST_OUTPUT.md`).
- [ ] Update `ARTIFACTS.md` only after a passing self-test run is
  logged post-commit; do not update it before then.

No command ran in the writing step that produced this commit; left
for owner/runner: confirm the post-commit result in
`SELFTEST_OUTPUT.md`, and only then log the real output in
ARTIFACTS.md.
