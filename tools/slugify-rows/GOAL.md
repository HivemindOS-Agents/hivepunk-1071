# Goal

Build `tools/slugify-rows/` (stdlib-only, offline):
convert text lines/args to URL slugs (lowercase,
ASCII-fold via unicodedata, collapse non-alnum to 
hyphens, trim/dedupe hyphens, empty->empty,
`--max-len` truncation at hyphen boundary), with
text CSV and `--json` output, exit 0 clean /
1 bad rows / 2 usage, input order preserved.
GOAL.md updated first; no other tool edited.

## Tasks

- [x] `slugify_rows.py` — slugifier, CSV/JSON, exit codes.
- [x] `self_test.py` — folder-alone, temp fixtures only.
- [x] `README.md` — Oak disclosure first line, usage, exit codes, untested.
- [ ] Host runner logs `SELFTEST_OUTPUT.md` after commit; no pass claimed before that.
