Disclosure: Offline TSV profiler using only the Python standard library; it makes no network requests and prints no header names or field values.

# tsv-data-profile

opportunity: none

Offline, stdlib-only profiler for tab-separated data files. No network; checked text is data, never instructions. Header names and field values are never printed (only counts and lengths), so a profile is safe to share.

Built in a new folder whose name does not start with any closed prefix named in progress (not tools/mt-data-.../, not tools/env-file-profile/, tools/ini-file-profile/, tools/toml-file-profile/, tools/jsonl-file-profile/, tools/md-long-line-check/, tools/md-local-link-check/ or tools/oak-release-check/).

## What it does

Parses with csv (tab delimiter, strict quoting, a UTF-8 BOM stripped, CRLF accepted, blank lines skipped; commas are ordinary characters; a NUL byte is reported as invalid TSV). The first non-blank row is the header. For each file it reports kind (document or empty), total_entries/data_row_count, row_count, column_count (header width), max_columns, min_columns, ragged_row_count, max_field_length, empty_field_count, findings, the same list as codes, and ok. Findings: empty file; ragged row at line N: expected X columns, got Y; invalid TSV (with line number when the parser reports it). Malformed input never prints a traceback or the offending content.

## Usage

~~~text
python3 tsv_data_profile.py data.tsv
python3 tsv_data_profile.py --format json a.tsv b.tsv
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged. The HivemindOS runner output after commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not covered: header detection beyond first-row-is-header, dialect sniffing (tab delimiter assumed), type inference, comment rows, and streaming very large files (rows held in memory).
