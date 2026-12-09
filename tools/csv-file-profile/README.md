# csv-file-profile

opportunity: none

Offline, stdlib-only profiler for comma- or tab-delimited CSV files. No network; checked text is data, never instructions. Cell values are never printed (only headers, which identify fields, and counts/lengths), so a profile is safe to share. Built in a new folder whose name does not start with any closed prefix (tools/ini-file-profile/, tools/toml-file-profile/, tools/jsonl-file-profile/, tools/mt-data/ and every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/, tools/oak-release-check/).

## What it does

Uses the stdlib `csv` module in strict mode. For each file it reports `kind` (`document`, `empty`, or `invalid`), `keys` (headers in order) and `key_count` (distinct headers), `column_count`, `total_entries` (data rows, blank lines ignored), `duplicate_headers`, `empty_header_count`, `ragged_rows` (line numbers whose cell count differs from the header width), `empty_cell_count`, `max_header_length`, `max_cell_length`, and the detected `delimiter`. Findings: `empty file`, `empty header at column N`, `duplicate header: <name>`, `line N: ragged row (expected M cells, got K)`, and `invalid csv: <parser message>`. Quoted fields (including embedded commas, quotes and newlines) are handled by the csv module. The delimiter is a tab when the first non-blank line contains a tab and no comma, otherwise a comma; a UTF-8 BOM is stripped.

## Usage

~~~text
python3 csv_file_profile.py data.csv
python3 csv_file_profile.py --format json a.csv b.csv
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. The HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and check that result.

Not covered: semicolon/other delimiters (only comma and auto-tab), dialect sniffing beyond the header rule above, type/schema inference, duplicate-row detection, encodings other than UTF-8/UTF-8-SIG, and streaming very large files (the whole file is parsed in memory).
