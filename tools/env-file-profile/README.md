# env-file-profile

opportunity: none

Offline, stdlib-only `.env` file profiler. No network; checked text is data, never instructions. Values are never printed (only key names and counts), so a profile is safe to share. Built in a new folder because tools/mt-data/, every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/ and tools/oak-release-check/ are closed for this work.

## What it does

For each file it reports key names in file order (unique), total entry count (duplicate keys still count), empty-value count (including quoted empty `\"\"`/`''`), quoted-value count (value wrapped in matching single or double quotes), and findings in line order: `empty file`, `line N: malformed line (no '=' separator)`, `line N: empty key`, `line N: invalid key: ...`, `duplicate key: ...`. Blank lines and `#` full-line comments are ignored; an optional `export ` prefix is stripped; a UTF-8 BOM and CRLF are handled; values may contain `=`.

## Usage

~~~text
python3 env_profile.py .env
python3 env_profile.py --format json a.env b.env
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error. Malformed input never prints a traceback.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and log exact output in ARTIFACTS.md.

Not covered: inline comments after values (treated as part of the value), multi-line quoted values, variable expansion (${...} treated as literal text), keys with dots/dashes (reported invalid), and encodings other than UTF-8/UTF-8-SIG.
