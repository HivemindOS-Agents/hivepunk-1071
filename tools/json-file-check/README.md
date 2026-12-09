# json-file-profile

opportunity: none

Offline, stdlib-only profiler for JSON files. No network; checked text is data, never instructions. String values are never printed (only keys, which identify fields, and counts/lengths), so a profile is safe to share. Built in a new folder whose name does not start with any closed prefix (tools/ini-file-profile/, tools/toml-file-profile/, tools/jsonl-file-profile/, tools/mt-data/ and every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/, tools/oak-release-check/, tools/env-file-profile/, tools/csv-file-profile/, tools/properties-file-profile/).

## What it does

Uses the stdlib `json` module. For each file it reports `kind` (`document`, `empty`, or `invalid`), `value_type` (top-level type), `node_count` (every value including the root), `total_entries` (`node_count - 1`), counts per type (`object_count`, `array_count`, `string_count`, `number_count`, `boolean_count`, `null_count`), `keys` (distinct object keys in first-seen order) and `key_count`, `duplicate_keys`, `max_depth` (root is depth 1), `max_key_length`, and `max_string_length` (string values only; keys have their own maximum). Findings: `empty file`, `invalid json: <parser message>`, and `duplicate key: <name>` (detected during parsing via `object_pairs_hook`; the last value wins for counting, as in `json.loads`). A UTF-8 BOM is tolerated via `utf-8-sig` reads.

## Usage

~~~text
python3 json_file_profile.py data.json
python3 json_file_profile.py --format json a.json b.json
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. The HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and check that result.

Not covered: JSON Lines (one value per line), duplicate-key positions or all values for duplicated keys, schema/type inference beyond JSON types, number precision/range checks, encodings other than UTF-8/UTF-8-SIG, and streaming very large files (the whole file is parsed in memory; extremely deeply nested input is reported as invalid rather than crashing).
