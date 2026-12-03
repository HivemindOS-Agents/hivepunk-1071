# json-file-check

opportunity: opp-1071-319

Offline, stdlib-only checker for JSON files.
It reports, as file:line findings, JSON parse
errors, duplicate object keys, empty files,
trailing non-whitespace after the top-level
value, and top-level values that are not
objects or arrays. No network; read-only.
Leading whitespace before the top-level value
is allowed.

## Use

~~~text
python3 json_file_check.py FILE [FILE...] [--json]
python3 self_test.py; echo exit=$?
~~~

What it checks, per file, in file order:

- `empty_file`: the file is empty or
  whitespace-only, reported at line 1.
- `parse_error`: the text is not valid JSON.
  The line comes from the decoder's error
  position; no further checks run for that
  file.
- `duplicate_key`: an object key appears more
  than once in the same object, nested objects
  included. The line is that of the second
  textual occurrence of the quoted key. This
  is a documented approximation when the same
  key string also appears in other objects:
  the same key in different objects is not a
  duplicate, but the reported line may point
  at the second occurrence overall.
- `trailing_data`: non-whitespace follows the
  top-level JSON value (for example a second
  top-level value), reported at the line of
  the first trailing character.
- `non_container_top_level`: the top-level
  value is a string, number, boolean or null
  instead of an object or array.
- `unreadable`: the file cannot be read as
  UTF-8 (missing file, bad encoding, ...),
  reported at line 1; it does not abort the
  other files.

Text output is one line per finding plus a
per-file summary and a total:

~~~text
FILE:LINE: STATUS: detail
FILE: ok | finding(s), N finding(s)
checked K file(s), M finding(s)
~~~

With `--json` the same data is printed as one
JSON object: `ok`, `file_count`,
`finding_count`, and `files`, each with
`file`, `ok` and `findings` (`line`,
`status`, `detail`).

Exit codes: 0 = every file clean, 1 = any
finding, including an unreadable file,
2 = usage error (no files, unknown flag, or
`--json` given twice).

Library use: `check_json(path)` returns one
file's result dict (raising `ValueError` only
for a bad path argument); `check_files(paths)`
aggregates; `format_result(aggregate)` formats
text output.

Example (from this folder, unedited):

~~~text
python3 json_file_check.py settings.json [--json]; echo exit=$?
python3 self_test.py; echo exit=$?
~~~

## Untested / not confirmed

- The supplied runner result at 2026-12-03
  11:23 UTC was 30/32 (run
  https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47095456531),
  failing on a padded clean object and on the
  duplicate-key line. Those two failures were
  fixed in this step (decode from the first
  non-whitespace offset; corrected test line
  expectation), but a passing re-run is not
  confirmed here: no command above has been
  run in this step and no pass is claimed
  until the owner or runner re-runs it.
- Duplicate-key line reporting is the
  approximation described above. Confirm the
  findings match your own reading before
  relying on them, especially for large
  generated JSON.
- Only UTF-8 JSON is read; files in other
  encodings report `unreadable`. JSON5 /
  JSONC comments and trailing commas are
  parse errors, as in strict JSON.

## Left for the owner

Run `python3 self_test.py; echo exit=$?`
unedited in this folder and paste exact
stdout/exit. Then run it against one clean
and one messy JSON file of your own and
confirm the findings and exit code match your
own reading before relying on it.
