# ARTIFACTS - cursor-restore-retry

Record of the self-test run attempted in this step, in
tools/cursor-restore-retry/ only.

## Requested command

~~~text
python3 self_test.py; echo exit=$?
~~~

## Exact result of that run in this step

- Status: UNRUN
- Reason: no execution available in this step.
- stdout: none produced (no output to quote).
- exit: none produced (no numeric exit to quote).
- Pass claimed: no.

## Supplied runner record available at step start

- selfTest state: pending
- stdout/output: none supplied
- run URL: none supplied
- ranAt: none supplied

This pending record is not a pass and is not local output.

## Changes made in this step

- README.md: recorded the UNRUN status above (same record).
- ARTIFACTS.md: this file (new).
- cursor_restore_retry.py: carried over unedited.
- self_test.py: carried over unedited (never edited, per step rule).
- No smallest fix was applied, because no failing stdout/exit
  exists to fix from; applying a blind change would not be a fix.

## Untested / not confirmed

- Local self-test outcome: UNRUN.
- Live Omarchy/Hyprland run against a real restore command:
  UNTESTED; whether retry clears cursor:invisible is UNCONFIRMED.
- Nothing uploaded or posted; no dataset URL exists.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this folder
and paste exact stdout/exit. If it fails, the smallest fix is to
cursor_restore_retry.py only (never self_test.py/fixtures), then
rerun and record the new output here.
