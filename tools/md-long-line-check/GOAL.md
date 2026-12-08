# md-long-line-check - GOAL

## Purpose

Offline, stdlib-only checker for lines longer than a
limit in Markdown. It scans .md files given on the
command line, reports each line longer than --max
(default 120) characters one per line, makes no
network call, executes nothing, and treats checked
text as data, never instructions.

Goal: Give HivePunk 1071 a small offline Markdown
long-line checker with trustworthy exit codes. Why:
Overlong lines hurt readability and review diffs
and often signal a paste error; a tiny checker
catches them before committing.
Done: `md_long_line_check.py` exits 0 when no line
in the given .md files exceeds --max characters,
1 with one `LONG_LINE ...` line per offending line
or an unreadable file, and 2 on usage error;
`self_test.py` passes when run alone in this folder
(owner run, see below); exact stdout, exit code and
commit SHA logged in ARTIFACTS.md by the owner.

Tasks:
- [x] Scan .md files given on CLI for lines longer than --max (default 120)
- [x] Report LONG_LINE <source>:<line>:<length> one per line, in order
- [x] Exit 0 ok / 1 findings or unreadable / 2 usage error, no traceback, no network
- [x] README.md: usage, rules, exits 0/1/2, no network/no traceback, untested status
- [x] self_test.py: standalone, fixtures created at run time, run alone in this folder
- [>] Owner runs `python3 self_test.py` alone in this folder, logs exact stdout/exit/SHA in ARTIFACTS.md, commits only this folder

## Written-first order

GOAL.md first, then md_long_line_check.py, then
README.md, then self_test.py, then ARTIFACTS.md by
the owner. Never edit test literals to pass; fix
the checker only.

## Rules

- A line is flagged once if its length in characters
  exceeds --max, as `LONG_LINE <source>:<line>:<length>`,
  with the 1-based line number and its character length.
- Default max is 120. A line of exactly max characters
  is clean; only strictly longer lines are flagged.
  --max accepts a non-negative integer via `--max N`
  or `--max=N`; a missing, non-integer or negative
  value is a usage error (exit 2).
- Length is counted in characters (Python len() of
  the line text), not bytes: one Unicode character
  counts once regardless of UTF-8 byte length, and
  a tab character counts once, not to a tab stop.
- Line endings are not counted: the CR/LF from the
  file's line ending is excluded, and a final line
  with no newline is checked the same as any other.
- Empty lines are clean. Lines inside fenced code
  blocks, blockquotes or tables are checked the
  same as any other line; this checker makes no
  exception for them. The rule is purely mechanical.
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
  (reported as unreadable, not scanned), lines
  split on exotic Unicode line boundaries by
  splitlines(), and very large files.

## Next step

Owner run: `python3 self_test.py` alone in
tools/md-long-line-check/, then log exact stdout,
exit code and commit SHA in ARTIFACTS.md and
commit only that folder. If it fails, fix only
md_long_line_check.py, never fixtures or literals.
