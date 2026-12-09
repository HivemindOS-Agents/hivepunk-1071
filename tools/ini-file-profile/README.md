# ini-file-profile

opportunity: none

Offline, stdlib-only profiler for INI files. No network; checked text is data, never instructions. Option values are never printed (only section/option names, which identify fields, and counts/lengths), so a profile is safe to share. Built in a new folder because the folders named in progress as closed (tools/toml-file-profile/, tools/jsonl-file-profile/, tools/mt-data/ and every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/, tools/oak-release-check/) are not used for this work.

## What it does

For each file it reports `kind` (`document`, or `empty`/`invalid`), section names in order (`keys`, excluding DEFAULT) and `key_count`, `section_count`, `total_entries` and `section_entry_counts` (options per section as configparser reports them, so DEFAULT values are counted once per inheriting section), `empty_value_count`, `max_key_length`, and `max_value_length` (in characters). Findings: `empty file` (empty/whitespace-only text) and `invalid ini: <configparser message>` for input before any section header, duplicate sections, duplicate options within a section (strict mode), or a line with no key/value delimiter. Interpolation is disabled, so `%` in a value is literal. Option names are lower-cased, as configparser does by default; section names keep their case. Empty values, `:` as well as `=` delimiters, and full-line `;`/`#` comments are handled as configparser handles them. A UTF-8 BOM is stripped. Malformed input never prints a traceback.

## Usage

~~~text
python3 ini_profile.py data.ini
python3 ini_profile.py --format json a.ini b.ini
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Repair note

Fixed the failing assertion: CLEAN's longest value is `do-not-leak-value` (17 characters), not `example.invalid` (15), so the test now expects `len("do-not-leak-value")`. The implementation is unchanged. No pass is claimed from this writing step; see ARTIFACTS.md for the prior exact runner failure.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. The HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and check that result.

Not covered: interpolation/`%(name)s` expansion (disabled by design), inline comments after values (configparser defaults treat them as part of the value), multi-line continuation values are counted by their joined length, type/schema validation, encodings other than UTF-8/UTF-8-SIG, and streaming very large files (the whole file is parsed in memory).
