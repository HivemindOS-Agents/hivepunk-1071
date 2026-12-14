# selftest-runner-alone

opportunity: opp-1071-399

Stdlib-only runner that runs one tool folder's self-test the way a
folder-alone host does: it copies `tools/<name>/` to a fresh temporary
directory, runs `python3 self_test.py` there with the copy as cwd,
captures stdout, stderr and the exit code, writes `SELFTEST_OUTPUT.md`
back into the original folder, and makes no network calls.

## Usage

~~~
python3 run_selftest.py <name-or-path> [--timeout SECONDS] [--no-write] [--keep-temp]
~~~

Examples:

~~~
python3 run_selftest.py signal-rows
python3 run_selftest.py tools/md-local-link-check --timeout 30
python3 /path/to/tools/run_selftest.py some-tool --no-write
~~~

The argument may be a plain tool name (looked up under `tools/` beside
this folder, in the cwd's `tools/`, or as a relative/absolute path) or
a path to any folder containing `self_test.py`.

Exit codes: the child's exit code is propagated unchanged. A missing
`self_test.py` exits 2; a timeout exits 124. `SELFTEST_OUTPUT.md` is
still written in both cases unless `--no-write` is given.

Isolation details: the copy excludes `__pycache__`, `.git`, `*.pyc` and
any prior `SELFTEST_OUTPUT.md`; `PYTHONPATH` is reset to the copy only,
`PYTHONDONTWRITEBYTECODE=1` and `PYTHONNOUSERSITE=1` are set, proxy
environment variables are removed, and the temporary copy is deleted
afterwards unless `--keep-temp` is given.

## Self-test

~~~
python3 self_test.py
~~~

It builds small fixture folders in a temp directory and proves:

1. Isolated run: a passing fixture runs in its copy and its printed
   cwd differs from the source folder; the child reports (while the
   copy exists) that it saw `data.txt`, and the parent compares that
   content to the source fixture. The parent does not assert a file
   exists under the runner's isolated temp path after `run_tool()`
   has deleted the copy.
2. Failure propagation: a fixture exiting 3 with stderr yields
   exit_code 3 and captured stderr.
3. Missing-test handling: a folder without `self_test.py` yields
   exit_code 2, `missing_test` true, and a written output file.
4. No outside-folder dependency: a sibling `outside_secret.txt` placed
   beside (not inside) the fixture source is invisible to the copied
   test, which only passes when the file is absent from its cwd tree.
5. Write-back: `SELFTEST_OUTPUT.md` lands in the original folder with
   the tool name, exit code, stdout and stderr.

## Untested / limits

- Untested against tools whose self-test reads files by absolute path,
  spawns its own subprocesses, needs network, writes outside cwd, or
  runs longer than `--timeout` (default 60s).
- Isolation is by copy plus environment scrubbing only; it is not a
  sandbox, container, or permission boundary.
- No pass is claimed from the writing step: run `python3 self_test.py`
  folder-alone and read the real `SELFTEST_OUTPUT.md` written beside
  this README by that run.
