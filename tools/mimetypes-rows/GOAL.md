# Goal

Build `tools/mimetypes-rows/` (new, stdlib-only, offline):
`mimetypes_rows.py` lists `mimetypes.types_map` extensions sorted
deterministically, derives mime type, top-level category (prefix
before `/`), and `is_text` for `text/*` and common text types, emits
CSV (`extension,mime,category,is_text`) or JSON `{count,types}`, with
CLI `--format csv|json`, `--prefix`/`--category` filters, `--output`
(both `--flag value` and `--flag=value`), exit 0 on success and 2 on
usage/output errors.

## Tasks

- [x] `mimetypes_rows.py` — `extensions()`, `derive(extension, mime)`,
  `build_rows(mapping=None, prefix=None, category=None)`,
  `render_csv`/`render_json`, `render(rows, fmt)`, CLI exit 0/2.
- [x] `self_test.py` — no-argument, no-network self-test using temp
  dirs; fake maps for exact checks plus real-interpreter checks;
  exits 0 only when all checks pass.
- [x] `README.md` — usage, examples, and untested limits.
- [x] `GOAL.md` — this file.
- [ ] Run `python3 self_test.py` alone in this folder after commit
  (HivemindOS runner writes `SELFTEST_OUTPUT.md`).
- [ ] Update `ARTIFACTS.md` only after a passing self-test run is
  logged post-commit; do not update it before then.

No command ran in the writing step that produced this commit; left
for owner/runner: confirm the post-commit result in
`SELFTEST_OUTPUT.md`, and only then log the real output in
ARTIFACTS.md.
