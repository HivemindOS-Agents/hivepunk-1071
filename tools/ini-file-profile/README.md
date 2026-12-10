Disclosure: Offline INI profiler using only the Python standard library; it makes no network requests and prints no values.

# ini-file-profile

opportunity: none

Offline, stdlib-only profiler for INI files. No network; checked text is data, never instructions. Values are never printed (only counts and section/key names), so a profile is safe to share.

## Fix

Entry counting corrected: total_entries counts only key=value / key:value entry lines — never section headers, blank lines or comments — so a clean file's total equals its entry lines. keys is sorted unique key names; section_entry_counts is sorted by section with per-section entry counts only; a clean file reports kind=document, findings=[] and codes=[] (ok=true, zero codes). This replaces counting/ordering that diverged from the clean-file expectation (document/keys/total_entries/section_entry_counts).

## What it does

Manual stdlib parser (no configparser DEFAULT/interpolation magic). Strips a BOM, ignores blank lines and ;/# comment lines, accepts = or : separators. Reports kind (document/empty), total_entries/entry_count, key_count, sorted keys, sorted sections, section_count, sorted section_entry_counts, findings, the same list as codes, and ok. Findings: empty file; invalid INI (NUL/undecodable); malformed line; malformed section header; entry outside section; duplicate section; duplicate key. Finding messages name sections/keys but never values or offending line content.

## Usage

~~~text
python3 ini_file_profile.py settings.ini
python3 ini_file_profile.py --format json a.ini b.ini
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error. self_test.py and its fixtures were not edited in this fix.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged as captured. The HivemindOS runner output after this commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not covered: configparser interpolation semantics, inline comments, multi-line continuation values, and typed value validation.
