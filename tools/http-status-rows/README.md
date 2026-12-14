# http-status-rows

opportunity: none

Stdlib-only generator that emits one row per Python `http.HTTPStatus`
member: `code`, `name`, `phrase`, and `klass` (the status class,
e.g. `2xx`). Rows are sorted deterministically by `(code, name)`.
It can also `validate` a generated CSV/JSONL file against the live
`http.HTTPStatus`, and `summary` it (live or from a file) by class.

## Usage

~~~bash
python3 http_status_rows.py                          # CSV to stdout
python3 http_status_rows.py --format jsonl           # JSONL to stdout
python3 http_status_rows.py --out-dir out/           # http_status.csv + .jsonl
python3 http_status_rows.py --csv out.csv --jsonl out.jsonl
~~~

### Validate

~~~bash
python3 http_status_rows.py validate out/http_status.csv
python3 http_status_rows.py validate out/http_status.jsonl
python3 http_status_rows.py --validate out/http_status.csv
python3 http_status_rows.py validate data.txt --format jsonl
~~~

Validate compares every row to live `http.HTTPStatus` on
`code`/`name`/`phrase`/`klass` (identity by integer `code`). Exits
`0` all match, `1` mismatch (report lists `missing:`/`extra:`/
`duplicate:`/`mismatched:`/`error:` lines), `2` unreadable/bad args.

### Summary

~~~bash
python3 http_status_rows.py summary                    # live HTTPStatus
python3 http_status_rows.py summary out/http_status.csv
python3 http_status_rows.py summary out/http_status.jsonl --format json
python3 http_status_rows.py --summary out/http_status.csv --format json
python3 http_status_rows.py summary data.txt --input-format jsonl
~~~

Summary reports, deterministically: counts by class `1xx`..`5xx`
(always all five keys, in order) plus `other` for out-of-range `klass`
values; `total_rows`; `total_codes` (distinct integer codes);
`code_min`/`code_max` and `code_range` (`null`/`none` when no integer
codes). Text example:

~~~
summary live: total_rows=NN total_codes=NN code_range=100-511
1xx: n
2xx: n
3xx: n
4xx: n
5xx: n
other: 0
~~~

`--format json` prints one JSON object with keys `source`, `format`,
`total_rows`, `total_codes`, `code_min`, `code_max`, `code_range`,
`classes`, `other`. Summary counts the rows *as written* by their own
`klass` field -- a tampered `klass` moves a count (and `validate`,
by parity, reports that tamper as a mismatch; a missing row lowers
the totals). It does not validate. Exits `2` (message on stderr, no
summary) on unreadable or unparseable input.

Note: `--format` means the *input* format for `validate` (csv/jsonl)
but the *output* format for `summary` (text/json); summary's input
format override is `--input-format`.

Programmatic use:

~~~python
from http_status_rows import get_rows, rows_to_csv, rows_to_jsonl, klass_for
from http_status_rows import validate_file, format_report
from http_status_rows import summarize_rows, summarize_live, summarize_file, format_summary
rows = get_rows()
print(format_summary(summarize_live()))
summary, used, errors = summarize_file('out/http_status.csv')
print(summary['classes'], summary['code_range'], errors)
~~~

CSV columns: `code,name,phrase,klass`. JSONL: one JSON object per
line with the same keys, in that order.

## Self-test

~~~bash
python3 self_test.py
~~~

Proves (among generator/validate checks): row count matches live
members, unique codes, sorted order, class derivation, 200/404 rows,
CSV+JSONL round-trips, byte-identical regeneration, validate ok/
tampered/missing/extra fixtures with exit codes. Summary cases:
live summary totals/classes/range match an independent count of
`get_rows()`; CSV and JSONL fixture files give the same summary as
live (except source/format); text lines and `--format json` agree;
`--summary` alias works; a tampered-`klass` file moves the count and
fails validate (parity), a missing-row file lowers totals and fails
validate; missing and junk files exit 2 in both formats.

## Untested / limits

- Untested on Python versions other than the one running
  `self_test.py`: member set/phrases change between releases, so
  counts, range and phrases follow the running interpreter. A file
  generated under another version may legitimately differ.
- Summary uses each row's own `klass`; it does not derive class from
  `code` or cross-check fields. Use `validate` for that parity.
- Validate keys rows by `code` only; duplicate codes are reported,
  row order is not compared. Surplus CSV columns are ignored.
- `phrase` falls back to `description`, then title-cased name.
- No pass is claimed from the writing step: run `python3 self_test.py`
  folder-alone and read the real `SELFTEST_OUTPUT.md` beside this README.
