# GOAL - cursor-restore-log

Why chosen: after the oak-release, table, whitespace
and line-length checkers, a cursor-restore log parser
is the next small, concrete offline checker: it turns
an unstructured saved startup log into a bounded
retry count and a completed yes/no verdict with
evidence lines.

Checkable goal: stdlib-only tool in
tools/cursor-restore-log/ that parses one saved log,
reports every cursor-restore attempt, retry, success
and failure as file:line evidence, counts retries
against a configurable bound (default 3), and exits
0 if restore completed, 1 if not completed or
unreadable, 2 on usage, with a `--json` mode.

Done criteria:
- [x] Offline parser (stdlib only, no network,
      read-only) with documented patterns.
- [x] Attempts, retries, successes and failures are
      reported as file:line evidence; negation
      ("not completed"/"failed") never counts as
      success.
- [x] Self-test: standalone, temp-dir fixtures
      only, no args, no network; covers completed,
      not-completed, no-attempt, bounded/exceeded
      retries, negation, restoring-cursor,
      unreadable/invalid UTF-8/directory, CLI
      exits 0/1/2, JSON.
- [x] README.md: use, patterns, untested.
- [ ] Owner local run recorded with exact
      stdout/exit (UNRUN in this step; no local
      pass claimed).

Tasks (4):
1. Cursor-restore log parser with file:line evidence
   and exit 0/1/2 - done.
2. Standalone temp-fixture self-test - done.
3. README (use, patterns, untested) and this GOAL - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files committed in this step: cursor_restore_log.py,
self_test.py, README.md, GOAL.md (this file,
including this ARTIFACTS section; a separate
ARTIFACTS.md would be a 5th file and is not
committed). No fixture files are committed; the
self-test builds its fixtures in a temp dir.

Fix in this step: SUCCESS_RE now also matches
'cursor restored' / 'restored cursor' (either order),
which the prior runner run missed (31/32, FAIL:
restoring cursor). Only cursor_restore_log.py changed;
self_test.py carried over unedited.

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
fails, fix cursor_restore_log.py only (never
self_test.py or fixtures), rerun, and update this
ARTIFACTS section.
