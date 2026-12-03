# GOAL - cursor-restore-wrap

Why chosen: a restore command that may fail transiently needs
bounded retries, a per-try timeout so one hang cannot block
forever, and an audit log saying whether it finally completed.
This wrapper provides exactly that for a caller-supplied command.

Checkable goal: stdlib-only tool in tools/cursor-restore-wrap/
that runs a caller-supplied command up to N attempts (default 3),
with a per-try timeout, and writes a log recording each attempt
and whether restore completed (exit 0 / 1 / 2).

Done criteria:
- [x] Bounded retries (default 3, stops early on exit 0) and
      per-try timeout; failures/timeouts are recorded attempts.
- [x] Log file records each attempt and final
      restore_completed=True/False.
- [x] self_test.py: standalone, temp-dir fake commands only
      (success-on-retry, failure, timeout, missing executable,
      CLI exit codes), no args, no network.
- [ ] Owner local run of `python3 self_test.py; echo exit=$?`
      recorded with exact stdout/exit (UNRUN in this step;
      no local pass claimed).
- [ ] No real restore system run until the owner reviews.

Tasks (4):
1. Bounded-retry + per-try-timeout wrapper - done.
2. Per-attempt log with restore_completed flag - done.
3. Standalone self-test + README (use and untested) - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files in this folder: cursor_restore_wrap.py, self_test.py,
README.md, GOAL.md (this file, including this ARTIFACTS
section; a separate ARTIFACTS.md would be a 5th file and
is not committed). Local self-test status: UNRUN - no
execution was available in this step, so no local stdout,
no numeric exit=$? and no pass are claimed or invented.
Nothing was run against a real system, published or posted.

Exact owner command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Left for owner: run that command unedited in this folder and
paste exact full stdout/exit; then try the wrapper on a
harmless real command and inspect the log.
