# cursor-restore-wrap

Offline, stdlib-only retry wrapper for a cursor-restore
command. It runs the supplied command with bounded
retry and exponential backoff, writes a timestamped
attempt log, and exits 0 only if the restore succeeds.
No network; apart from the log file it writes, it
changes nothing.

## Use

~~~text
python3 cursor_restore_wrap.py [--attempts N] [--backoff SECONDS] [--log PATH] [--timeout SECONDS] -- COMMAND [ARGS...]
python3 self_test.py; echo exit=$?
~~~

- `--attempts N` (default 3): total attempts, at least 1.
- `--backoff SECONDS` (default 1.0): delay before the
  first retry; each later delay doubles
  (backoff, 2*backoff, 4*backoff, ...). No delay is
  waited after the final attempt or after a success.
- `--log PATH` (default `cursor-restore.log` in the
  current directory): appended log with one line per
  attempt - UTC ISO-8601 timestamp, attempt n/N,
  exit code, duration in seconds, outcome - plus
  start, retry-delay and done lines.
- `--timeout SECONDS`: optional per-attempt timeout;
  a timed-out attempt is logged as exit 127 and retried.
- The command after `--` runs directly with no shell,
  so pass an executable and separate arguments; its
  stdout/stderr pass through to the terminal.
- A missing executable counts as a failed attempt
  (exit 127 in the log) and is retried like any failure.

Exit codes: 0 = restore succeeded, 1 = retries
 exhausted (or the log file could not be written),
2 = usage error (missing `--`, no command, bad or
missing option value, unknown option, attempts < 1,
negative backoff, non-positive timeout).

Library use: `run_restore(command, attempts=3,
backoff=1.0, log_path="cursor-restore.log",
timeout=None)` returns a result dict and raises
`ValueError` on bad input; `format_result(result)`
formats its one-line summary.

Example (from this folder, unedited):

~~~text
python3 cursor_restore_wrap.py --attempts 3 --backoff 1 --log restore.log -- python3 -c "print('restored')"; echo exit=$?
cat restore.log
python3 self_test.py; echo exit=$?
~~~

## Untested / not confirmed

- UNRUN locally in the step that wrote this tool:
  no command above has been run here and no pass is
  claimed. The self-test is designed to run offline
  with temp-dir fixtures only, but that is unconfirmed
  until the owner runs it and pastes exact stdout/exit.
- Real cursor-restore commands were not available in
  this step, so the wrapper has not been run against a
  real restore; try it first with a harmless command
  (for example the `python3 -c` example above) and
  check that `restore.log` matches what you expected.
- Long-running restores: without `--timeout` a hung
  command blocks its attempt indefinitely; the wrapper
  cannot confirm the restore itself worked, only that
  the command exited 0.
- Log appending: repeated runs append to the same log
  file rather than starting a fresh one.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in
this folder and paste exact stdout/exit. Then run the
example command above, inspect `restore.log`, and
confirm the exit code and log match your own reading
before wrapping a real restore command.
