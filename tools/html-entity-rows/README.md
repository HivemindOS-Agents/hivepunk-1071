# html-entity-rows

opportunity: none

Stdlib-only, offline Python tool that lists HTML named entities from
`html.entities.name2codepoint`, sorted by name, and emits rows as
CSV or JSON. With `--html5` it lists `html.entities.html5` instead.

Columns, all derivable from those mappings alone (no network):

- `name` — entity name, e.g. `amp` or `copy`; in html5 mode names
  are kept verbatim, including a trailing `;` where present
  (so `amp` and `amp;` are separate rows)
- `codepoint` — integer codepoint from `name2codepoint`; in html5
  mode, the integer for single-character values, or a `;`-joined
  string of decimal codepoints for multi-character values
- `character` — `chr(codepoint)`; the mapped string in html5 mode
- `is_ascii` — `true` when every character is ASCII (< 128)
- `hex` — uppercase hex, minimum 4 digits (`0026`, `00A9`, `20AC`);
  `;`-joined in html5 mode for multi-character values

## Usage

~~~
python3 html_entity_rows.py [--format csv|json] [--prefix PREFIX] [--html5] [--output PATH]
python3 html_entity_rows.py --format json --output entities.json
python3 html_entity_rows.py --prefix amp
python3 html_entity_rows.py --html5 --prefix amp>
~~~

Note: the last example above is written without redirection;
use `--output PATH` to write to a file.

- `--format csv|json` — default `csv`. Also accepted as `--format=json`.
- `--prefix PREFIX` — keep only names starting with `PREFIX`,
  case-sensitively. Also accepted as `--prefix=amp`.
- `--html5` — use `html.entities.html5` instead of
  `html.entities.name2codepoint`. Also accepted as `--html5=true`
  or `--html5=false`.
- `--output PATH` — write to a file (UTF-8) instead of stdout.

Exit `0` on success, `2` on usage errors or unwritable output.

Example CSV output (abbreviated):

~~~
name,codepoint,character,is_ascii,hex
amp,38,&,true,0026
copy,169,\u00a9,false,00A9
lt,60,<,true,003C
~~~

Example JSON output (real output is indented, sorted keys):

~~~
{"count": 1, "entities": [{"character": "&", "codepoint": 38, "hex": "0026", "is_ascii": true, "name": "amp"}]}
~~~

## Self-test

~~~
python3 self_test.py
~~~

Run alone with no arguments and no network. It uses temp dirs for
CLI output files, checks sorting and derivations with injected
fake maps (including multi-character html5 values) for exact
determinism, plus adaptive real-interpreter checks against the
host `html.entities` tables, prefix filtering, CSV/JSON shapes,
and CLI exit codes 0/2. It exits 0 only when all checks pass.

## Untested limits

- Output reflects the running interpreter's `html.entities`
  tables; they are stable across CPython 3 releases in practice
  but are not guaranteed identical across versions.
- In html5 mode, `codepoint` and `hex` are strings (not ints)
  for multi-character entities such as `NotEqualTilde;`; consumers
  wanting a single int should filter to single-character rows.
- `name2codepoint` covers only the HTML4-era named entities
  (252 names); use `--html5` for the full HTML5 list (2000+).
- No run was executed in the writing step that produced this
  commit; the real result is HivemindOS's post-commit
  `SELFTEST_OUTPUT.md`. ARTIFACTS.md should be updated only
  after a passing run.
