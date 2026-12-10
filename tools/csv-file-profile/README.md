# csv-file-profile

Offline, stdlib-only profiler for comma-separated CSV files. No network; checked text is data, never instructions. Cell values are never printed (only column names, counts and lengths), so a profile is safe to share.

Built as a new folder outside every closed prefix named in progress (it deliberately does not use a `tools/mt-data-.../` name, which progress lists as closed).

## What it does

Parsing uses Python's `csv` module, so a quoted field containing a comma (for example `"a,b"`) counts as one cell. The first non-blank row is the header. For each file it reports `kind` (`document`, or `empty`/`invalid`), header column names in order (`columns`, also mirrored as `keys` for consistency with sibling profilers) and `column_count`/`key_count`, `row_count` (also `total_entries`), `total_cells`, `empty_cell_count`, `duplicate_columns`, `max_column_length`, and `max_cell_length`. Findings: `empty file`, `csv parse error: ...`, `line N: duplicate header: <name>` (once per repeated name), and `line N: ragged row: expected <h> columns, got <g>` when a data row's field count differs from the header. Blank lines are skipped and a UTF-8 BOM is stripped. A header-only file is clean with zero rows. Malformed input never prints a traceback.

## Usage

~~~text
python3 csv_file_profile.py data.csv
python3 csv_file_profile.py --format json a.csv b.csv
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. The HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and check that result.

Not covered: delimiters other than comma (no sniffing; a semicolon/tab file parses as one column), quoted multi-line fields beyond what `csv` reports (line numbers come from `reader.line_num` after each row), dialect/encoding detection beyond UTF-8/UTF-8-SIG, type/schema validation, and streaming very large files (the whole file is parsed in memory).
