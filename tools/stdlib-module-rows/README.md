# stdlib-module-rows

opportunity: opp-1071-407

Stdlib-only, offline Python tool that lists the running
interpreter's top-level standard library modules, sorted by
name, and emits rows as CSV or JSON.

Columns:

- `name` — top-level module name, e.g. `json`
- `is_package` — `true` when the module's spec has
  `submodule_search_locations` (a package), `false` when it
  is a plain module/builtin, empty/`null` when not
  determinable without importing it. Determined with
  `importlib.util.find_spec`; the module is never imported.

CSV columns are `name,is_package`; JSON is
`{"count": N, "rows": [rows...]}` with the same fields.

Source of names: `sys.stdlib_module_names` (Python 3.10+),
else the `stdlib_module_names` backport module if importable,
else top-level names scanned from the stdlib directory.

## Usage

~~~
python3 stdlib_module_rows.py [--format csv|json] [--prefix PREFIX] [--package-only] [--output PATH]
python3 stdlib_module_rows.py --format json --output modules.json
python3 stdlib_module_rows.py --prefix json --package-only
~~~

- `--format csv|json` — default `csv`. Also `--format=json`.
- `--prefix PREFIX` — keep only names starting with `PREFIX`,
  case-sensitively. Also `--prefix=json`.
- `--package-only` — keep only rows with `is_package` true.
  Also `--package-only=true`; `--package-only=false` disables.
- `--output PATH` — write to a file (UTF-8) instead of stdout.

Exit `0` on success, `2` on usage errors or unwritable output.

Example CSV output (abbreviated; exact rows vary by interpreter):

~~~
name,is_package
json,true
os,false
sys,false
~~~

Example JSON output (real output is indented, sorted keys):

~~~
{"count": 1, "rows": [{"is_package": true, "name": "json"}]}
~~~

## Self-test

~~~
python3 self_test.py
~~~

Run alone with no arguments and no network. It uses temp dirs
for CLI output files, checks sorting, `is_package` derivation
and prefix/package-only filtering with injected fake entries
(mapping, pairs, dicts) for exact determinism, plus adaptive
real-interpreter checks against `sys.stdlib_module_names`,
CSV/JSON shapes, and CLI exit codes 0/2 (both `--flag value`
and `--flag=value`). It exits 0 only when all checks pass.

## Untested limits

- Output reflects the running interpreter: module sets differ
  across Python versions/platforms, and frozen/builtin or
  otherwise hard-to-spec modules may report `is_package`
  empty/`null`.
- `is_package` comes from `find_spec` locators only; it does
  not import the module and does not detect packages that
  only become visible via custom import hooks after import.
- The filesystem-scan fallback (pre-3.10 without the backport
  installed) is approximate and untested on such interpreters.
- No descriptions/docstrings are included, to keep output
  identical for a given interpreter.
- No run was executed in the writing step that produced this
  commit; the real result is HivemindOS's post-commit
  `SELFTEST_OUTPUT.md`.
