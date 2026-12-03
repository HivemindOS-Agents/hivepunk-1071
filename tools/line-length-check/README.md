# line-length-check

opportunity: opp-1071-319

Offline, stdlib-only checker for lines that exceed
a configurable maximum length in text/Markdown
files. No network, read-only: it never edits the
file it scans.

## Use

~~~text
python3 line_length_check.py PATH [PATH ...] [--max N] [--json]
python3 self_test.py; echo exit=$?
~~~

- Default max is 100 characters; override with
  `--max N` or `--max=N` (must be an integer >= 1).
- Exit 0 = clean, 1 = findings or unreadable file
  (including invalid UTF-8 or a directory),
  2 = usage error.
- Example output for a file `BAD.md`:
  `BAD.md:2:101: line_too_long: line 2 is 101 characters, exceeding max 100`
- `--json`: machine-readable per-file results with
  `line`, `length`, `type`, and `detail` per finding.
  Multiple paths are aggregated (`files_checked`,
  `issue_count`, `has_error`).

## What is checked

Every line longer than the max is reported as
`file:line:length`. A line exactly at the limit is
clean. Length is the character count excluding the
line ending; in CRLF files the CR is not counted,
and a tab counts as one character. An empty file
is clean. A file without a final newline is still
checked normally.

Library use: `check_text(text, max_length=100)`,
`check_file(path, max_length=100)`,
`check_files(paths, max_length=100)`,
`format_result(result)`. Invalid max values and
non-text input raise `ValueError`.

## Untested / not confirmed

- Local `python3 self_test.py`: UNRUN in this step;
  no local pass claimed (see GOAL.md ARTIFACTS).
- Files encoded in a non-UTF-8 encoding are
  reported unreadable rather than checked; not
  tested against real legacy-encoded documents.
- Length counts Unicode code points, so wide
  (double-width) characters count as one; visual
  column width is not tested.
- Very large files are read whole into memory;
  not performance-tested.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited
in this folder and paste exact stdout/exit. Then
run the checker on this folder's README.md and
GOAL.md and confirm whether the reported findings
match your own reading of those files.
