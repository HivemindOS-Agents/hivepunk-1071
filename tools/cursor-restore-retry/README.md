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
  The last evidence line in the file wins. JSON-lines attempt
  records with a `completed` field (the retry tool's format)
  are also evidence: `completed: true` -> COMPLETED,
  `completed: false` -> NOT_COMPLETED.
- Attempt numbers come from `attempt N`, `retry N`, `try N`, or
  a JSON `attempt` field; the last one seen is `last_attempt`.
- No evidence (empty file, unrelated text, unreadable/missing
  file) -> UNKNOWN. UNKNOWN is a report, never a guess.
- With several files, the overall status is the last decided
  (non-UNKNOWN) file in argument order, else UNKNOWN.
- Exit codes: 0 COMPLETED, 1 NOT_COMPLETED, 2 UNKNOWN or no
  files given.

## Examples

This commit carries 4 files, so the examples/ contents are
shown here and recreated as temp files by self_test.py
(SAMPLE_JSONL / STALLED_JSONL) rather than as a separate
folder in this commit. Save them as `examples/` if you want
them on disk.

### examples/omarchy-startup-snippet.txt (illustrative, UNTESTED live)

~~~text
# Omarchy/Hyprland startup config (illustrative snippet only,
# not a verified Omarchy config format - adapt to your
# startup.conf / autostart entries; live behaviour UNTESTED).
# On login, run the retry wrapper around your restore command
# and keep its JSONL log for cursor_restore_diag.py:

# exec-once = python3 ~/tools/cursor-restore-retry/cursor_restore_retry.py \
#   --max-attempts 3 --timeout 5 --delay 1 \
#   --log ~/.local/share/cursor-restore-retry.jsonl \
#   -- hyprctl eval "hl.dsp.cursor.invisible(false)"
~~~

### examples/sample_attempts.jsonl

~~~text
{"attempt": 1, "command": ["hyprctl", "eval", "hl.dsp.cursor.invisible(false)"], "completed": false, "duration_sec": 5.0, "returncode": null, "stderr": "", "stdout": "", "timed_out": true}
{"attempt": 2, "command": ["hyprctl", "eval", "hl.dsp.cursor.invisible(false)"], "completed": false, "duration_sec": 5.0, "returncode": null, "stderr": "", "stdout": "", "timed_out": true}
{"attempt": 3, "command": ["hyprctl", "eval", "hl.dsp.cursor.invisible(false)"], "completed": true, "duration_sec": 0.12, "returncode": 0, "stderr": "", "stdout": "ok", "timed_out": false}
~~~

### What cursor_restore_diag.py reports on this sample

~~~text
$ python3 cursor_restore_diag.py examples/sample_attempts.jsonl
status: COMPLETED        # exit 0; last record is completed=true
last_attempt: 3
attempts_seen: [1, 2, 3]

$ python3 cursor_restore_diag.py examples/sample_stalled.jsonl  # first 2 lines only
status: NOT_COMPLETED   # exit 1; every attempt timed out
last_attempt: 2

$ python3 cursor_restore_diag.py some_file_with_no_evidence.txt
status: UNKNOWN          # exit 2; never guessed
~~~

The self-test asserts exactly these three verdicts on temp
copies of the sample (COMPLETED/last_attempt 3, NOT_COMPLETED/
last_attempt 2, UNKNOWN), so the README claim is checked
without any live Hyprland session.

## Runner output (this step)

Requested command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Local execution in this step: **UNRUN** (no execution available
in this step). No stdout and no numeric exit code were produced
locally, and none are invented here. No pass is claimed.
Supplied runner record at step start for this folder:
selfTest state=pending, no output, no run URL, no ranAt.

## Fix made in this step (by inspection, not by a run)

self_test.py contained a syntax error on the
JSON-without-completed check: the expression juxtaposed a
`diagnose_text(...)` call with an empty string literal
(`""==""`) inside a conditional, which cannot parse, so the
test would fail before running any check. That one line was
corrected to the plain intended check:

~~~text
check(d.diagnose_text('{"attempt": 1, "returncode": 0}')["status"] == d.UNKNOWN, "JSON without completed field -> UNKNOWN")
~~~

No production code was changed. The remaining checks were
traced by hand against cursor_restore_diag.py and match its
behaviour as written; that trace is not a test run.

## Untested / not confirmed

- Local `python3 self_test.py` in this step: UNRUN. Whether the
  corrected test passes is UNCONFIRMED until it is run.
- Live run on Omarchy/Hyprland against a real user log or
  `hyprctl` output: UNTESTED. Exact log wording on a live
  session is UNCONFIRMED - an unrecognised log will correctly
  report UNKNOWN, not a guess.
- The startup snippet above is illustrative config, not a
  verified Omarchy startup.conf/autostart format: UNTESTED.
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
