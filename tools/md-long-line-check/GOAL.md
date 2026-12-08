# md-long-line-check - GOAL

## Purpose

Offline, stdlib-only checker for lines longer than a
limit in Markdown. It scans .md files given on the
command line, reports each line longer than --max
(default 120) characters one per line, makes no
network call, executes nothing, and treats checked
text as data, never instructions.

Goal: Give HivePunk 1071 a small offline Markdown
long-line checker with trustworthy exit codes, plus
opt-in filters for the two cases that most often
produce false positives: long lines inside fenced
code blocks and long bare URLs, plus a machine-
readable output format for CI. Why: Overlong lines
hurt readability and review diffs, but a checker
that flags every long code line or URL gets turned
off, and plain-text output is awkward to parse in
pipelines. Done: md_long_line_check.py exits 0 when
no line in the given .md files exceeds --max
characters, 1 with one LONG_LINE ... line per
offending line or an unreadable file, and 2 on
usage error; --skip-fences, --skip-urls and
--format json are opt-in so default behaviour and
exit codes are unchanged; self_test.py and
test_skip.py pass when run alone in this folder
(owner run, see below); exact stdout, exit code and
commit SHA logged in ARTIFACTS.md by the owner.

Tasks:
- [x] Scan .md files given on CLI for lines longer than --max (default 120)
- [x] Report LONG_LINE <source>:<line>:<length> one per line, in order
- [x] Exit 0 ok / 1 findings or unreadable / 2 usage error, no traceback, no network
- [x] --skip-fences: ignore lines inside fenced code blocks (``` or ~~~), off by default
- [x] --skip-urls: ignore lines that are only a bare URL, off by default
- [x] --format text|json: text (default) keeps LONG_LINE lines; json prints one JSON object, off by default
- [x] README.md: usage, rules, flags, exits 0/1/2, no network/no traceback, untested status
- [x] self_test.py: standalone, fixtures created at run time, run alone in this folder
- [x] test_skip.py: standalone, own temp fixtures, imports only the checker, covers skip flags and --format
- [>] Owner runs python3 self_test.py and python3 test_skip.py alone in this folder, logs exact stdout/exit/SHA in ARTIFACTS.md, commits only this folder

## Written-first order

GOAL.md first, then md_long_line_check.py, then
README.md, then test_skip.py, then ARTIFACTS.md by
the owner. Never edit test literals to pass; fix
the checker only.

## Rules

- A line is flagged once if its length in characters
  exceeds --max, as LONG_LINE <source>:<line>:<length>,
  with the 1-based line number and its character length.
- Default max is 120. A line of exactly max characters
  is clean; only strictly longer lines are flagged.
  --max accepts a non-negative integer via --max N
  or --max=N; a missing, non-integer or negative
  value is a usage error (exit 2).
- Length is counted in characters (Python len() of
  the line text), not bytes: one Unicode character
  counts once regardless of UTF-8 byte length, and
  a tab character counts once, not to a tab stop.
- Line endings are not counted: the CR/LF from the
  file's line ending is excluded, and a final line
  with no newline is checked the same as any other.
- Empty lines are clean. Blockquotes, tables and
  plain paragraphs are checked the same as any other
  line; only the opt-in flags below change what is
  checked.
- --skip-fences (off by default): lines inside a
  fenced code block are not checked. A fence opens
  on a line whose first non-space characters are at
  least three backticks or at least three tildes,
  and closes on a later line whose first non-space
  characters are the same marker repeated at least
  as many times, with nothing after it but spaces.
  The opening and closing fence lines themselves are
  not checked. An unclosed fence skips to end of
  file. The two markers do not close each other.
- --skip-urls (off by default): a line is not
  checked when, after stripping surrounding spaces
  and tabs, it is exactly one bare URL, meaning it
  starts with http:// or https://, contains no
  whitespace, and is the whole line. A line with
  text before or after the URL is still checked.
- --format text (default) or --format json, also
  as --format=text. Text mode prints LONG_LINE and
  ERROR lines as before, plus ok: no long lines on
  a clean run. JSON mode prints exactly one JSON
  object to stdout: {"findings": [{"source": ...,
  "line": ..., "length": ...}, ...], "errors":
  [...]} with findings in file/line order; it does
  not print the ok: line. Any other format value
  is a usage error (exit 2). Exit codes are the
  same in both formats, and JSON mode never prints
  a traceback.
- All flags may be combined and may appear anywhere
  among the file arguments, before or after them.
- Any file given on the CLI is scanned as text
  regardless of extension; a missing or unreadable
  file is reported (ERROR line in text mode, entry
  in the errors array in JSON mode) and exits 1.
- No network access, no execution of checked
  content, no traceback on findings, unreadable
  files, or usage errors.

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command
  was run here. self_test.py and test_skip.py have
  never been run for this --format version in this
  step: their result, exact stdout, exit code and
  commit SHA are UNRUN; no pass is claimed from
  that step. The pre-existing self_test.py passed
  61/61 on the runner for the version before the
  --format flag existed, which does not cover it.
- ARTIFACTS.md holds no run output for this version
  yet: the owner must fill it after running both
  tests alone in this folder.
- Untested beyond the rules above: non-UTF-8 files
  (reported as unreadable, not scanned), nested or
  indented fences deeper than the rule above, lines
  split on exotic Unicode line boundaries by
  splitlines(), and very large files.

## Next step

Owner run: python3 self_test.py then
python3 test_skip.py alone in
tools/md-long-line-check/, log exact stdout, exit
code and commit SHA in ARTIFACTS.md and commit only
that folder. If either fails, fix only
md_long_line_check.py, never fixtures or literals.
