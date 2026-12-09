# jsonl-file-profile

opportunity: none

Offline, stdlib-only profiler for JSON Lines files (one JSON value per line), complementing json-file-profile for single documents. No network; checked text is data, never instructions. String values are never printed (only key names, which identify fields, and counts), so a profile is safe to share. Built in a new folder because tools/mt-data/, every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/ and tools/oak-release-check/ are closed for this work.

## What it does

For each file it reports valid entry count (`total_entries`), total line count, blank-line count, invalid-line count, duplicate-key-line count, root type counts per valid line (all six types; booleans are `boolean`, never `number`), and the union of top-level object keys in first-appearance order. Findings appear in line order: `empty file` (no valid/invalid lines), `line N: invalid json: ... (column C)`, `line N: duplicate key: ...` (via `object_pairs_hook`; the same key on different lines is fine). Blank/whitespace-only lines are skipped and counted; a UTF-8 BOM, CRLF, and surrounding whitespace on a line are handled. Invalid lines are findings but valid neighbours are still counted; a pretty-printed multi-line JSON document is invalid JSONL. Malformed input never prints a traceback.

Blank-only files: a non-empty file with no entries counts its blank lines as newline count + 1 (the final, possibly unterminated, blank fragment is a line), so `"\n\n"` reports `blank_line_count` 3 and `""` reports 0. This fixes the runner failure on that assertion without changing counts for files that contain entries, where a trailing newline adds no phantom blank line.

## Usage

~~~text
python3 jsonl_profile.py data.jsonl
python3 jsonl_profile.py --format json a.jsonl b.jsonl
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. The earlier HivemindOS run failed at the blank-only assertion above; this change is unconfirmed until the runner re-runs `python3 self_test.py` alone in this folder after commit. Left for owner/runner to check that runner output (and log it in ARTIFACTS.md if wanted).

Not covered: multi-line pretty-printed JSON, JSONC/comments, streaming very large files (the whole file is read), schema validation, nested-key union (only top-level object keys), and encodings other than UTF-8/UTF-8-SIG.
