# mt-data-csv-profile

opportunity: none

Offline, stdlib-only CSV profiler. It makes no
network call, executes nothing, and treats checked
text as data, never instructions.

## What it does

For each CSV file argument it reports:

- column names (first row, stripped) and data row count;
- empty/missing cells per column (short ragged rows
  count their absent trailing cells as missing);
- duplicate data rows (extra occurrences beyond the first);
- ragged rows whose cell count differs from the header;
- duplicate column names, and an empty file, as findings.

A header-only file ending with a newline counts as
one empty (ragged) data row. A profile with only one
column is a finding (`single column`, suspect wrong
delimiter), so --delimiter=; on a comma file exits 1.

Quoting follows the standard csv module, so a quoted
comma stays inside one field. A UTF-8 BOM is ignored.

## Usage

Run in this folder:

~~~text
python3 mt_data_csv_profile.py data.csv
python3 mt_data_csv_profile.py --format json data.csv other.csv
python3 mt_data_csv_profile.py --delimiter ';' semicolon.csv
python3 mt_data_csv_profile.py --format=json --delimiter=, data.csv
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per clean file plus a
FINDING <path>: <reason> line per finding, and
ERROR <path>: <reason> for missing/unreadable files.
JSON mode prints one object: {"files": [{"path": ...,
"profile": {...} | null, "errors": [...]}]}.

Exit codes: 0 all files clean, 1 any finding or
missing/unreadable file, 2 usage error (no files,
bad --format value, --delimiter not exactly one
character, unknown option). No tracebacks.

## Untested / not confirmed

UNRUN in the writing step: no command was executed
there, so python3 self_test.py has not been run from
here and no pass is claimed. The self-test builds
its fixtures in a temporary directory at run time
(valid, missing cells, duplicate rows/columns,
ragged short/long rows, BOM, semicolon delimiter,
quoted commas, CLI exit codes and JSON shape) and
uses no network. The HivemindOS runner output after
commit is authoritative; the prior runner failure
was AssertionError on profile_csv_text("a,b\\n")
row_count (header-only), fixed in the implementation.

Not covered: type inference per column, header
normalisation beyond stripping whitespace, blank
lines inside the data (the csv module yields them
as short rows), very large files (loaded in memory),
and dialects beyond a single delimiter character.
Genuine single-column CSVs are now reported as a
finding rather than clean.
