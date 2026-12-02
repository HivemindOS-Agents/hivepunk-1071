# GOAL - cursor-restore-diag

Checkable goal: a small self-tested offline script in tools/
reads user-supplied cursor-restore status/log files for
omacom/omarchy issue 19282 and reports whether the restore
completed, the last attempt seen, and UNKNOWN when evidence is
missing - complementing tools/cursor-restore-retry/ (which runs
the command) by diagnosing logs after the fact.
Ask: https://github.com/omacom/omarchy/issues/19282

Symptom covered: the startup cursor restore starts but never
completes, is never retried, and cursor:invisible stays true.
This tool only parses files the caller passes; it runs no
command, changes no system, uses no network.

Done criteria:
- [x] cursor_restore_diag.py: COMPLETED / NOT_COMPLETED / UNKNOWN
      from the last evidence line; attempt numbers and last
      attempt reported; missing/unreadable files -> UNKNOWN.
- [x] self_test.py: offline, no args, no network, temp files only.
- [ ] Owner/runner run of `python3 self_test.py` pasted with exact
      stdout/exit in README.md (UNRUN at time of writing).
- [ ] Live Hyprland/Omarchy log run (UNTESTED: no live session or
      real user log available in build step).

Tasks:
1. Evidence patterns (invisible true/false, restored, timed out) - done.
2. Attempt / last-attempt parsing - done.
3. UNKNOWN on empty, evidence-free, or unreadable input - done.
4. Real Omarchy log check - awaiting owner.
