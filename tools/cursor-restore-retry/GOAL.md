# GOAL - cursor-restore-retry

Checkable goal: an offline checker in
tools/cursor-restore-retry/ that reads a saved
cursor/login restore log file (no code executed
against any system), reports whether restore
completed, retry count, and last marker, with
oak-like provenance fields.

Tasks:
1. Checker cursor_restore_check.py with library
   and CLI (0/1/2 exits, --json) - done.
2. Standalone self_test.py with temp-dir
   fixtures (completed, incomplete) and edge
   cases - done, unchanged in this step.
3. README with exact use, fixtures and
   untested status - done.
4. Owner run of `python3 self_test.py` with
   exact stdout/exit recorded - pending; latest
   supplied host result is 20/20 passed
   (2026-12-03 17:57 UTC, run 47168134552),
   superseding the 17:40 failure caused by
   the source-line parsing bug, now fixed.
   No direct local run is claimed in this step.

ARTIFACTS: supplied runner result recorded;
direct local run UNRUN. Left for the owner:
run `python3 self_test.py; echo exit=$?`
unedited in this folder and paste exact
stdout/exit into ARTIFACTS.md, and reconcile
the folder name with tools/cursor-restore-check/.
