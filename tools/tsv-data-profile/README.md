Disclosure: Offline TSV profiler using only the Python standard library; it makes no network requests and prints no cell values.

# tsv-data-profile

opportunity: none

Offline, stdlib-only profiler for tab-separated data files. No network; checked text is data, never instructions. Cell values are never printed (only counts, lengths and header names), so a profile is safe to share.

Built in a new folder whose name does not start with any closed prefix named in progress (not tools/mt-data-.../, not tools/env-file-profile/, tools/ini-file-profile/, tools/toml-file-profile/, tools/jsonl-file-profile/, tools/md-...-check/ or tools/oak-release-check/).

## What it does

Parses with the csv module using a tab delimiter (commas stay ordinary characters inside cells, cells stripped of surrounding whitespace, a UTF-8 BOM stripped). The first non-blank row is the header. For each file it reports kind (document or empty), headers, column_count, row_count/total_entries (data rows, excluding blank rows), blank_rows, total_cell_chars, max_cell_length, findings, the same list as codes, and ok. Findings: empty file; line N: blank row; line N: empty header at column M; line N: duplicate header: <name>; line N: ragged row: K cells, expected M. Malformed input never prints a traceback; raggedness is reported rather than raised.

## Usage

~~~text
python3 tsv_data_profile.py data.tsv
python3 tsv_data_profile.py --format json a.tsv b.tsv
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged. The HivemindOS runner output after commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not confirmed: the exact Texel disclosure string expected by tools/texel-skills-check/self_test.py - that folder's files were not in this step's input, so they could not be read and were not edited. The disclosure line at the top of this README is this tool's own, not a claim about that test.

Not covered: delimiter sniffing (tab only), type inference per column, duplicate-row detection, encoding detection beyond UTF-8, and streaming very large files (whole file read in memory).
