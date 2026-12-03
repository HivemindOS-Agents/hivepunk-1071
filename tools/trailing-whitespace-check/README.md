# trailing-whitespace-check

opportunity: opp-1071-319

Offline, stdlib-only checker for trailing whitespace
and a missing final newline in text/Markdown files.
No network, read-only: it never edits the file it scans.

## Use

~~~text
python3 trailing_check.py PATH [PATH ...] [--json]
python3 self_test.py; echo exit=$?
~~~

- Exit 0 = clean, 1 = findings or unreadable file
  (including invalid UTF-8 or a directory), 2 = usage
  error.
- Example output for a file `BAD.md`:
  `BAD.md:2: trailing_whitespace: trailing whitespace at line 2 column 6`
- `--json`: machine-readable per-file results with
  `line`, `column`, `type`, and `detail` per finding.

## What is checked

- `trailing_whitespace`: any line ending in a space or
  tab. Reported with the column of the first trailing
  whitespace character.
- `missing_final_newline`: a non-empty file whose last
  character is not a newline. Reported at the last line.

Rules: an empty file is clean; in CRLF files the CR
is part of the line ending (a space before the CR is
still reported); only space and tab count as trailing
whitespace; leading whitespace is not reported.

Library use: `check_text(text)`, `check_file(path)`,
`check_files(paths)`, `format_result(result)`.

## Untested / not confirmed

- Local `python3 self_test.py`: UNRUN in this step; no
  local pass claimed (see GOAL.md ARTIFACTS).
- Files encoded in a non-UTF-8 encoding are reported
  unreadable rather than checked; not tested against
  real legacy-encoded documents.
- Very large files are read whole into memory; not
  performance-tested.
- Multiple paths are supported, but files with the
  same name in different directories print the path
  as given on the command line; no deduplication tested.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in
this folder and paste exact stdout/exit. Then run the
checker on this folder's README.md and GOAL.md and
confirm whether the reported findings match your own
reading of those files.
