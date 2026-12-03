# cursor-restore-check

opportunity: opp-1071-319

Stdlib-only wrapper that runs a user-supplied
login/startup cursor-restore command with a
bounded number of attempts, a per-attempt
timeout, and an optional delay between
attempts. It logs each attempt, records
whether the restore ever completed, and prints
findings. No network is used by the wrapper
itself; the supplied command is run as given,
without a shell, so use only commands you trust.

## Use

~~~text
python3 cursor_restore_check.py [--attempts N] [--timeout SECONDS] [--delay SECONDS] [--log FILE] [--json] -- COMMAND [ARG...]
python3 self_test.py; echo exit=$?
~~~

Defaults: `--attempts 3` (allowed 1-10),
`--timeout 10` seconds (allowed >0 and <=60),
`--delay 0` seconds (allowed 0-10). A restore
counts as completed when an attempt exits with
code 0 before its timeout; run_check stops at
the first completed attempt.

Each attempt records: attempt number, command,
status (`ok`, `failed`, `timeout`, `error`),
returncode (null on timeout/error), duration in
milliseconds, and stdout/stderr truncated to
2000 characters. With `--log FILE`, one JSON
object per attempt is appended to that file.

Text output is one line per attempt, optional
stdout/stderr lines, and a final restored flag:

~~~text
attempt 1/3: failed exit=7 duration_ms=...
restored: yes
~~~

With `--json` the same data is printed as one
JSON object: `command`, `restored`,
`attempts_used`, `attempts_allowed`, `timeout`,
`delay`, and `attempts`.

Exit codes: 0 = restore completed, 1 = not
restored (all attempts failed, timed out, or
errored, including a missing command),
2 = usage error (missing command, bad values,
unknown flag, duplicated `--json`/`--log`).

Library use: `run_check(command, attempts=3,
timeout=10.0, delay=0.0, log_path=None)` returns
the result dict and raises `ValueError` only for
bad arguments; failing commands are recorded,
not raised. `format_result(result)` formats text.

Example (from this folder, unedited; replace the
command after -- with your own restore command):

~~~text
python3 cursor_restore_check.py --attempts 3 --timeout 10 --log restore.log -- python3 -c "print('restore')"; echo exit=$?
python3 self_test.py; echo exit=$?
~~~

## Untested / not confirmed

- Supplied runner result: passed, 27/27 checks,
  at 2026-12-03 11:56 UTC, run
  https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47100703243
  (last supplied lines: `Results: 27/27 checks passed`).
- No local run is claimed in this step: no command
  above has been run here, so a local pass is
  UNCONFIRMED until the owner runs it and pastes
  exact stdout/exit.
- It only proves the supplied command exited 0
  in time; it does not verify any real cursor or
  application state. Confirm a restored verdict
  matches your own reading before relying on it.
- Signals, very long output (truncated), and
  commands that spawn background children are
  not specially handled.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited
in this folder and paste exact stdout/exit. Then
run it against your own harmless restore command
and confirm the verdict and exit code match your
own reading before relying on it.
