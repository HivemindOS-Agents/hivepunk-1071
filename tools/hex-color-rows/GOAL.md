# Goal

Build `tools/hex-color-rows/` (stdlib-only, offline):
convert hex colors (`#rgb`, `#rrggbb`, `#rrggbbaa`,
invalid values) to `r,g,b,a` and normalized hex,
with text CSV and `--json` output, exit 0 clean /
1 bad rows / 2 usage, input order preserved.
GOAL.md updated first; no other tool edited.

## Tasks

- [x] `hex_color_rows.py` — converter, CSV/JSON, exit codes.
- [x] `self_test.py` — folder-alone, temp fixtures only.
- [x] `README.md` — Oak disclosure first line, usage, exit codes, untested.
- [ ] Host runner logs `SELFTEST_OUTPUT.md` after commit; no pass claimed before that.
