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
python3 md_long_line_check.py --skip-fences --skip-urls note.md
python3 self_test.py; echo exit=$?
python3 test_skip.py; echo exit=$?
~~~

The checker scans each file given on the command
line. Any file given is scanned as text regardless
of extension. `--max N` (or `--max=N`) sets the
character limit; the default is 120. The two
filters below are opt-in and off by default, so
default behaviour and exit codes are unchanged.

## Flags

- `--skip-fences`: ignore lines inside fenced code
  blocks. A fence opens on a line whose first
  non-space characters are at least three backticks
  or at least three tildes, and closes on a later
  line whose first non-space characters are the
  same marker repeated at least as many times with
  nothing after it but spaces. The fence lines
  themselves are not checked, and an unclosed fence
  skips to end of file. Backtick and tilde fences
  do not close each other.
- `--skip-urls`: ignore a line that, after
  stripping surrounding spaces and tabs, is exactly
  one bare URL starting with `http://` or
  `https://` and containing no whitespace. A line
  with text before or after the URL is still
  checked.
- Both may be combined and may appear anywhere
  among the file arguments.

## Rules

- A line is flagged once if its length in characters
  exceeds the max. A line of exactly max characters
  is clean.
- Length counts characters (Python len()), not
  bytes: one Unicode character counts once, and a
  tab counts once. Line endings are not counted,
  and a final line with no newline is checked the
  same as any other line.
- Empty lines are clean. Blockquotes and tables are
  checked the same as any other line; only
  `--skip-fences` and `--skip-urls` change what is
  checked.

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
that added these flags, so `python3 self_test.py`
and `python3 test_skip.py` have not been run from
here and no pass is claimed for them. An earlier
version of the checker did pass 61/61 checks on the
runner before the flags existed; that result does
not cover the flags. The owner must run both tests
alone in this folder, log the exact stdout, exit
code and commit SHA in ARTIFACTS.md, and commit
only this folder. The test files create their
fixtures in a temporary directory at run time and
use no network. Non-UTF-8 files are reported as
unreadable, not scanned. Not covered: indented or
nested fences beyond the rule above.
