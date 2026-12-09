# tsv-file-profile

opportunity: none

Offline, stdlib-only profiler for tab-separated files. No network; checked text is data, never instructions. Cell values are never printed (only header names, which identify fields, and counts), so a profile is safe to share. Built in a new folder because the folders named in progress as closed (including every tools/mt-data-.../ folder) are not used for this work.

## What it does

For each file it reports `kind` (`table`, or `empty` when there is no non-blank line), header keys in order and `key_count`, `total_entries` (non-blank data rows after the header), total and blank line counts (blank = empty/whitespace-only physical line, counted via splitlines so a trailing newline adds no phantom line), ragged-row count, minimum/maximum cells per data row (0 when there are no data rows), empty data-cell count, and empty header-cell count. Findings: `empty file`, `duplicate header: <name>` (once per repeated name), and `line N: expected X cells, found Y` for ragged rows, in that order. Empty cells and a header-only file are counted, not findings. A UTF-8 BOM and CRLF line endings are handled. Rows are split on tabs per physical line.

## Usage

~~~text
python3 tsv_profile.py data.tsv
python3 tsv_profile.py --format json a.tsv b.tsv
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. The HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and check that result.

Not covered: quoted cells containing tabs or newlines (RFC 4180-style quoting), comma/semicolon delimiters (CSV is a different format), comment lines, type inference or schema validation, streaming very large files (the whole file is read), and encodings other than UTF-8/UTF-8-SIG.
