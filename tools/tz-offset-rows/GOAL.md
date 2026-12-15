# Goal

Build/fix `tools/tz-offset-rows/` (stdlib-only, offline): parse
timezone offset strings (`Z`, `+05:30`, `-0800`, `+05`,
`UTC+05:30`) to canonical `±HH:MM`, `total_seconds`,
`total_minutes`, sign and magnitude hours/minutes; invalid
values as bad rows. Text CSV and `--json`, exit 0 clean /
1 bad rows / 2 usage, input order preserved. Work in this
folder only; no other tool edited.

## Tasks

- [x] `tz_offset_rows.py` - parser, CSV/JSON, exit codes.
- [x] `self_test.py` - folder-alone, temp fixtures only.
- [x] `README.md` - Oak disclosure first line, usage, exit codes, untested.
- [ ] Host runner logs `SELFTEST_OUTPUT.md` after commit; no pass claimed before that.
