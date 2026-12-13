# Goal

Build `tools/stdlib-module-rows/` (new, stdlib-only, offline):
`stdlib_module_rows.py` lists Python stdlib top-level modules
(`sys.stdlib_module_names`, with documented fallbacks) sorted
by name, derives `is_package` via `importlib.util.find_spec`
where determinable, emits CSV (`name,is_package`) or JSON
`{count,rows}`, with `--prefix` and `--package-only` filters,
`--format`/`--output`, both `--flag value` and `--flag=value`,
exit 0 on success and 2 on usage/output errors.

## Tasks

- [x] `stdlib_module_rows.py` — `module_names()`, `derive_is_package(name)`,
  `build_rows(entries=None, packages=None, prefix=None, package_only=False)`,
  `filter_rows`, `render_csv`/`render_json`, `render(rows, fmt)`, CLI exit 0/2.
- [x] `self_test.py` — no-argument, no-network self-test using
  temp dirs; fake entries for exact checks plus adaptive
  real-interpreter and CLI checks; exits 0 only when all pass.
- [x] `README.md` — usage, examples, and untested limits.
- [x] `GOAL.md` — this file.
- [ ] Run `python3 self_test.py` alone in this folder after commit
  (HivemindOS runner writes `SELFTEST_OUTPUT.md`).

No command ran in the writing step that produced this commit;
left for owner/runner: confirm the post-commit result in
`SELFTEST_OUTPUT.md`.
