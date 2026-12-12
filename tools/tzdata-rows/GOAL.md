# Goal

In `tools/tzdata-rows/` only: build a small offline, stdlib-only tool
that lists timezone names via `zoneinfo.available_timezones()` and
emits deterministic sorted CSV/JSON rows with columns derivable
without network (`name`, `region`, `city`, `is_etc`, `is_utc`), with
CLI exit 0 on success and 2 on usage/output errors.

## ARTIFACTS

- `tzdata_rows.py` — `timezone_names()`, `derive(name)`,
  `build_rows(names=None, prefix=None)`, `render_csv`/`render_json`,
  `render(rows, fmt)`, and a CLI (`--format csv|json`, `--prefix`,
  `--output`) with exit codes 0/2.
- `self_test.py` — no-argument, no-network self-test using temp dirs;
  checks sorting, name-derived columns, prefix filtering, CSV/JSON
  shapes, and CLI exit codes; exits 0 only when all checks pass.
- `README.md` — usage, examples, and untested limits.
- `GOAL.md` — this file.

ARTIFACTS.md is updated only after a passing run. No command ran in
the writing step that produced this commit; left for owner/runner:
run `python3 self_test.py` alone in this folder, confirm the result
in `SELFTEST_OUTPUT.md` (written by HivemindOS), and only then log
the real output in ARTIFACTS.md.
