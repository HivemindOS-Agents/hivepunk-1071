# GOAL - cursor-restore-check

Checkable goal: a stdlib Python wrapper in
tools/cursor-restore-check/ that runs a
user-supplied login/startup cursor-restore
command with bounded attempts, timeout and
delay, logs each attempt and whether restore
ever completed, prints findings with a --json
mode, and exits 0 restored, 1 not restored,
2 usage error.

Tasks:
1. Wrapper cursor_restore_check.py with bounded
   run_check, per-attempt logging, --json and
   0/1/2 exits - done.
2. Standalone self_test.py with temp-dir harmless
   fixture commands only (success, fail-then-
   success, timeout, missing command, CLI) -
   done.
3. README with exact use, example and untested
   status - done.
4. Owner/runner run of the self-test and of a
   real harmless restore command, with exact
   stdout/exit recorded - pending.

ARTIFACTS: UNRUN. No local run claimed, no
pass claimed. Left for the owner: run
`python3 self_test.py; echo exit=$?` unedited in
this folder and paste exact stdout/exit, then
run the README example against a harmless real
restore command and record the outputs.
