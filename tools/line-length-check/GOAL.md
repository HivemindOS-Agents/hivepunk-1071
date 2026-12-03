# GOAL - line-length-check

Why chosen: after heading, table, release,
 trailing-whitespace and line-length-adjacent
checks, a max-line-length checker is the next
small, concrete offline document check: long
lines hurt diffs and review on narrow displays.

Checkable goal: stdlib-only tool in
tools/line-length-check/ that scans one or more
text/Markdown files, reports every line longer
than a configurable max (default 100) as
file:line:length, exits 0 if clean, 1 if findings
or unreadable/invalid UTF-8, 2 on usage, with a
`--json` mode and multiple-path support.

Done criteria:
- [x] Offline checker (stdlib only, no network,
      read-only) with documented rules.
- [x] Findings name file, line, and length;
      exact-limit lines are clean; CRLF handled.
- [x] self_test.py: standalone, temp-dir fixtures
      only, no args, no network; covers clean,
      exact-limit, over-limit, custom max, empty
      file, unreadable/binary/directory, CLI
      exits 0/1/2, JSON.
- [x] README.md: use, rules, untested.
- [ ] Owner local run recorded with exact
      stdout/exit (UNRUN in this step; no local
      pass claimed).

Tasks (4):
1. Line-length checker with file:line:length
   findings and exit 0/1/2 - done.
2. Standalone temp-fixture self-test - done.
3. README (use, rules, untested) and this GOAL - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files committed in this step: line_length_check.py,
self_test.py, README.md, GOAL.md (this file,
including this ARTIFACTS section; a separate
ARTIFACTS.md would be a 5th file and is not
committed). No fixture files are committed; the
self-test builds its fixtures in a temp dir.

Local run status: UNRUN - no execution was available
in this step, so `python3 self_test.py` has not
been run here, no stdout/exit are quoted, and no
pass is claimed or invented. Nothing fetched,
published or posted.

Exact owner command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Left for owner: run that command unedited in this
folder and paste exact full stdout/exit; if it
fails, fix line_length_check.py only (never
self_test.py or fixtures), rerun, and update this
ARTIFACTS section.
