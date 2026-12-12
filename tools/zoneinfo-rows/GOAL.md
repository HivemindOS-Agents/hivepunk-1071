# Goal

Build `tools/zoneinfo-rows/` (new, stdlib-only, offline):
`zoneinfo_rows.py` lists `zoneinfo.available_timezones()`
sorted, derives `region` (prefix before `/`), `components`
count, and `is_utc` (UTC/GMT/UCT/Etc/UTC-style zones), emits
CSV (`zone,region,components,is_utc`) or JSON `{count,zones}`,
with CLI `--format csv|json`, `--prefix`/`--region` filters,
`--output` (both `--flag value` and `--flag=value`), exit 0 on
success and 2 on usage/output errors.

## Tasks

- [x] `zoneinfo_rows.py` — `zone_names()`, `derive(zone)`,
  `build_rows(zones=None, prefix=None, region=None)`,
  `render_csv`/`render_json`, `render(rows, fmt)`, CLI exit 0/2.
- [x] `self_test.py` — no-argument, no-network self-test using
  temp dirs; fake zone set for exact checks plus adaptive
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
