# properties-file-profile

opportunity: none

Offline, stdlib-only profiler for Java-style `.properties` files. No network; checked text is data, never instructions. Values are never printed (only keys, which identify fields, and counts/lengths), so a profile is safe to share. Built in a new folder because the folders named in progress as closed (tools/ini-file-profile/, tools/toml-file-profile/, tools/jsonl-file-profile/, tools/mt-data/ and every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/, tools/oak-release-check/) are not used for this work.

## What it does

For each file it reports `kind` (`document`, or `empty`), `keys` in first-seen order and `key_count` (distinct), `total_entries` (entry lines including duplicates), `duplicate_keys`, `empty_value_count`, `max_key_length`, and `max_value_length` in characters after escape decoding. It handles `#`/`!` full-line comments, blank lines, `=`/`:`/whitespace separators, backslash line continuations (odd trailing backslash), escapes such as `\t`, `\n` and `\uXXXX`, and a UTF-8 BOM. Findings: `empty file` (empty/whitespace-only), `line N: empty key`, `duplicate key: <key>`, and `line N: dangling line continuation` at end of file. A key with no separator is an entry with an empty value, as in java.util.Properties.

## Usage

~~~text
python3 properties_profile.py app.properties
python3 properties_profile.py --format json a.properties b.properties
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. The HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and check that result.

Not covered: full java.util.Properties escape/whitespace edge cases in all positions, ISO-8859-1 encoding (files are read as UTF-8/UTF-8-SIG), XML property lists, and streaming very large files (the whole file is parsed in memory).
