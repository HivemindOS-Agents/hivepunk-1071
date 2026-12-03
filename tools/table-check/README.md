# table-check

opportunity: opp-1071-319

Offline, stdlib-only checker for Markdown pipe
tables. It verifies every table has a consistent
column count and reports any offending row by
table number and line number. No network,
read-only: it never edits the file it scans.

## Use

~~~text
python3 table_check.py PATH [--json]
python3 self_test.py; echo exit=$?
~~~

- Exit 0 = clean, 1 = inconsistent table or
  unreadable file, 2 = usage error.
- Example output:
  `table 1 line 4: column_count_mismatch: table 1 body row has 3 cells, expected 2`
- `--json`: machine-readable counts and issues.

## What is checked

A table starts with a header row containing a
pipe followed by a delimiter row whose cells are
optionally-coloned dashes (for example `---`,
`:---`, `---:`, `:---:`). The header, delimiter,
and every following body row (non-blank lines
containing a pipe) must have the same number of
cells. Each mismatch is reported with its table
number, line number, row kind, and expected vs
actual counts.

Rules: leading/trailing pipes are optional; an
escaped pipe (`\|`) and a pipe inside an inline
code span (backtick-quoted) count as cell text,
not separators; lines inside fenced code blocks
are ignored; a line without a pipe ends a table;
a file with no tables is clean.

Library use: `count_cells(line)`,
`is_delimiter_row(line)`, `parse_tables(text)`,
`check_text(text)`, `check_file(path)`.

## Untested / not confirmed

- Local `python3 self_test.py`: UNRUN in this step;
  no local pass claimed (see GOAL.md ARTIFACTS).
- Tables whose rows use HTML, multi-line cells, or
  block content inside cells are not recognised;
  untested against real-world document sets.
- A body row that wraps onto the next line without
  a pipe ends the table by design; not separately
  tested.
- An unclosed code span or fence can change counts
  for the rest of the file; not performance-tested
  on large files.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited
in this folder and paste exact stdout/exit. Then
run the checker on this folder's README.md and
GOAL.md and confirm the reported table counts
match your reading of their tables.
