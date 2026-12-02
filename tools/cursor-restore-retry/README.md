# cursor-restore-guard

Stdlib-only offline wrapper for a login/startup
cursor-restore command: bounded retry with a per-attempt
timeout, no shell, and a JSON-lines completion log.

This tool never invents or fetches a cursor-restore
command. The command comes only from a JSON plan file you
supply, as an argv list. Review the plan before running it
against a real system; the self-test runs only throwaway
fixture scripts in a temp dir.

## Use

~~~text
python3 cursor_restore_guard.py PLAN.json [--log LOGFILE] [--dry-run]
python3 self_test.py; echo exit=$?
~~~

Plan JSON fields:

- `command` (required): non-empty argv list of strings,
  e.g. `["/path/to/restore-cursor", "--session", "main"]`.
  A shell string is rejected; shell=False is always used.
- `name`: label used in the log (default `cursor-restore`).
- `max_attempts`: integer 1-10 (default 3).
- `timeout_s`: per-attempt seconds, 0.1-60 (default 10).
- `retry_delay_s`: delay between attempts, 0-10 (default 0.5).
- `success_exit_codes`: exit codes counted as success
  (default `[0]`).

Example plan (`plan.json`, illustrative only - the binary
path is a placeholder, not a real command):

~~~json
{
  "name": "login-cursor-restore",
  "command": ["/path/to/restore-cursor", "--session", "main"],
  "max_attempts": 3,
  "timeout_s": 10,
  "retry_delay_s": 0.5,
  "success_exit_codes": [0]
}
~~~

~~~text
python3 cursor_restore_guard.py plan.json --log restore.log
~~~

Log format: one JSON object per line - an `attempt` line per
execution (`attempt`, `exit_code`, `timed_out`,
`duration_ms`) plus a final `completed` or `failed` line
(`attempts`, `final_exit_code`). `--dry-run` validates the
plan and writes a single `planned` line without executing.
Exit codes: 0 completed/planned, 1 failed, 2 invalid plan.

## ARTIFACTS (UNRUN record for this build step)

- Local run of `python3 self_test.py; echo exit=$?` in this
  step: **UNRUN** (no execution was performed in this step).
  No stdout, no numeric exit code, and no pass is claimed.
- Real cursor-restore command run: **UNRUN** by design; no
  system command was executed and none is claimed.
- A separate ARTIFACTS.md file is deferred to the next step
  (4-file commit limit for this step); this section is the
  record it will carry, updated with the runner result.

## Untested / not confirmed

- Whether this version passes `python3 self_test.py`
  locally: UNCONFIRMED until the owner/runner runs it.
- Behaviour against any real cursor-restore binary:
  UNTESTED. No real command, session, or startup hook was
  supplied, so real exit codes, output, and timing are
  unknown; the log fields are as implemented and self-tested
  only against fixtures.
- Concurrent log writes from parallel guard processes:
  UNTESTED (append mode is used; no locking is attempted).
- Nothing fetched, uploaded, or posted; no dataset URL exists.

## Left for the owner

Write your real plan JSON (review the argv by hand), run
`python3 self_test.py; echo exit=$?` unedited in this folder
and paste exact stdout/exit, then run
`python3 cursor_restore_guard.py <plan.json> --dry-run --log restore.log`
and check the `planned` log line, and only then run without
`--dry-run`.
