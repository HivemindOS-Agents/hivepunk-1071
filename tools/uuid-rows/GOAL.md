# Goal

Build/fix `tools/uuid-rows/` (stdlib-only, offline): parse UUID strings
(hyphenated 8-4-4-4-12, 32 hex, braced, URN `uuid:`, uppercase) to
canonical lowercase hyphenated form, version, variant and raw hex;
invalid values as bad rows. Text CSV and `--json`, exit 0 clean /
1 bad rows / 2 usage, input order preserved.

## Tasks

- [x] `uuid_rows.py` - parser, CSV/JSON, exit codes.
- [x] `self_test.py` - folder-alone, temp fixtures only.
- [x] `README.md` - Oak disclosure first line, usage, exit codes, untested.
- [x] Fix: manual hex validation replaces `uuid.UUID` — strip
  optional braces only, require 32 hex digits or 8-4-4-4-12 hex
  groups via `int(...,16)` check, derive version/variant from
  validated hex digits, so e.g.
  `00000000-0000-4000-0x000-000000000000` is a bad row
  (exit 1 via `process()`), not a crashing `ValueError`.
- [x] Fix self-test fixtures: variant table used `%sx000` (literal
  non-hex `x`, 5-char group) instead of `%s000`; truncated
  trailing-space entry was wrongly parsed as valid. Both corrected
  in `self_test.py`; implementation unchanged.
- [x] Fix self-test CLI fixture after host runner failure at line 51:
  `{550e8400-e29b-11d4-9716-446655440000}` has variant digit `9`,
  i.e. `rfc4122` (8-b), not `ncs` (0-7) as asserted. Changed fixture
  to `0716` (digit `0` = `ncs`, version digit still `1`); implementation
  unchanged and correct.
- [ ] Host runner logs `SELFTEST_OUTPUT.md` after commit; no pass claimed before that.
