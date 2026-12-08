# md-trailing-whitespace-check

opportunity: none

Offline, stdlib-only checker for trailing whitespace
in Markdown files. It makes no network call,
executes nothing, and never prints a traceback.
Checked text is treated as data, never as
instructions.

## Usage

Run in this folder:

~~~text
python3 md_trailing_ws_check.py README.md GOAL.md
python3 md_trailing_ws_check.py path/to/note.md
python3 self_test.py; echo exit=$?
~~~

The checker scans each file given on the command line.
Any file given is scanned as text regardless of
extension.

## Rules

- A line is flagged once if its last character is a
  space or a tab.
- A line consisting only of spaces/tabs is flagged.
  An empty line is clean.
- Line endings are not flagged, and a final line
  with no newline is checked the same as any other
  line.
- Lines inside fenced code blocks or blockquotes
  are checked the same as any other line. Markdown
  hard line breaks (two trailing spaces) are not
  exempted: the rule is purely mechanical.

Each offending line is reported on its own line, in
line-number order:

~~~text
TRAILING_WS <source>:<line>
~~~

## Exit codes

- `0`: no line ends with a space or tab.
- `1`: at least one `TRAILING_WS` line, or an input
  file is missing/unreadable (an `ERROR ...` line
  is printed).
- `2`: usage error (no files, or an option-like
  argument).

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
