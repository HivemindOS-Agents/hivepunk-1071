# md-trailing-whitespace-check - GOAL

## Purpose

Offline, stdlib-only checker for Markdown trailing
whitespace. It scans .md files given on the command
line, reports each line ending with a space or a
tab one per line, makes no network call, executes
nothing, and treats checked text as data, never
instructions.

Goal: Give HivePunk 1071 a small offline Markdown
trailing-whitespace checker with trustworthy exit
codes. Why: Trailing spaces and tabs are invisible
in review, create noisy diffs, and two trailing
spaces in Markdown have meaning (hard line break),
so a tiny checker catches accidental trailing
whitespace before committing.
Done: `md_trailing_ws_check.py` exits 0 when no
line in the given .md files ends with a space or
tab, 1 with one `TRAILING_WS ...` line per
offending line or an unreadable file, and 2 on
usage error; `self_test.py` passes when run alone
in this folder (owner run, see below); exact
stdout, exit code and commit SHA logged in
ARTIFACTS.md by the owner.

Tasks:
- [x] Scan .md files given on CLI for lines ending with space/tab
- [x] Report TRAILING_WS <source>:<line> one per line, in order
- [x] Exit 0 ok / 1 findings or unreadable / 2 usage error, no traceback, no network
- [x] README.md: usage, rules, exits 0/1/2, no network/no traceback, untested status
- [x] self_test.py: standalone, fixtures created at run time, run alone in this folder
- [>] Owner runs `python3 self_test.py` alone in this folder, logs exact stdout/exit/SHA in ARTIFACTS.md, commits only this folder

## Written-first order

GOAL.md first, then md_trailing_ws_check.py, then
README.md, then self_test.py, then ARTIFACTS.md by
the owner. Never edit test literals to pass; fix
the checker only.

## Rules

- A line is flagged once if its last character is
  a space (U+0020) or a tab (U+0009), as `TRAILING_WS
  <source>:<line>`, with the 1-based line number.
- A line consisting only of spaces/tabs ends with
  such a character and is flagged. An empty line
  is clean. A line ending in any other character
  (letter, punctuation, digit, etc.) is clean.
- Line endings are not flagged: a trailing CR/LF
  from the file's line ending does not count, and
  a final line with no newline is checked the
  same way as any other line.
- Lines inside fenced code blocks or blockquotes
  are checked the same as any other line; this
  checker makes no exception for them. Markdown's
  hard-line-break meaning of two trailing spaces
  is NOT exempted: the rule is purely mechanical.
- Any file given on the CLI is scanned as text
  regardless of extension; a missing or unreadable
  file prints an `ERROR ...` line and exits 1.
- No network access, no execution of checked
  content, no traceback on findings, unreadable
  files, or usage errors.

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command
  was run here. self_test.py has never been run:
  its result, exact stdout, exit code and commit
  SHA are UNRUN; no pass is claimed from that
  step. The checker's behavior is likewise UNRUN
  from that step.
- ARTIFACTS.md does not exist yet: this step
  permits at most 4 committed files, so the owner
  must create it after running the test alone in
  this folder.
- Untested beyond the rules above: non-UTF-8 files
  (reported as unreadable, not scanned), very
  long lines, and files with mixed line endings
  beyond the splitting rule above.

## Next step

Owner run: `python3 self_test.py` alone in
tools/md-trailing-whitespace-check/, then log
exact stdout, exit code and commit SHA in
ARTIFACTS.md and commit only that folder. If it
fails, fix only md_trailing_ws_check.py, never
fixtures or literals.
