# Goal

Build `tools/byte-size-rows/` (stdlib-only, offline):
parse/format human byte sizes (`B`, `KiB`/`KB`, `MiB`/`MB`,
`GiB`/`GB` incl. decimals and plain integers, invalid values)
to integer bytes, with text CSV and `--json` output,
exit 0 clean / 1 bad rows / 2 usage, input order preserved.
GOAL.md updated first; no other tool edited.

## Tasks

- [x] `byte_size_rows.py` — parser/formatter, CSV/JSON, exit codes.
- [x] `self_test.py` — folder-alone, temp fixtures only.
- [x] `README.md` — Oak disclosure first line, usage, exit codes, untested.
- [ ] Host runner logs `SELFTEST_OUTPUT.md` after commit; no pass claimed before that.
