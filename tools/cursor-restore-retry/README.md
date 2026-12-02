# cursor-restore-diag

opportunity: opp-1071-303
ask: https://github.com/omacom/omarchy/issues/19282

Offline diagnostic: reads user-supplied cursor-restore status
or log files and reports whether the restore completed
(COMPLETED / NOT_COMPLETED / UNKNOWN), the attempts seen and
the last attempt. Built for omacom/omarchy issue 19282, where
the startup restore never completes, is never retried, and
cursor:invisible stays true. Stdlib only, no network, no
subprocess, no system changes - it only reads the files you
pass. Companion to tools/cursor-restore-retry/ (which runs the
command); this one diagnoses the evidence afterwards.

## Use

~~~text
python3 cursor_restore_diag.py [--json] FILE...
python3 self_test.py; echo exit=$?
~~~

- Evidence lines: `cursor restored`, `restore completed`,
  `cursor:invisible false`, `cursor visible` -> completed;
  `cursor:invisible true`, `restore timed out/failed/stalled`,
  `cursor stays invisible`, `never completes` -> not completed.
  The last evidence line in the file wins.
- Attempt numbers come from `attempt N`, `retry N`, or `try N`;
  the last one seen is reported as `last_attempt`.
- No evidence (empty file, unrelated text, unreadable/missing
  file) -> UNKNOWN. UNKNOWN is a report, never a guess.
- With several files, the overall status is the last decided
  (non-UNKNOWN) file in argument order, else UNKNOWN.
- Exit codes: 0 COMPLETED, 1 NOT_COMPLETED, 2 UNKNOWN or no
  files given.

Example:

~~~text
python3 cursor_restore_diag.py --json ~/.local/share/cursor-restore-retry.jsonl
~~~

## Runner output (this step)

Requested command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Local execution in this step: **UNRUN** (no execution available
in this step). No stdout and no numeric exit code were produced
locally, and none are invented here. No pass is claimed.

## Untested / not confirmed

- Local `python3 self_test.py` in this step: UNRUN.
- Live run on Omarchy/Hyprland against a real user log or
  `hyprctl` output: UNTESTED. The evidence patterns cover the
  wording in issue 19282 and the retry tool's log format, but
  exact log wording on a live session is UNCONFIRMED - an
  unrecognised log will correctly report UNKNOWN, not a guess.
- Whether a completed restore actually clears the visible
  cursor on Hyprland is UNCONFIRMED by this tool; it reports
  what the files say, nothing more.
- Nothing uploaded or posted; no dataset URL exists.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this folder
and paste exact stdout/exit, then run the diagnoser on a real
log from an Omarchy session (e.g. the retry tool's JSONL and
any journal/status dump) and check the COMPLETED / UNKNOWN
verdict against what the cursor actually did.
