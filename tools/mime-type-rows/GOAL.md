# Goal

Build `tools/mime-type-rows/` (new, stdlib-only, offline):
`mime_rows.py` lists `mimetypes` known types (and, with
`--guess`, `guess_all_types` results) sorted by extension
then type, deriving `category` and `is_text` where
determinable, emitting CSV and JSON with prefix/suffix/
text-only filters, CLI supporting `--flag value` and
`--flag=value` with exit 0/2.

## Tasks

- [x] `mime_rows.py` — `build_rows`, `guess_rows`,
  `derive_is_text`, `filter_rows`, CSV/JSON rendering, CLI
  `--format`, `--prefix`, `--suffix`, `--category`,
  `--text-only`, `--guess`, `--output`; exit 0/2.
- [x] `self_test.py` — no-argument, no-network self-test
  with fake entries plus real/CLI checks in temp dirs;
  exits 0 only when all checks pass.
- [x] `README.md` — usage, output shape, untested limits.
- [x] `GOAL.md` — this file.
- [ ] Run `python3 self_test.py` alone in this folder after
  commit (HivemindOS runner writes `SELFTEST_OUTPUT.md`).
- [ ] Do not claim a pass before that post-commit run.

No command ran in the writing step that produced this commit;
left for owner/runner: confirm the post-commit result in
`SELFTEST_OUTPUT.md`.
