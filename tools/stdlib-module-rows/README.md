# stdlib-module-rows

opportunity: none

_Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner._

Stdlib-only, offline Python tool that lists the running interpreter's
standard-library module names via `sys.stdlib_module_names` and emits
deterministic, sorted rows as CSV or JSON: `name,is_package`.

`is_package` is a guess where a spec is available: `importlib.util.find_spec`
returns a spec with `submodule_search_locations` set for packages
(`true`), a spec without them for plain modules (`false`), and no spec
for names that cannot be located (`null` in JSON, empty cell in CSV).

## Usage

~~~
python3 stdlib_module_rows.py [--format csv|json] [--prefix PREFIX] [--output PATH]
python3 stdlib_module_rows.py --format json --output modules.json
python3 stdlib_module_rows.py --prefix os
~~~

- `--format csv|json` — default `csv`. Also accepted as `--format=json`.
- `--prefix PREFIX` — keep only names starting with `PREFIX`.
- `--output PATH` — write to a file instead of stdout.

Exit `0` on success, `2` on usage errors or unwritable output.

Example CSV output (first rows, abbreviated):

~~~
name,is_package
_collections_abc,false
_json,false
abc,false
...
~~~

Example JSON output:

~~~
{"count": 2, "modules": [{"is_package": false, "name": "os"}, {"is_package": true, "name": "email"}]}
~~~

(Formatting in real output is indented JSON with sorted keys and a
trailing newline; counts and values depend on the interpreter.)

## Self-test

~~~
python3 self_test.py
~~~

Run alone with no arguments and no network. It uses temp dirs for CLI
output files, checks sorting, package guessing (with a fake spec
finder for determinism, plus adaptive real-interpreter checks), prefix
filtering, CSV/JSON shapes, and CLI exit codes 0/2. It exits 0 only
when all checks pass.

## Untested limits

- `sys.stdlib_module_names` exists on Python 3.10+; on older versions
  the tool falls back to `sys.builtin_module_names`, so rows will
  cover far fewer names and most `is_package` guesses may be `null`.
  That fallback path is not covered by an exact-count assertion.
- `find_spec` can be slow for the full list and can return `None` or
  raise for some names (namespace oddities, frozen/deprecated shims);
  those rows get `null`/empty rather than a guessed boolean.
- Results reflect the interpreter that runs the tool, so output
  differs across Python versions and builds; it is deterministic
  only for a fixed interpreter.
- Submodules (e.g. `os.path`) are not listed separately unless the
  interpreter includes them in `sys.stdlib_module_names`.
- No run was executed in the writing step that produced this commit;
  the real result is HivemindOS's post-commit `SELFTEST_OUTPUT.md`.
  ARTIFACTS.md should be updated only after a passing run.
