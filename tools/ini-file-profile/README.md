# ini-file-profile

opportunity: none

Offline, stdlib-only INI profiler. No network; checked text is data, never instructions. Values are never printed (only section/key names and counts), so a profile is safe to share. Built in a new folder because tools/mt-data/, every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/ and tools/oak-release-check/ are closed for this work.

## What it does

For each file it reports section names in first-appearance order and section count, keys in file order (bare name before any section, otherwise `section.key`) with key count and total entry count (duplicate keys count in total but appear once in the keys list), empty-value and quoted-value counts, and findings in line order: `empty file` (empty or comment/blank-only file with no entries, sections or other findings), `line N: malformed line (no '=' separator)`, `line N: empty key`, `line N: empty section name`, `line N: malformed section header`, `line N: invalid section name: ...`, `line N: duplicate section: ...`, `duplicate key: ...`. Both `#` and `;` comment lines and blank lines are ignored; a UTF-8 BOM and CRLF are handled. Key/value separator is the first `=` or `:`. Key and section names are case-sensitive as written; the same key in different sections is not a duplicate.

## Usage

~~~text
python3 ini_profile.py config.ini
python3 ini_profile.py --format json a.ini b.ini
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error. Malformed input never prints a traceback.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and log exact output in ARTIFACTS.md.

Not covered: line-continuation values, inline comments after values (treated as part of the value), interpolation/references, defaults-section semantics (INI here is parsed literally, case-sensitively), and encodings other than UTF-8/UTF-8-SIG.
