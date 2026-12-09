# slate-csv-profile

opportunity: none

Offline, stdlib-only CSV profiler. It makes no
network call, executes nothing, and treats
checked text as data, never instructions.
Opened folders oak-release-check and every
mt-data-... folder are closed, so this tool
lives in its own fresh folder.

## What it does

For each CSV file argument it reports:

- total lines and blank lines (blank rows are
  counted and skipped, not records);
- header (first non-blank row, names stripped)
  and column count;
- data record count;
- rows whose field count differs from the
  header, by line number;
- duplicate header names;
- duplicate data rows (exact field tuples;
  count is extra occurrences);
- findings in order: duplicate header, then
  per-line field-count mismatches, then
  duplicate rows, then `empty file`.

Standard CSV quoting is respected, so a quoted
comma is one field. A UTF-8 BOM is ignored.
`sample.csv` in this folder is clean.

## Usage

Run in this folder:

~~~text
python3 slate_csv_profile.py sample.csv
python3 slate_csv_profile.py --format json data.csv other.csv
python3 slate_csv_profile.py --delimiter tab data.tsv
python3 slate_csv_profile.py --delimiter ';' data.csv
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
bad --format/--delimiter value, unknown option).
No tracebacks.

## Untested / not confirmed

UNRUN in the writing step: no command was
executed there, so python3 self_test.py has
not been run from here and no pass is claimed.
The self-test builds fixtures in a temporary
directory at run time (clean file, empty file,
header-only, blank lines, inconsistent widths
both ways, duplicate headers and rows, quoted
commas, BOM, tab/semicolon delimiters, CLI
text/json exit codes) and uses no network.
The HivemindOS runner output after commit is
authoritative.

Not covered: delimiter sniffing (a delimiter
must be given or comma is assumed), multi-line
quoted fields inside the line-number accounting
beyond csv.reader line numbers, type/schema
validation of values, streaming large files
(the whole file is read into memory), ragged
quoting beyond the csv module, and encodings
other than UTF-8/UTF-8-SIG.
