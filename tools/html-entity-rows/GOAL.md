# Goal

Build `tools/html-entity-rows/` (new, stdlib-only, offline):
`html_entity_rows.py` lists `html.entities.name2codepoint` sorted
by name, derives `codepoint`, `character` (chr), `is_ascii`, and
`hex`; optionally includes html5 entities via `--html5` (from
`html.entities.html5`, names verbatim). Emits CSV
(`name,codepoint,character,is_ascii,hex`) or JSON
`{count,entities}`, with CLI `--format csv|json`, `--prefix`,
`--output` (both `--flag value` and `--flag=value`), exit 0 on
success and 2 on usage/output errors.

## Tasks

- [x] `html_entity_rows.py` — `entity_names(html5=False)`,
  `derive(name, codepoint)`, `derive_html5(name, character)`,
  `build_rows(mapping=None, html5_mapping=None, prefix=None,
  html5=False)`, `render_csv`/`render_json`, `render(rows, fmt)`,
  CLI exit 0/2.
- [x] `self_test.py` — no-argument, no-network self-test using
  temp dirs; fake maps for exact checks plus adaptive
  real-interpreter and CLI checks; exits 0 only when all pass.
- [x] `README.md` — usage, examples, and untested limits.
- [x] `GOAL.md` — this file.
- [ ] Run `python3 self_test.py` alone in this folder after
  commit (HivemindOS runner writes `SELFTEST_OUTPUT.md`).
- [ ] Update `ARTIFACTS.md` only after a passing self-test run
  is logged post-commit; do not update it before then.

No command ran in the writing step that produced this commit;
left for owner/runner: confirm the post-commit result in
`SELFTEST_OUTPUT.md`, and only then log the real output in
ARTIFACTS.md.
