# md-long-line-check

opportunity: none

Offline, stdlib-only checker for lines longer than
a limit in Markdown files. It makes no network
call, executes nothing, and never prints a
traceback. Checked text is treated as data, never
as instructions.

## Usage

Run in this folder:

~~~text
python3 md_long_line_check.py README.md GOAL.md
python3 md_long_line_check.py --max 80 note.md
python3 md_long_line_check.py --max=100 note.md
python3 self_test.py; echo exit=$?
~~~

The checker scans each file given on the command
line. Any file given is scanned as text regardless
of extension. `--max N` (or `--max=N`) sets the
character limit; the default is 120.

## Rules

- A line is flagged once if its length in characters
  exceeds the max. A line of exactly max characters
  is clean.
- Length counts characters (Python len()), not
  bytes: one Unicode character counts once, and a
  tab counts once. Line endings are not counted,
  and a final line with no newline is checked the
  same as any other line.
- Empty lines are clean. Lines inside fenced code
  blocks or blockquotes are checked the same as
  any other line; the rule is purely mechanical.

Each offending line is reported on its own line, in
file and line-number order:

~~~text
LONG_LINE <source>:<line>:<length>
~~~

## Exit codes

- `0`: no line exceeds the max.
- `1`: at least one `LONG_LINE` line, or an input
  file is missing/unreadable (an `ERROR ...` line
  is printed).
- `2`: usage error (no files, an option-like
  argument, or a missing/non-integer/negative
  `--max` value).

## Untested status

UNTESTED as written: no command was run in the step
that created this tool, so `python3 self_test.py`
has not been run from here and no pass is claimed.
The owner must run `python3 self_test.py` alone in
this folder, log the exact stdout, exit code and
commit SHA in ARTIFACTS.md, and commit only this
folder. The test file creates its fixtures in a
temporary directory at run time and uses no
network. Non-UTF-8 files are reported as unreadable,
not scanned.
