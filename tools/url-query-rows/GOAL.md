# Goal

Build `tools/url-query-rows/` (stdlib-only, offline):
parse query strings / URLs from lines, stdin, or
`--text` args into decoded `key,value` pairs, with
text CSV and `--json` output, exit 0 clean /
1 bad rows / 2 usage, input order preserved.
Handle percent-decoding, `+` as space in query
values, repeated keys, fragment stripping, missing
`=` as empty value, and invalid percent escapes
as bad rows. GOAL.md updated first; no other tool
edited.

## Tasks

- [x] `url_query_rows.py` — parser, CSV/JSON, exit codes.
- [x] `self_test.py` — folder-alone, temp fixtures only.
- [x] `README.md` — Oak disclosure first line, usage, exit codes, untested.
- [x] Fix: scheme URL with no `?` is a bad row, not a flag pair.
- [ ] Host runner logs `SELFTEST_OUTPUT.md` after commit; no pass claimed before that.
