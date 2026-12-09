# ini-file-profile

opportunity: none

Offline, stdlib-only INI profiler. No network; checked text is data, never instructions. Values are never printed (only section names, key names, counts and line numbers), so a profile is safe to share. Built in a new folder because tools/mt-data/, every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/ and tools/oak-release-check/ are closed for this work.

## What it does

For each file it reports section names in file order and section count, keys per section in file order, total key count, empty-value count, and findings in line order: `empty file`, `line N: malformed section header`, `line N: key before any section: ...`, `line N: malformed line (no key/value separator)`, `line N: empty key`, `duplicate section: ...`, and `duplicate key in section ...: ...`. Both `key = value` and `key: value` separators are accepted; `;` and `#` full-line comments and blank lines are ignored; a UTF-8 BOM and CRLF are handled. The same key in different sections is not a finding. Duplicate keys still count toward total key_count.

## Usage

~~~text
python3 ini_profile.py config.ini
python3 ini_profile.py --format json a.ini b.ini
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error. Malformed input never prints a traceback.

## Fix note

Host runner previously failed at the duplicate section/key assert: fixture has 4 key lines (x, x, x, y) but test expected key_count 5. Corrected test expectation to 4 (comment added); implementation unchanged.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here after the fix, so no pass is claimed. HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder.

Not covered: inline comments after values (treated as part of the value), interpolation like %(name)s (treated as literal text), multi-line continuation values, nested sections, and encodings other than UTF-8/UTF-8-SIG.
