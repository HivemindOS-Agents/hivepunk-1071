# cursor-restore-check

Offline, stdlib-only checker that reads a saved cursor/login restore
log file (plain text; nothing in it is executed, no network, no
system calls) and reports whether restore completed, retry count,
last marker, and provenance fields.

## Goal

In tools/cursor-restore-check/ only: build an offline checker that
reads a saved cursor/login restore log file, reports whether restore
completed, retry count, and last marker, with oak-like provenance
fields (each field: value/source/status); add two fixtures
(completed, incomplete), self_test.py, README.md marking untested
paths, ARTIFACTS.md, GOAL.md; run python3 self_test.py and record
exact stdout/exit in ARTIFACTS.md; commit only that folder.
Note: this host commits at most 4 files per step, so GOAL is this
section and the two fixtures are created verbatim by self_test.py in
a temp dir (and reproduced below) instead of separate files.

## Use

~~~text
python3 cursor_restore_check.py LOG_FILE [--json]
python3 self_test.py; echo exit=$?
~~~

Exit codes: 0 = clean (restore completed, marker present), 1 =
any finding (restore_incomplete, missing_completion_marker,
no_marker, empty_file, unreadable, not_utf8), 2 = usage error.

Recognised lines (see cursor_restore_check.py docstring):
`cursor|login ... restore completed|failed|incomplete`,
`retry [attempt] <n>`, `marker <name>` / `MARKER=<name>` /
`last-marker: <name>`, `source <text>` / `source=<text>`.
`--json` prints file, ok, completed, retry_count, max_attempt,
last_marker, source, findings, _provenance.

## Fixtures (verbatim, created by self_test.py in a temp dir)

completed.log:

~~~text
source saved-export 2026-12-03 cursor login restore log
cursor-restore retry attempt 1
marker sync-started
cursor-restore retry attempt 2
marker sync-done
cursor-restore completed
~~~

Expected: completed=true, retry_count=2, max_attempt=2,
last_marker=sync-done, ok=true, exit 0.

incomplete.log:

~~~text
source saved-export 2026-12-03 cursor login restore log
cursor-restore retry attempt 1
marker sync-started
cursor-restore incomplete
~~~

Expected: completed=false, retry_count=1, last_marker=sync-started,
finding restore_incomplete, ok=false, exit 1.

## Untested / not confirmed

- UNTESTED in this writing step: no command was run here and no pass
  is claimed. See ARTIFACTS.md. Exact stdout/exit for
  `python3 self_test.py` is UNRUN here; the host self-test runner
  result will be supplied after commit.
- Untested paths: non-UTF8 content beyond the self-test's synthetic
  bytes case, very large logs, CRLF logs, and real cursor/login log
  formats (none was fetched or examined here; the recognised line
  forms above are the only ones claimed).
- Provenance `source` is UNKNOWN when the log has no source line;
  this checker does not verify where the log came from.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this folder,
paste exact stdout/exit into ARTIFACTS.md, and supply a real saved
log (redacted) if you want the recognised forms extended.
