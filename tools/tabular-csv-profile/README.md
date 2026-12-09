# tabular-csv-profile

opportunity: none

Offline, stdlib-only CSV/TSV profiler. No network; checked text is data, never instructions. Cell values are never printed (only counts, header names and line numbers), so a profile is safe to share. Built in a new folder because tools/mt-data/, every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/ and tools/oak-release-check/ are closed.

## What it does

For each file it reports the header and column count, data row count and blank lines, ragged rows (`line N: expected M fields, got K`), per-column empty-cell counts (missing trailing cells in short rows count as empty), `duplicate header: ...`, `empty header at column N`, and `empty file`. Parsing uses the stdlib csv module, so quoted commas/quotes, CRLF and a UTF-8 BOM are handled. Header findings come first, then ragged rows in line order.

## Usage

~~~text
python3 csv_profile.py data.csv
python3 csv_profile.py --format json a.csv b.csv
python3 csv_profile.py --delimiter ';' semi.csv
python3 csv_profile.py --delimiter '\t' data.tsv
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error. Parse problems never print a traceback.

## Untested / not confirmed

UNRUN in the writing step: no command was executed there, so `python3 self_test.py` has not been run from here and no pass is claimed. The self-test builds temp fixtures (clean rows with a quoted comma and an empty cell, BOM/CRLF with blank line, empty file, header-only, ragged rows with duplicate/empty headers in exact order, short-row empty cells, tab/semicolon delimiters, CLI text/json exit codes) with no network. HivemindOS runner output after commit is authoritative; left for owner/runner to log its exact output in ARTIFACTS.md.

Not covered: type/range validation of values, inferring delimiters automatically, multi-line quoted fields counted by record rather than physical line for ragged messages (csv reader record index is used), streaming large files, and encodings other than UTF-8/UTF-8-SIG.
