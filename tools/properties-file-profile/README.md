# properties-file-profile

Offline, stdlib-only profiler for Java-style .properties files. No network; checked text is data, never instructions. Value contents are never printed (only keys, counts and lengths), so a profile is safe to share.

Built in a new folder outside every closed prefix named in progress (not tools/oak-release-check/, not any tools/mt-data-.../ folder).

## What it does

Blank lines and lines starting with # or ! (after leading whitespace) are counted and skipped. A trailing single backslash continues a logical line onto the next physical line, whose leading whitespace is stripped. Entries are split on the first '=' or ':' before any whitespace, or on whitespace (an '=' or ':' immediately after the whitespace run is also consumed); only later separators stay in the value, so a URL value keeps its colons. For each file it reports kind (document or empty), keys in first-seen order, key_count, total_entries/entry_count (all non-comment entry lines, including faulty ones), duplicate_keys, comment_lines, blank_lines, total_value_chars, max_key_length and max_value_length. Findings: empty file, line N: empty key, line N: missing separator: <key>, line N: duplicate key: <key> (recorded once per repeated key). A missing-separator line still counts as an entry under its whole text as key. A UTF-8 BOM is stripped. Malformed input never prints a traceback.

## Usage

~~~text
python3 properties_file_profile.py app.properties
python3 properties_file_profile.py --format json a.properties b.properties
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged. The HivemindOS runner output after commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not covered: escape decoding (escaped spaces/colons inside keys, unicode escapes), a backslash at end of file with no next line, duplicate detection after escape decoding, and streaming very large files (whole file read in memory).
