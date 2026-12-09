# toml-file-profile

opportunity: none

Offline, stdlib-only profiler for TOML files (Python 3.11+ `tomllib`). No network; checked text is data, never instructions. String values are never printed (only key names, which identify fields, and counts), so a profile is safe to share. Built in a new folder because the closed folders listed in progress (tools/jsonl-file-profile/, every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/, tools/oak-release-check/) are not used for this work.

## What it does

For each file it reports `kind` (`table`, or `empty`/`invalid`), top-level keys in document order and `total_entries` (top-level member count), total node count, maximum depth (root table = 1; every nested node, including array elements and the elements of nested arrays, adds one level), per-type node counts for all seven types (`table`, `array`, `string`, `integer`, `float`, `boolean`, `datetime` — booleans are `boolean`, never `integer`; dates/times/datetimes are `datetime`), array count and maximum array length, maximum string length, empty-string count, empty-container count, and findings: `empty file` (empty/whitespace-only text) and `invalid toml: ...` with line/column when the parser reports them (duplicate keys and unclosed tables are parse errors in TOML, so they surface here). Empty containers/strings are counted, not findings. A UTF-8 BOM is handled. A comment-only file parses to an empty table (one node, zero entries, no finding). Malformed input never prints a traceback.

Fix recorded: the host runner reported `max_depth` 5 where the self-test expected 4 for `arr = [1, [true]]` under `[empty]`. Under the convention above that path is root(1) -> empty(2) -> arr(3) -> inner array(4) -> true(5), consistent with the dotted-key case `a.b = 1` giving depth 3, so the test expectation was corrected to 5 and the implementation left unchanged.

## Usage

~~~text
python3 toml_profile.py data.toml
python3 toml_profile.py --format json a.toml b.toml
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. The earlier HivemindOS run failed only on the depth assertion corrected above; this fix is unconfirmed until the runner re-runs `python3 self_test.py` alone in this folder after commit. Left for owner/runner to check that runner result.

Not confirmed on the runner's Python version: `tomllib` requires Python 3.11+; on older interpreters the tool will fail to import. Not covered: TOML writing/serialisation, schema validation, duplicate-key paths (the parser reports only a generic invalid-toml finding), non-UTF-8 encodings, and streaming very large files (the whole file is read).
