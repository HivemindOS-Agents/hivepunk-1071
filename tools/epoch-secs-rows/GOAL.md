# Goal

Build `tools/epoch-secs-rows/` (stdlib-only, offline):
convert epoch seconds/milliseconds (integers/floats),
ISO8601 UTC with `Z`/`+00:00`, and invalid values
to/from integer epoch seconds, with text CSV and
`--json` output, exit 0 clean / 1 bad rows / 2 usage,
input order preserved. GOAL.md updated first; no other
tool edited.

## Tasks

- [x] `epoch_secs_rows.py` — converter, CSV/JSON, exit codes.
- [x] `self_test.py` — folder-alone, temp fixtures only.
- [x] `README.md` — Oak disclosure first line, usage, exit codes, untested.
- [ ] Host runner logs `SELFTEST_OUTPUT.md` after commit; no pass claimed before that.
