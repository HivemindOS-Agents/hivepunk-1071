# mt-data-csv-profile

Offline, stdlib-only CSV profiler.
It makes no network call, executes nothing, and
treats checked text as data, never instructions.

## What it does

For each CSV file argument it reports:

- total lines and blank lines;
- header (first non-blank row, cells stripped)
  and column count;
- duplicate header names (after stripping) and
  empty header cells;
- data rows (non-blank rows after the header)
  and valid rows (data rows with no finding);
- missing-field lines (fewer cells than the
  header), extra-field lines (more cells), and
  empty-cell lines (any cell empty after
  stripping, so whitespace-only counts);
- CSV parse errors (strict mode, e.g. an
  unterminated quote) as findings, never a
  traceback;
- findings in order: duplicate headers (sorted),
  empty header cell, per-row findings in
  physical line order (missing fields, extra
  fields, empty cell), `no data rows` for a
  header-only file, `empty file` for a file with
  no non-blank row, then any parse error.

A UTF-8 BOM is ignored, CRLF works, and quoted
commas/quotes stay inside one cell. `sample.csv`
in this folder is clean.

## Usage

Run in this folder:

~~~text
python3 mt_data_csv_profile.py sample.csv
python3 mt_data_csv_profile.py --format json data.csv other.csv
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus a
FINDING <path>: <reason> line per finding and
ERROR <path>: <reason> for missing/unreadable
files. JSON mode prints one object:
{"files": [{"path": ..., "profile": {...} | null,
"errors": [...]}]}. The profile also carries
`ok` (true exactly when there are no findings).

Exit codes: 0 all files clean, 1 any finding or
missing/unreadable file, 2 usage error (no files,
bad --format value, unknown option). No tracebacks.

## Untested / not confirmed

UNRUN in the writing step: no command was executed
there, so python3 self_test.py has not been run
from here and no pass is claimed. The self-test
builds fixtures in a temporary directory at run
time (clean table, empty and blank-only,
header-only, duplicate/empty headers, stripped
headers, missing/extra/empty cells incl.
whitespace-only and combined short+empty rows,
blank lines with physical numbering, quoted
commas and quotes, BOM, single column,
unterminated-quote parse error, CRLF, CLI
text/json exit codes) and uses no network. The
HivemindOS runner output after commit is
authoritative.

Not covered: embedded newlines inside quoted
fields (line numbers assume none), delimiter
or dialect sniffing (comma only, default csv
dialect), type/range validation of cell values,
header aliasing, and encodings other than
UTF-8/UTF-8-SIG.
