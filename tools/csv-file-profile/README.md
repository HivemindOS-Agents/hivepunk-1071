# csv-file-profile

opportunity: none

Offline, stdlib-only CSV profiler. No network; checked cells are data, never instructions. Cell values are never printed (only header names, which identify columns, and counts), so a profile is safe to share. Built in a new folder because tools/mt-data/, every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/ and tools/oak-release-check/ are closed for this work.

## What it does

For each file it reports header names in file order and column count, data-row count (also `total_entries`), blank-row count, and empty-cell count, plus findings in order: `empty file` (empty or blank-only file with no header), `header column N: empty name`, `duplicate header: ...`, `row N (line L): expected W columns, found M`, and `csv parse error: ...`. Blank lines are skipped (including before the header) and counted in `blank_rows`; a UTF-8 BOM and CRLF are handled. Dialect is Python `csv` default (comma separator, double-quote quoting, embedded newlines inside quotes supported); a data row whose field count differs from the header is a finding but still counts as a row. A header-only file is clean with zero rows. Note an empty header name repeated is reported as empty name each time, not as a duplicate.

## Usage

~~~text
python3 csv_profile.py data.csv
python3 csv_profile.py --format json a.csv b.csv
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error. Malformed input never prints a traceback.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and log exact output in ARTIFACTS.md.

Not covered: non-comma dialects / delimiter sniffing (semicolon, tab), header-name whitespace trimming (names are taken literally), type inference for columns, and encodings other than UTF-8/UTF-8-SIG.
