# csv-schema-check

opportunity: opp-1071-319

Offline, stdlib-only CSV schema checker. It reads
CSV files and reports, as file:line findings,
rows whose column count differs from the header,
duplicate or empty header names, blank rows, an
empty file or blank first row (missing header),
and unreadable or unparseable files. No network;
read-only.

## Use

~~~text
python3 csv_schema_check.py FILE [FILE...] [--json]
python3 self_test.py; echo exit=$?
~~~

What it checks, per file, in file order:

- Header: the first non-blank row. An empty header
  cell is an `empty_header` finding (column number
  in the detail); a repeated name, compared after
  stripping surrounding whitespace, is a
  `duplicate_header` finding naming both columns.
  An empty file, or a blank first row, is a
  `missing_header` finding.
- Data rows: a row that is empty, or whose cells
  are all empty/whitespace, is a `blank_row`
  finding and is not counted as a data row.
  Any other row whose field count differs from
  the header is a `column_count` finding showing
  expected and found counts and the row.
- Unreadable (for example missing) files are an
  `unreadable` finding; invalid UTF-8 or a CSV
  parse failure mid-file is a `parse_error`
  finding. Neither aborts the other files.

Parsing uses Python's `csv` module, so quoted
commas and quoted newlines inside a field are
one field. Files are read as UTF-8 with a byte
order mark unwrapped (`utf-8-sig`). Line numbers
are the physical line on which the row ends.

Text output is one line per finding plus a
per-file summary and a total:

~~~text
FILE:LINE: STATUS: detail
FILE: ok | finding(s), N data row(s), M finding(s)
checked K file(s), M finding(s)
~~~

With `--json` the same data is printed as one
JSON object: `ok`, `file_count`,
`finding_count`, and `files`, each with `file`,
`ok`, `header`, `row_count` and `findings`
(`line`, `status`, `detail`).

Exit codes: 0 = every file clean, 1 = any finding,
including an unreadable or unparseable file,
2 = usage error (no files, unknown flag, or
`--json` given twice).

Library use: `check_csv(path)` returns one file's
result dict (raising `ValueError` only for a bad
path argument); `check_files(paths)` aggregates;
`format_result(aggregate)` formats text output.

Example (from this folder, unedited):

~~~text
python3 csv_schema_check.py data.csv [--json]; echo exit=$?
python3 self_test.py; echo exit=$?
~~~

## Untested / not confirmed

- UNRUN locally in the step that wrote this tool:
  no command above has been run here and no pass
  is claimed. The self-test is designed to run
  offline with temp-dir fixtures only, but that
  is unconfirmed until the owner runs it and
  pastes exact stdout/exit.
- Delimiter and quoting dialect is the csv module
  default (comma, double-quote). Files with a
  different delimiter, escapes or embedded NUL
  bytes may be misread; that was not tried here.
- Very large files are read row by row, but no
  timing or memory run was done in this step.
- A row of only empty cells (for example `,,`)
  is reported as `blank_row` even when its count
  matches the header; confirm that matches the
  owner's intent before relying on it.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited
in this folder and paste exact stdout/exit. Then
run it against one clean and one messy CSV of
your own and confirm the findings and exit code
match your own reading before relying on it.
