# tsv-file-profile

Offline, stdlib-only profiler for tab-separated TSV files. No network; checked text is data, never instructions. Cell values are never printed (only column names, counts and lengths), so a profile is safe to share.

Built in a new folder outside every closed prefix named in progress (it deliberately does not use a `tools/mt-data-.../` name, which progress lists as closed, and is not in `tools/oak-release-check/`).

## What it does

Each line is split on tab only: commas stay inside a cell, quoting characters are literal (classic TSV has no quoting), and a trailing tab preserves a final empty cell. The first non-blank line is the header. For each file it reports `kind` (`document` or `empty`), header column names in order (`columns`, also mirrored as `keys` for consistency with sibling profilers) and `column_count`/`key_count`, `row_count` (also `total_entries`), `total_cells`, `blank_rows`, `empty_cell_count`, `duplicate_columns`, `max_column_length`, and `max_cell_length`. Findings: `empty file`, `line N: empty header name: column <i>`, `line N: duplicate header: <name>` (once per repeated name), and `line N: ragged row: expected <h> columns, got <g>`. Blank lines are skipped but counted, and whitespace-only input is `empty` (note a line of only tabs is a row of empty cells, not blank). A UTF-8 BOM is stripped. A header-only file is clean with zero rows. Malformed input never prints a traceback.

## Usage

~~~text
python3 tsv_file_profile.py data.tsv
python3 tsv_file_profile.py --format json a.tsv b.tsv
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

The previous runner run failed at the trailing-tab/quoted-cell assertion: that fixture row has 3 cells against a 2-column header, so it is ragged (ok=False), not clean. self_test.py was corrected to expect that finding; tsv_file_profile.py was unchanged. UNRUN in this writing step after the correction: no pass is claimed and no exact output is logged here. The HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and check that result.

Not covered: delimiters other than tab (a comma file parses as one column), CSV-style quoting/escaping, CRLF cells keep a trailing carriage return except where Python splitlines strips it, type/schema validation, and streaming very large files (whole file read in memory).
