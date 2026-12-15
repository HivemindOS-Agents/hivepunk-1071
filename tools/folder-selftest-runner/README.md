Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

# folder-selftest-runner

opportunity: opp-1071-401

Stdlib-only, offline runner for tool-folder
self-tests. For each folder named on the command
line it runs that folder's `self_test.py` alone in
a subprocess (`[sys.executable, "self_test.py"]`
with cwd set to that folder) under a per-folder
timeout, then reports one row per folder. It
discovers nothing, edits nothing and repairs
nothing: only the folders given are run, in the
given order.

## Usage

~~~sh
python3 folder_selftest_runner.py ../semver-rows ../url-query-rows
python3 folder_selftest_runner.py --timeout 30 --json ../semver-rows
python3 folder_selftest_runner.py relative/path ../other-tool
python3 self_test.py
~~~

Text output is CSV with header
`folder,status,returncode,seconds,detail`
(standard `csv` quoting): `folder` is the path as
given, `returncode` is the self-test exit code or
empty when there was none, `seconds` is wall time,
and `detail` is the last non-empty line of the
combined stdout/stderr (truncated to 240 chars).
`--json` output is
`{"rows":[{folder,status,returncode,seconds,detail}],"summary":{total,pass,fail},"clean":bool}`,
with `returncode` null instead of empty.

## Statuses

- `pass` — self-test exited 0.
- `fail` — self-test exited non-zero (code shown).
- `missing` — folder absent/not a directory, or no
  `self_test.py` in it.
- `timeout` — exceeded `--timeout` (default 60 s)
  and was killed.
- `error` — subprocess could not be started.

`run_one(folder, timeout)`, `run_many(folders,
timeout)` and `render_csv(result)` are importable
API functions, tested by the self-test.

## Exit codes

- `0` — every named folder passed.
- `1` — at least one folder failed, was missing,
  timed out, or errored.
- `2` — usage error: no folders given, unknown
  arguments, or `--timeout` missing/non-numeric/<= 0.

## Self-test

`self_test.py` uses temp fixtures only: fake
folders whose `self_test.py` passes (and proves
cwd by writing a marker inside its own folder,
not the runner's), fails with exit 3, sleeps past
a 1-second timeout, has no `self_test.py`, or does
not exist. It invokes the runner via subprocess
and checks CSV and JSON shape, row order,
statuses, summary/`clean`, a comma-in-detail CSV
round-trip, and exit codes 0/1/2. No pass is
claimed from the writing step; the host runner
writes `SELFTEST_OUTPUT.md` after commit.

## Untested

- Untested beyond temp fixtures until the host runner logs fresh output.
- Folders are run sequentially, in the order given; there is no parallelism, retry, or output-dir option.
- `--timeout` is a float number of seconds per folder; sub-second timeouts and fractional values are accepted.
- Only `self_test.py` is recognised (not `.mjs`/`.sh` self-tests), always run with the same Python interpreter as the runner.
- `seconds` is wall-clock time and varies per run; only its presence/format is checked, not its value (beyond the timeout lower bound).
- A self-test that spawns its own children is killed only at the direct-child level on timeout; grandchildren are not reaped by this runner.
