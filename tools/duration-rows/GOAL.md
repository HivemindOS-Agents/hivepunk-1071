# Goal

Build `tools/duration-rows/` (stdlib-only, offline):
parse ISO-8601 durations (PT1H30M, P1DT2H, PT45S,
P2W, fractional seconds, invalid/negative variants)
to `total_seconds` and normalized components, with
text CSV and `--json` output, exit 0 clean /
1 bad rows / 2 usage, input order preserved.
GOAL.md updated first; no other tool edited or
repaired.

## Tasks

- [x] `duration_rows.py` — parser, CSV/JSON, exit codes.
- [x] `self_test.py` — folder-alone, temp fixtures only.
- [x] `README.md` — Oak disclosure first line, usage, exit codes, untested.
- [x] Fix: `--text` accepts values starting with `-`
  (e.g. `-PT1H`) and empty `--text=` handled as
  tested, via argv preprocessing to `--text=VALUE`;
  bare `--text` remains exit 2. `self_test.py`
  unchanged.
- [ ] Host runner logs `SELFTEST_OUTPUT.md` after commit; no pass claimed before that.
