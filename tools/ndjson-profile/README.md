# ndjson-profile

opportunity: none

Offline, stdlib-only NDJSON (JSON-lines) profiler. No network; checked text is data, never instructions. Values are never printed (only counts, key names and line numbers), so a profile is safe to share. Lives in its own fresh folder: tools/mt-data/, every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/ and tools/oak-release-check/ are closed.

## What it does

For each NDJSON file it reports total/blank lines, valid-line count, invalid lines with line numbers (`line N: invalid JSON`), object/array/scalar breakdown (string, number, boolean and null lines are scalars), the sorted union of top-level object keys and per-key frequencies, and `empty file` for an empty file. Handles BOM and CRLF; blank lines are counted, not findings. Findings are in line order.

## Usage

~~~text
python3 ndjson_profile.py data.ndjson
python3 ndjson_profile.py --format json a.ndjson b.ndjson
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error. Malformed lines never print a traceback.

## Untested / not confirmed

UNRUN in the writing step: no command was executed there, so `python3 self_test.py` has not been run from here and no pass is claimed. The self-test builds temp fixtures (clean objects/array/scalars with a blank line, empty file, invalid lines with exact numbers, BOM/CRLF, nested keys not counted as top-level, CLI text/json exit codes) with no network. HivemindOS runner output after commit is authoritative; log its exact output in ARTIFACTS.md by the runner/owner.

Not covered: pretty-printed multi-line JSON values (each line must be a complete JSON value), schema validation of values, duplicate keys within one object (json.loads keeps the last), streaming large files, and encodings other than UTF-8/UTF-8-SIG.
