Disclosure: Offline JSON profiler using only the Python standard library; it makes no network requests and prints no parsed values.

# json-data-profile

opportunity: none

Offline, stdlib-only profiler for JSON (.json) files. No network; checked text is data, never instructions. Parsed values (strings, numbers) are never printed (only counts, sorted key names and type names), so a profile is safe to share.

## What it does

Validates JSON with json.loads, an object_pairs_hook that records duplicate keys, and rejection of NaN/Infinity constants. Reports kind (document/empty/invalid), total_entries (top-level array length, top-level object key count, or 1 for a scalar), node_count, max_depth, sorted unique keys, type_counts, findings, the same list as codes, and ok. On a clean file findings and codes are both empty. Findings: empty file; invalid JSON (parse error, NUL/undecodable bytes, non-standard constants); duplicate key: <name>; nesting too deep (over depth 100). Finding messages never include parsed values.

## Usage

~~~text
python3 json_data_profile.py data.json
python3 json_data_profile.py --format json a.json b.json
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged as captured. The HivemindOS runner output after this commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not covered: JSON Lines (one value per line), schema validation, and value-level checks such as number ranges or string formats.
