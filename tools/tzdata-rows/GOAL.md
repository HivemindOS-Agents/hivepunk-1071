# Goal

Build `tools/tzdata-rows/` (new, stdlib-only, offline):
`tzdata_rows.py` lists `zoneinfo.available_timezones()` sorted
by name, derives `region` as the first path segment (`UTC`
for bare `UTC`, null for other names without `/`), emits CSV
(`name,region`) or JSON `{count,rows}`, with `--prefix`,
`--region`, and `--exact` filters (AND-combined), `--format`,
and `--output` (both `--flag value` and `--flag=value`),
exit 0 on success and 2 on usage/output errors.

## Tasks

- [x] `tzdata_rows.py` — `build_rows(entries=None, prefix=None, region=None, exact=None)`, `filter_rows`, `derive_region`, `render_csv`/`render_json`, `render(rows, fmt)`, CLI exit 0/2.
- [x] `self_test.py` — no-argument, no-network self-test using temp dirs; fake entries for exact checks plus adaptive real-interpreter and CLI checks; exits 0 only when all pass.
- [x] `README.md` — usage, examples, and untested limits.
- [x] `GOAL.md` — this file.
- [ ] Run `python3 self_test.py` alone in this folder after commit (HivemindOS runner writes `SELFTEST_OUTPUT.md`).

No command ran in the writing step that produced this commit;
left for owner/runner: confirm the post-commit result in `SELFTEST_OUTPUT.md`.
