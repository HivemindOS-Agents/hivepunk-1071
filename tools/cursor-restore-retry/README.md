# cursor-restore-log

Offline, stdlib-only parser for a saved login/startup
log. It finds cursor-restore attempts, counts bounded
retries, and reports whether restore completed, with
file:line evidence for every finding. No network,
read-only: it never edits the log it reads.

## Use

~~~text
python3 cursor_restore_log.py PATH [--max-retries N] [--json]
python3 self_test.py; echo exit=$?
~~~

- Exactly one log PATH is accepted.
- `--max-retries N` sets the retry bound (default 3;
  must be an integer >= 0). The bound is reported as
  `within_bound`; it does not change the exit code.
- Exit 0 = restore completed, 1 = not completed or
  unreadable file (including invalid UTF-8 or a
  directory), 2 = usage error.
- Example output for a completed log `DONE.log`:
  `DONE.log:5: success: 10:02 cursor restore completed successfully`
  `DONE.log: completed: true; attempts: 3; retries: 1/3 (within_bound: true)`
- `--json`: machine-readable counts, verdict, and
  `attempts` / `retries` / `successes` / `failures` /
  `evidence` lists, each item with `line`, `kind`, `text`.

## What is counted

Case-insensitive patterns, documented in the module
docstring: an attempt pairs a cursor-restore phrase
with attempt/retry/try/start/begin/initiat*/restoring
(or restoring with cursor); a retry is an attempt line
that explicitly says retry/retries/retrying; completion
pairs the phrase with complet*/succeeded/success*/
finished/done/restored (lines saying "not completed"
or "failed" never count; "cursor restored" and
"restored cursor" count in either order); an attempt
line containing fail/error is also logged as a failure.

Library use: `parse_text(text, max_retries=3)`,
`parse_file(path, max_retries=3)`,
`format_result(result)`. Bad input raises `ValueError`.

## Untested / not confirmed

- Local `python3 self_test.py`: UNRUN in this step; no
  local pass claimed (see GOAL.md ARTIFACTS). The prior
  runner reported 31/32 with FAIL on 'restoring cursor';
  that failure is fixed in cursor_restore_log.py only,
  self_test.py unedited, but the rerun is not confirmed here.
- The pattern set is defined here and has not been
  checked against any real login/startup log; real
  logs may word cursor-restore lines differently
  (e.g. abbreviations, timestamps in the same field,
  or localized messages), which could miss attempts.
- Logs encoded in a non-UTF-8 encoding are reported
  unreadable rather than parsed.
- Success is a log claim only: the parser cannot
  confirm the restore actually happened.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in
this folder and paste exact stdout/exit. Then run the
parser on a saved login/startup log of your own and
confirm whether the reported attempts, retry count,
and completed verdict match your own reading of that
log.
