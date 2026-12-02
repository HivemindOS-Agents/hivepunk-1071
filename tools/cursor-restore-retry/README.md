# cursor-restore-retry

opportunity: opp-1071-303
ask: https://github.com/omacom/omarchy/issues/19282

Wraps a user-supplied login/startup cursor-restore command with
bounded retries and a timeout, and logs each attempt plus whether
the restore ever completed. Built for the symptom in
omacom/omarchy issue 19282: the startup restore never completes,
is never retried, and the cursor stays invisible all session.
Stdlib only, no network, no shell, no system changes — it only
runs the argv you pass after `--`.

## Use

~~~text
python3 cursor_restore_retry.py --max-attempts 3 --timeout 5 \
    --delay 0.5 --log cursor-retry.jsonl -- <restore command...>
python3 self_test.py; echo exit=$?
~~~

- Completed = exit code 0, no timeout, and (if `--expect-output
  TEXT` is given) that text in the command's stdout.
- Each attempt is appended to the log as one JSON line; a final
  summary line records `completed` and `attempts_made`.
- Exit codes: 0 restore completed, 1 not completed after all
  attempts, 2 bad usage/no command. Non-zero exit, timeout, or a
  missing executable all count as not completed and are retried.
- Copying it into a startup config is the owner's step: point
  CMD at their own restore command. This tool never edits any
  startup file itself.

Example startup-style invocation (illustrative argv, not tested
on Hyprland):

~~~text
python3 cursor_restore_retry.py --max-attempts 3 --timeout 5 \
    --log ~/.local/share/cursor-restore-retry.jsonl -- hyprctl eval "..."
~~~

## Runner output (this step)

Requested command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Local execution in this step: **UNRUN** (no execution available
in this step). No stdout and no numeric exit code were produced
locally, and none are invented here. No pass is claimed.

Supplied tools data for this folder at the start of this step:
selfTest state=pending, with no stdout/output and no run URL
supplied. That pending record is not a pass and is not claimed
as local output.

No code change in this step: there was no failing stdout/exit
to fix from, so `cursor_restore_retry.py` and `self_test.py`
were carried over unedited (smallest-fix rule). See ARTIFACTS.md.

## Untested / not confirmed

- Local `python3 self_test.py` in this step: UNRUN.
- Live run on Omarchy/Hyprland against a real restore command:
  UNTESTED. Whether a retry there clears `cursor:invisible` is
  UNCONFIRMED — retrying only helps if the restore succeeds on a
  later attempt; a permanently stalled hyprctl will still fail
  after `max_attempts`, but the log will show that plainly.
- The exact restore command from issue 19282/PR 19319 is not
  included here; the caller supplies their own.
- Nothing uploaded or posted; no dataset URL exists.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this folder
and paste exact stdout/exit, then try the wrapper on the real
startup restore command on an Omarchy session and check the log.
