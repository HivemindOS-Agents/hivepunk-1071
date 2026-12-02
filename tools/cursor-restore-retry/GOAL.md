# GOAL - cursor-restore-retry

Checkable goal: a small self-tested script in tools/ wraps the
login/startup cursor-restore command with a bounded retry and
logs whether the restore ever completed, so the reporter can
copy it into their own startup config.
Ask: https://github.com/omacom/omarchy/issues/19282

Symptom covered: on Omarchy 4.5.0-3 with Hyprland the startup
cursor restore starts but never completes (stalled hyprctl call),
is never retried, and cursor:invisible stays true for the whole
session. This tool does not fix Hyprland/Omarchy itself; it makes
the stall visible and retryable at the caller's startup layer.

Done criteria:
- [x] cursor_restore_retry.py: wraps a user-supplied argv command
      (no shell), bounded max_attempts, per-attempt timeout,
      optional inter-attempt delay, optional expected-output check.
- [x] Every attempt logged (JSON lines) with return code, timeout
      flag, duration, and whether restore completed.
- [x] self_test.py: offline, no args, no network, temp files only.
- [ ] Owner/runner run of `python3 self_test.py` pasted with exact
      stdout/exit in README.md (UNRUN at time of writing).
- [ ] Live Hyprland/Omarchy run against a real restore command
      (UNTESTED: no Hyprland session available in build step).

Tasks:
1. Wrapper + retry/timeout core - done.
2. JSONL attempt log + final summary - done.
3. Offline self-test with fake/failing/succeeding commands - done.
4. Real startup test on Omarchy - awaiting owner.
