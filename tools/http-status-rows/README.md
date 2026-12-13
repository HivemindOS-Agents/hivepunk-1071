# http-status-rows

opportunity: none

Stdlib-only generator that emits one row per Python `http.HTTPStatus`
member: `code`, `name`, `phrase`, and `klass` (the status class,
e.g. `2xx`). Rows are sorted deterministically by `(code, name)`.
It can also `validate` a generated CSV/JSONL file against the live
`http.HTTPStatus` of the running interpreter.

## Usage

~~~bash
# CSV to stdout (default)
python3 http_status_rows.py

# JSONL to stdout
python3 http_status_rows.py --format jsonl

# Write files
python3 http_status_rows.py --out-dir out/          # http_status.csv + http_status.jsonl
python3 http_status_rows.py --csv out.csv --jsonl out.jsonl
~~~

### Validate

~~~
python3 http_status_rows.py validate out/http_status.csv
python3 http_status_rows.py validate out/http_status.jsonl
python3 http_status_rows.py --validate out/http_status.csv   # same thing
python3 http_status_rows.py validate data.txt --format jsonl # force format
~~~

Validate reads CSV or JSONL (detected from the `.csv`/`.jsonl`
extension, else from the first non-empty line; `--format` overrides),
then compares every row to the live `http.HTTPStatus` on
`code`/`name`/`phrase`/`klass`. Row identity is by integer `code`.
It prints a report and exits:

- `0` — every row matches, nothing missing/extra/duplicate;
- `1` — mismatch: the report lists `missing:` codes,
  `extra:` codes, `duplicate:` codes, `mismatched:` field
  differences (`expected=... got=...`), and parse `error:` lines
  (bad JSON/CSV lines, missing columns/fields, non-integer codes);
- `2` — the file could not be read, or the validate arguments are bad.

A passing report looks like:

~~~
validate out/http_status.csv: OK (NN rows match live http.HTTPStatus)
~~~

Programmatic use:

~~~python
from http_status_rows import get_rows, rows_to_csv, rows_to_jsonl, klass_for
from http_status_rows import read_rows, validate_rows, validate_file, format_report
rows = get_rows()          # [{'code': 200, 'name': 'OK', 'phrase': 'OK', 'klass': '2xx'}, ...]
print(rows_to_csv(rows))
print(rows_to_jsonl(rows))
print(klass_for(404))      # '4xx'
report, fmt = validate_file('out/http_status.csv')
print(format_report(report))   # ... and check report['ok']
~~~

CSV columns: `code,name,phrase,klass`. JSONL: one JSON object per
line with the same keys, in that order.

## Self-test

~~~bash
python3 self_test.py
~~~

Proves: row count matches the live `http.HTTPStatus` member count,
codes are unique, output is sorted by `(code, name)`, class labels
derive correctly (`code // 100`), known rows (200 OK / 2xx,
404 Not Found / 4xx) are present, CSV and JSONL round-trip to the
same rows, repeated generation is byte-identical, and the CLI
writes both files to a temp directory. Validate cases (fixture files
built in a temp dir from the live rows): ok CSV and ok JSONL pass
with exit 0; a tampered phrase, a missing row, and an extra bogus
row each fail with exit 1 and name the offending code/field; unit
checks also cover tampered `klass` and a duplicated code.

## Untested / limits

- Untested on Python versions other than the one running
  `self_test.py`: the member set and `phrase` texts of
  `http.HTTPStatus` change between releases (e.g. newer statuses
  are added), so row count and phrases follow the running
  interpreter, not a fixed snapshot. Validate likewise compares
  against the running interpreter, so a file generated under a
  different Python version may legitimately report missing/extra
  rows.
- Validate keys rows by `code` only: a second row reusing a code is
  reported as `duplicate` even if its other fields differ, and a
  file that reorders rows but is otherwise correct still passes
  (order is not compared).
- Surplus CSV columns are ignored; a wrong `klass` or `phrase` is a
  mismatch, not a silent fix-up.
- `phrase` falls back to `description`, then a title-cased member
  name, if a Python version does not expose `phrase`.
- No pass is claimed from the writing step: run `python3 self_test.py`
  folder-alone and read the real `SELFTEST_OUTPUT.md` written beside
  this README by that run.
