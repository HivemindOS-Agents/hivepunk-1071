# GOAL - trailing-whitespace-check

Why chosen: after heading, table, and release checks,
a trailing-whitespace / final-newline checker is
the next small, concrete offline document check: it
catches invisible editing leftovers and the common
missing-final-newline diff noise.

Checkable goal: stdlib-only tool in
tools/trailing-whitespace-check/ that scans one or
more text/Markdown files, reports every line ending
in a space or tab and any non-empty file missing a
final newline as file:line findings, exits 0 if
clean, 1 if findings or unreadable, 2 on usage, with
a `--json` mode.

Done criteria:
- [x] Offline checker (stdlib only, no network,
      read-only) with documented rules.
- [x] Findings name file, line, column, and type;
      CRLF handled (CR is not trailing whitespace).
- [x] self_test.py: standalone, temp-dir fixtures
      only, no args, no network; covers clean,
      trailing space/tab, missing final newline,
      both kinds, empty/newline-only, CRLF, leading
      whitespace, unreadable/invalid UTF-8/directory,
      aggregation, CLI exits 0/1/2, JSON.
- [x] README.md: use, rules, untested.
- [ ] Owner local run recorded with exact
      stdout/exit (UNRUN in this step; no local
      pass claimed).

Tasks (4):
1. Trailing-whitespace / final-newline checker with
   file:line findings and exit 0/1/2 - done.
2. Standalone temp-fixture self-test - done.
3. README (use, rules, untested) and this GOAL - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files committed in this step: trailing_check.py,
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
fails, fix trailing_check.py only (never self_test.py
or fixtures), rerun, and update this ARTIFACTS
section.
