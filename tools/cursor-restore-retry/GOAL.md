# GOAL - cursor-restore-wrap

Checkable goal: an offline retry wrapper in
tools/cursor-restore-retry/ that runs a supplied
restore command with bounded attempts and backoff,
writes a timestamped attempt log, and exits 0 only
when the restore succeeds.

Done criteria:
- [x] Wrapper `cursor_restore_wrap.py` (stdlib only,
      no network) with configurable attempts/backoff,
      timestamped attempt log, exit 0 on success,
      1 when retries are exhausted, 2 on usage.
- [x] Standalone `self_test.py` with temp-dir
      fixtures only; supplied HivemindOS run showed
      25/27 (2 fixture-isolation failures, fixed in
      self_test.py in this step); rerun UNRUN, see
      ARTIFACTS.
- [x] README with exact use and example commands,
      marked untested.
- [ ] Owner local run recorded with exact full
      stdout and exit code from
      `python3 self_test.py; echo exit=$?`
      run unedited in this folder. Not run in this
      step; no local exit code or local pass is
      claimed here.

Tasks:
1. Retry wrapper with attempts/backoff - done.
2. Timestamped attempt log and 0/1/2 exits - done.
3. Fix supplied self-test failures (shared counter
   fixture) and GOAL/ARTIFACTS record - done in
   this step; rerun UNRUN.
4. Owner local run with exact stdout/exit and a
   harmless example restore - pending.

ARTIFACTS: UNRUN - no local run, no pass claimed.
Left for the owner: run the self-test and example
in README.md unedited and paste exact stdout/exit
and the log contents.
