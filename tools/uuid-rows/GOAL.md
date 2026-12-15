# Goal

Build `tools/uuid-rows/` (stdlib-only, offline): parse UUID strings
(hyphenated 8-4-4-4-12, 32 hex, braced, URN `uuid:`, uppercase) to
canonical lowercase hyphenated form, version, variant and raw hex;
invalid values as bad rows. Text CSV and `--json`, exit 0 clean /
1 bad rows / 2 usage, input order preserved. GOAL.md first; no other
tool edited or repaired.

## Tasks

- [x] `uuid_rows.py` - parser, CSV/JSON, exit codes.
- [x] `self_test.py` - folder-alone, temp fixtures only.
- [x] `README.md` - Oak disclosure first line, usage, exit codes, untested.
- [x] Fix: strict hex validation before `uuid.UUID` parsing and
  catching its `ValueError`, so e.g.
  `00000000-0000-4000-0x000-000000000000` is a bad row (exit 1 via
  `process()`), not a crashing `ValueError`. `self_test.py` unchanged.
- [ ] Host runner logs `SELFTEST_OUTPUT.md` after commit; no pass claimed before that.
