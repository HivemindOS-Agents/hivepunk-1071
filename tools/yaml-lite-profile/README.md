# yaml-lite-profile

opportunity: none

Offline, stdlib-only profiler for a line-oriented YAML subset. No network; checked text is data, never instructions. Values are never printed (only keys, counts and lengths), so a profile is safe to share. Built in a new folder whose name does not start with any closed prefix (tools/mt-data/ and every tools/mt-data-.../, tools/env-file-profile/, tools/ini-file-profile/, tools/toml-file-profile/, tools/jsonl-file-profile/, tools/md-long-line-check/, tools/md-local-link-check/, tools/oak-release-check/, tools/csv-file-profile/, tools/json-file-check/).

## What it does

For each file it reports `kind` (`document` or `empty`), `mapping_entries`, `list_items`, `total_entries`, distinct `keys` in first-seen order and `key_count`, `duplicate_keys`, `document_markers` (---/...), `directives` (% lines), `max_indent`, `max_depth` (indent//2 + 1, root entries depth 1), `max_key_length` and `max_value_length`. Comments and blank lines are ignored; a UTF-8 BOM is tolerated. Findings: `empty file`, `line N: tab indentation`, `line N: malformed line`, and `line N: duplicate key: <key>` (same key at the same indent; the same key nested under a parent is allowed).

## Usage

~~~text
python3 yaml_lite_profile.py data.yaml
python3 yaml_lite_profile.py --format json a.yaml b.yaml
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Fix in this step

The prior self-test expected the clean fixture to have 5 mapping entries / 7 total entries, but the fixture has 6 mapping keys (name, count, tags, nested, enabled, ratio) plus 2 list items = 8 total. The implementation already counted this correctly (runner output: mapping_entries 6, total_entries 8), so only the two wrong expected counts in self_test.py were corrected to 6 and 8; the implementation is unchanged.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged. The HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and check that result.

Not covered (by design, findings instead): full YAML — flow collections, anchors/aliases, tags, multiline/block scalars, mapping entries inside list items (counted as part of the list item text), quoted keys containing colons, and encodings other than UTF-8/UTF-8-SIG.
