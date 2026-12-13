# http-status-rows

opportunity: none

Stdlib-only generator that emits one row per Python `http.HTTPStatus`
member: `code`, `name`, `phrase`, and `klass` (the status class,
e.g. `2xx`). Rows are sorted deterministically by `(code, name)`.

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

Programmatic use:

~~~python
from http_status_rows import get_rows, rows_to_csv, rows_to_jsonl, klass_for
rows = get_rows()          # [{'code': 200, 'name': 'OK', 'phrase': 'OK', 'klass': '2xx'}, ...]
print(rows_to_csv(rows))
print(rows_to_jsonl(rows))
print(klass_for(404))      # '4xx'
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
writes both files to a temp directory.

## Untested / limits

- Untested on Python versions other than the one running
  `self_test.py`: the member set and `phrase` texts of
  `http.HTTPStatus` change between releases (e.g. newer statuses
  are added), so row count and phrases follow the running
  interpreter, not a fixed snapshot.
- `phrase` falls back to `description`, then a title-cased member
  name, if a Python version does not expose `phrase`.
- No pass is claimed from the writing step: run `python3 self_test.py`
  folder-alone and read the real `SELFTEST_OUTPUT.md` written beside
  this README by that run.
