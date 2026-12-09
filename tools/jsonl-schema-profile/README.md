# jsonl-schema-profile

opportunity: none

Offline, stdlib-only JSONL profiler. No network; checked text is data, never instructions. Lives in its own fresh folder (oak-release-check, md-local-link-check and every mt-data-... folder are closed per progress).

## What it does

For each JSONL file it reports total/blank/valid lines, object-record count, invalid lines (with JSON error message, no traceback), non-object records, union of keys, per-field types (null/boolean/integer/number/string/array/object) with present/missing counts among object records, and distinct key sets. sample.jsonl is clean.

## Usage

~~~text
python3 jsonl_schema_profile.py sample.jsonl
python3 jsonl_schema_profile.py --format json data.jsonl other.jsonl
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in the writing step: no command was executed there, so python3 self_test.py has not been run from here and no pass is claimed. The self-test builds temp fixtures (clean, empty, blank lines, invalid JSON, non-object record, missing fields, type union, BOM, CLI text/json exit codes) with no network. HivemindOS runner output after commit is authoritative; log its exact output in ARTIFACTS.md by the runner/owner.

Not covered: nested-schema validation beyond top-level field types, duplicate keys within one JSON object (json module keeps last), streaming large files, encodings other than UTF-8/UTF-8-SIG, JSON5/relaxed syntax.
