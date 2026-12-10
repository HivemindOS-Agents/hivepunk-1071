Disclosure: Offline JSON profiler using only the Python standard library; it makes no network requests and prints no keys or values.

# json-data-profile

opportunity: none

Offline, stdlib-only profiler for JSON data files. No network; checked text is data, never instructions. Keys and values are never printed (only counts, types and lengths), so a profile is safe to share.

Built in a new folder whose name does not start with any closed prefix named in progress (not tools/mt-data-.../, not tools/env-file-profile/, tools/ini-file-profile/, tools/toml-file-profile/, tools/jsonl-file-profile/, tools/md-...-check/ or tools/oak-release-check/).

## What it does

Parses with json (a UTF-8 BOM stripped). For each file it reports kind (document or empty), top_level_type, total_entries/node_count, key_count, object_count, array_count, string_count, number_count, boolean_count, null_count, max_depth (top level = 1), max_key_length, max_string_length, findings, the same list as codes, and ok. Findings: empty file; invalid JSON (with line/column when the parser reports them). Malformed input never prints a traceback or the offending content. Booleans are counted as booleans, not numbers.

## Usage

~~~text
python3 json_data_profile.py data.json
python3 json_data_profile.py --format json a.json b.json
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged. The HivemindOS runner output after commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Fix applied in this step: the runner-reported SyntaxError at self_test.py line 38 was a stray period terminating a for-loop header; it is now a colon. No checker assertions were relaxed.

Not confirmed: the exact Texel disclosure string expected by tools/texel-skills-check/self_test.py - that folder's files were not in this step's input, so they could not be read and were not edited. The disclosure line at the top of this README is this tool's own, not a claim about that test.

Not covered: schema validation, duplicate-key detection (json keeps the last value), streaming very large files (whole file parsed in memory), and non-standard constants beyond Python json defaults.
