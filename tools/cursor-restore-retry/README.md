# cursor-restore-wrap

Wraps a caller-supplied command with bounded retries (default
3 attempts), a per-try timeout (default 10 seconds) and a log
file recording each attempt and whether the restore completed.
Stdlib only. It runs only the command you pass after `--`.

## Use

~~~text
python3 cursor_restore_wrap.py [--log LOG] [--retries N] [--timeout SECONDS] -- COMMAND [ARGS...]
python3 self_test.py; echo exit=$?
~~~

- `--retries N`: total attempts, minimum 1 (default 3). Retries
  stop early on the first exit code 0.
- `--timeout SECONDS`: per-try timeout (default 10). A timed-out
  try counts as a failed attempt and the next try starts.
- `--log LOG`: appends one line per attempt (attempt number,
  started_at, exit_code, timed_out, error) plus a final
  `restore_completed=True/False` line. Without `--log`, results
  are only printed.
- Exit codes: 0 restore completed, 1 not completed after all
  attempts, 2 usage/invalid arguments.

Library use: `run_restore(command_list, retries=3, timeout=10.0, log_path=None)`
returns a dict with `attempts`, `attempts_used` and
`restore_completed`. It raises ValueError only for invalid
arguments; failed/timed-out attempts are recorded, not raised.

## Untested / not confirmed

- Local `python3 self_test.py`: UNRUN in this step; no local
  pass claimed (see ARTIFACTS.md). Supplied runner record:
  state=passed, 2026-12-03 02:07 UTC, run 47017154448,
  'Results: 21/21 checks passed' - runner output, not local.
- Any real restore command/system: UNTESTED by design. The
  self-test uses only fake commands (`sys.executable` running
  temp-dir scripts that succeed, fail, or sleep).
- stdin is not forwarded to the wrapped command (stdout/stderr
  are captured, last 500 chars kept per attempt in the result).
- Concurrent writers to the same log file are not locked.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this
folder and paste exact stdout/exit. Then test against a real
command you choose, e.g. a harmless version command, and
inspect the log before using it for any real restore.
