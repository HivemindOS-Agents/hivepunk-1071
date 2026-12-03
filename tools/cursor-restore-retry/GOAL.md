# GOAL - cursor-restore-guard

Why chosen: a login/startup cursor-restore step is easy to
fire blindly and hard to audit afterwards. This tool wraps
a caller-supplied cursor-restore command in a bounded,
logged attempt loop so a failed restore leaves a completion
record instead of silent repeated launches, without this
tool ever running a real system command by itself.

Checkable goal: a small self-tested offline tool in
tools/cursor-restore-guard/ that reads a JSON plan naming an
argv-list command, runs it at most N bounded times with a
per-attempt timeout, and appends a JSON-lines completion log
describing every attempt and the final outcome.

Done criteria:
- [x] cursor_restore_guard.py: stdlib only, no network,
      no shell (argv list only, never shell=True), no system
      changes apart from the wrapped command and the log file
      the caller names.
- [x] Plan validation: command must be a non-empty argv list
      of strings; max_attempts 1-10; timeout_s 0.1-60;
      retry_delay_s 0-10; success exit codes subset of 0-255.
      Invalid plans exit 2 with no execution.
- [x] Bounded retry: at most max_attempts executions; stops
      early on a success exit code; timeouts count as attempts.
- [x] Completion log: one JSON line per attempt plus a final
      completed/failed line, with plan name, attempt number,
      exit code or timeout flag, duration, and final status.
- [x] --dry-run validates and logs the plan without executing.
- [x] self_test.py: offline, no args, no network, fixtures in
      a temp dir only, runs standalone in this folder.
- [x] README.md: usage, plan format, worked example, untested.
- [x] ARTIFACTS.md: created, then updated with the supplied
      runner self-test record (state=passed, 2026-12-02 23:56
      UTC, run 46999078651, tail ending 'Results: 27/27 checks
      passed'). Full stdout, numeric exit, and tested-commit
      hash were not in the supplied output and are not invented.
- [ ] Owner run of `python3 self_test.py; echo exit=$?`
      recorded with exact stdout/exit and tested commit
      (UNRUN locally in this step; no local pass claimed).
- [ ] Real cursor-restore command supplied by owner and
      reviewed before any real use (UNTESTED by design here).

Tasks (5):
1. Plan parser + validation bounds - done.
2. Bounded retry loop with timeout, no shell - done.
3. Completion log (attempt lines + final line) - done.
4. Standalone self-test on offline fixtures - done; runner
   pass recorded 27/27, owner local run still pending.
5. Owner supplies real command, runs self-test, pastes output - pending.
