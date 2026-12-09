# toml-file-profile

opportunity: none

Offline, stdlib-only TOML profiler (needs Python 3.11+ for `tomllib`). No network; checked text is data, never instructions. Values are never printed (only dotted paths, type names and counts), so a profile is safe to share. Built in a new folder because tools/mt-data/, every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/ and tools/oak-release-check/ are closed for this work.

## What it does

For each file it reports table paths in file order and table count, flattened leaf entries as dotted paths in file order, total entry count (array-of-tables counts as one array entry), the type name per entry path (`boolean` kept distinct from `number`, plus `string`, `array`, `table`, and datetime type names), and findings: `empty file` (including comment-only), `invalid TOML: ...`, `file not found`, `file unreadable: ...`. A UTF-8 BOM is stripped. Duplicate keys/tables are rejected by tomllib and reported as invalid TOML.

Empty-table counting (fix for the recorded runner failure): a non-empty dict is listed in `tables`; an empty dict such as `paths.empty = {}` is recorded only in `types` as `"table"` — it is not added to `tables` and not counted in `entries`/`total_entries`. Hence for the self-test fixture `table_count=3` and `total_entries=7`, while `types["paths.empty"]=="table"`. A file containing only an empty table therefore has `total_entries=0` but is not reported `empty file` (that finding requires no entries and no types).

## Usage

~~~text
python3 toml_profile.py config.toml
python3 toml_profile.py --format json a.toml b.toml
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding, invalid TOML or missing/unreadable file, 2 usage error. Malformed input never prints a traceback (unless tomllib itself is unavailable, reported as an error finding on Python < 3.11).

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and log exact output in ARTIFACTS.md.

Not confirmed on this host: Python version (tomllib requires 3.11+). Not covered: TOML 1.1-only syntax beyond what the host tomllib accepts, encodings other than UTF-8, and values inside arrays (arrays are counted as a single leaf entry, element types not profiled). Empty tables are visible only via `types`, not via `tables`/`entries` counts (see above).
