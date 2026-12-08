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
python3 md_long_line_check.py --format json note.md
python3 self_test.py; echo exit=$?
python3 test_skip.py; echo exit=$?
~~~

The checker scans each file given on the command
line. Any file given is scanned as text regardless
of extension. --max N (or --max=N) sets the
character limit; the default is 120. The filters
below are opt-in and off by default, so default
behaviour and exit codes are unchanged.

## Flags

- --skip-fences: ignore lines inside fenced code
  blocks. A fence opens on a line whose first
  non-space characters are at least three backticks
  or at least three tildes, and closes on a later
  line whose first non-space characters are the
  same marker repeated at least as many times with
  nothing after it but spaces. The fence lines
  themselves are not checked, and an unclosed fence
  skips to end of file. Backtick and tilde fences
  do not close each other.
- --skip-urls: ignore a line that, after stripping
  surrounding spaces and tabs, is exactly one bare
  URL starting with http:// or https:// and
  containing no whitespace. A line with text before
  or after the URL is still checked.
- --format text|json (also --format=text): text is
  the default and prints the lines below. json
  prints exactly one JSON object to stdout,
  {"findings": [{"source": ..., "line": ...,
  "length": ...}, ...], "errors": [...]}, with
  findings in file/line order, and does not print
  the ok: line. Any other value is a usage error.
  Exit codes are the same in both formats, and
  json mode never prints a traceback.
- All flags may be combined and may appear anywhere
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
  checked the same as any other line; only the
  opt-in flags change what is checked.

In text mode each offending line is reported on
its own line, in file and line-number order:

~~~text
LONG_LINE <source>:<line>:<length>
~~~

## Exit codes

- 0: no line exceeds the max.
- 1: at least one LONG_LINE line, or an input file
  is missing/unreadable (ERROR line in text mode,
  entry in the errors array in json mode).
- 2: usage error (no files, an option-like
  argument, a missing/non-integer/negative --max
  value, or a --format value other than text/json).

## Untested status

UNTESTED as written for the --format flag: no
command was run in the step that added it, so
python3 self_test.py and python3 test_skip.py have
not been run from here for this version and no pass
is claimed. An earlier version passed 61/61 checks
on the runner before --format existed; that result
does not cover the new flag. The owner must run
both tests alone in this folder, log the exact
stdout, exit code and commit SHA in ARTIFACTS.md,
and commit only this folder. The test files create
their fixtures in a temporary directory at run time
and use no network. Non-UTF-8 files are reported as
unreadable, not scanned. Not covered: indented or
nested fences beyond the rule above.
