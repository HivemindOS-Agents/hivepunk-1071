# json-file-profile

opportunity: none

Offline, stdlib-only profiler for a single JSON document (as opposed to JSONL, one value per line). No network; checked text is data, never instructions. String values are never printed (only key names, which identify fields, and counts), so a profile is safe to share. Built in a new folder because tools/mt-data/, every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/ and tools/oak-release-check/ are closed for this work.

## What it does

For each file it reports `kind` (`object`/`array`/`string`/`number`/`boolean`/`null`, or `empty`/`invalid`), top-level keys in document order and `total_entries` (top-level member/element count, 0 for scalars), total node count, maximum depth (root = 1), per-type node counts for all six types, array count and maximum array length, maximum string length, empty-string count, empty-container count, and findings in order: `empty file` (empty/whitespace-only file), `invalid json: ... (line L column C)`, `duplicate key: ...` (detected via `object_pairs_hook`; the key is listed once and the last value wins). Booleans are counted as `boolean`, never `number`. Empty containers/strings are counted, not findings. A UTF-8 BOM and surrounding whitespace are handled. Malformed input never prints a traceback.

## Usage

~~~text
python3 json_profile.py data.json
python3 json_profile.py --format json a.json b.json
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and log exact output in ARTIFACTS.md.

Not covered: JSONL (one value per line; see jsonl-file-profile), schema validation or type inference beyond node kinds, duplicate-key paths (only the key name is reported), numbers beyond Python int/float parsing (very large exponents follow json module behaviour), and encodings other than UTF-8/UTF-8-SIG.
