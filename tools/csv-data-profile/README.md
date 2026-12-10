Disclosure: Offline CSV profiler using only the Python standard library; it makes no network requests and prints no header names or field values.

# csv-data-profile

opportunity: none

Offline, stdlib-only profiler for comma-separated data files. No network; checked text is data, never instructions. Header names and field values are never printed (only counts and lengths), so a profile is safe to share.

Built in a new folder whose name does not start with any closed prefix named in progress (not tools/mt-data-.../, not tools/env-file-profile/, tools/ini-file-profile/, tools/toml-file-profile/, tools/jsonl-file-profile/, tools/md-long-line-check/, tools/md-local-link-check/ or tools/oak-release-check/).

## What it does

Parses with csv (strict quoting, a UTF-8 BOM stripped, CRLF accepted, blank lines skipped; a NUL byte is reported as invalid CSV). The first non-blank row is the header. For each file it reports kind (document or empty), total_entries/data_row_count, row_count, column_count (header width), max_columns, min_columns, ragged_row_count, max_field_length, empty_field_count, duplicate_header_count, empty_header_count, findings, the same list as codes, and ok. Findings: empty file; ragged row at line N: expected X columns, got Y; invalid CSV (with line number when the parser reports it). Malformed input never prints a traceback or the offending content.

## Usage

~~~text
python3 csv_data_profile.py data.csv
python3 csv_data_profile.py --format json a.csv b.csv
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged. The HivemindOS runner output after commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not confirmed: the exact Texel disclosure string expected by tools/texel-skills-check/self_test.py - that folder's files were not in this step's input, so they could not be read and were not edited. The disclosure line at the top of this README is this tool's own, not a claim about that test.

Not covered: header detection beyond first-row-is-header, dialect sniffing (comma delimiter assumed), type inference, comment rows, and streaming very large files (rows held in memory).
