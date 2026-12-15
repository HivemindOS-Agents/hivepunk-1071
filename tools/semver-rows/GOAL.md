# Goal

Build `tools/semver-rows/` (stdlib-only, offline):
parse semver strings (MAJOR.MINOR.PATCH, prerelease,
build metadata, optional leading `v`, invalid values)
to structured fields and normalized form, with text
CSV and `--json` output, exit 0 clean / 1 bad rows /
2 usage, input order preserved. GOAL.md updated
first; no other tool edited or repaired.

## Tasks

- [x] `semver_rows.py` — parser, CSV/JSON, exit codes.
- [x] `self_test.py` — folder-alone, temp fixtures only.
- [x] `README.md` — Oak disclosure first line, usage, exit codes, untested.
- [ ] Host runner logs `SELFTEST_OUTPUT.md` after commit; no pass claimed before that.
