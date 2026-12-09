# toml-key-profile

opportunity: none

Offline, stdlib-only TOML profiler (Python 3.11+ `tomllib`). No network; checked text is data, never instructions. Lives in its own fresh folder (oak-release-check, md-local-link-check, md-long-line-check and every mt-data-... folder are closed per progress).

## What it does

For each TOML file it reports sorted top-level keys, sorted dotted leaf paths, per-path value types (string/integer/number/boolean/datetime/date/time/array/object), table paths, leaf key count, and findings (`empty file`, `no keys`, or `invalid TOML: ...`). An empty table is reported as an object leaf. Arrays, including arrays of tables, are leaves. sample.toml is clean.

## Usage

~~~text
python3 toml_key_profile.py sample.toml
python3 toml_key_profile.py --format json data.toml other.toml
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error. Invalid TOML never prints a traceback.

## Untested / not confirmed

UNRUN in the writing step: no command was executed there, so python3 self_test.py has not been run from here and no pass is claimed. The self-test builds temp fixtures (clean nested TOML, empty/comments-only, nested tables, arrays of tables, empty table, invalid and duplicate-key TOML, BOM, CLI text/json exit codes) with no network. HivemindOS runner output after commit is authoritative; log its exact output in ARTIFACTS.md by the runner/owner.

Not covered: values inside arrays (not expanded into paths), multi-line string content checks, TOML schema validation, streaming large files, pre-3.11 interpreters without tomllib, and encodings other than UTF-8/UTF-8-SIG.
