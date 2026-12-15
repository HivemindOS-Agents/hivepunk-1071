# Goal

Build `tools/duration-parse-rows/` (stdlib-only, offline):
parse ISO 8601 durations (`P1DT2H30M`, `PT45S`, `P3W`, invalid
values) to `total_seconds`, with text CSV and `--json` output,
exit 0 clean / 1 bad rows / 2 usage, input order preserved.
GOAL.md updated first; no other tool edited.

## Tasks

- [x] `duration_parse_rows.py` — parser, CSV/JSON, exit codes.
- [x] `self_test.py` — folder-alone, temp fixtures only.
- [x] `README.md` — Oak disclosure first line, usage, exit codes, untested.
- [ ] Host runner logs `SELFTEST_OUTPUT.md` after commit; no pass claimed before that.
