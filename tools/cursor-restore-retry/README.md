# cursor-restore-check

Offline, stdlib-only checker that reads a saved cursor/login restore
log file (plain text; nothing in it is executed, no network, no
system calls) and reports whether restore completed, retry count,
last marker, and provenance fields.

Note: this step worked in tools/cursor-restore-retry/ (the open
tool folder). Progress also named tools/cursor-restore-check/;
the owner should reconcile the two names.

## Goal

In tools/cursor-restore-retry/ only: run python3 self_test.py
unedited, record exact stdout/exit in ARTIFACTS.md, update
README.md/GOAL.md if results differ, fix only genuine checker
bugs, commit only that folder; no network, publish, post, or
other folders.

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
`last-marker: <name>`, `source <text>` / `source=<text>` /
`source: <text>` (whitespace, `=` and `:` separators are
all accepted - fixed in this step: previously only `:`/`=`
were accepted, so `source saved-export ...` returned
source=None and the self-test crashed).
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
last_marker=sync-done, source starts with saved-export,
ok=true, exit 0.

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

- UNTESTED in this writing step: no command was run here and no
  new pass is claimed after the SOURCE_RE fix. The latest
  supplied runner result is the failure recorded in
  ARTIFACTS.md (2026-12-03 17:40 UTC, run 47165033398).
  Exact stdout/exit for `python3 self_test.py` after the fix
  is UNRUN here; the host self-test runner result will be
  supplied after commit.
- Untested paths: non-UTF8 content beyond the self-test's synthetic
  bytes case, very large logs, CRLF logs, and real cursor/login log
  formats (none was fetched or examined here; the recognised line
  forms above are the only ones claimed).
- Provenance `source` is UNKNOWN when the log has no source line;
  this checker does not verify where the log came from.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this folder,
paste exact stdout/exit into ARTIFACTS.md, update GOAL.md if the
result differs, reconcile the folder name with
tools/cursor-restore-check/, and supply a real saved log
(redacted) if you want the recognised forms extended.
