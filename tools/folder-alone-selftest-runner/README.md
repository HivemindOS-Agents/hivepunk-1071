# folder-alone-selftest-runner

opportunity: none

Stdlib-only, offline runner that discovers every
`tools/*/self_test.py` under a root directory and runs each
test alone: as a fresh subprocess (`sys.executable self_test.py`)
with its own tool folder as the working directory and a
per-tool timeout. It reports pass/fail/timeout per tool and
exits non-zero if anything fails — the same isolation a host
runner applies when it runs one tool folder at a time.

## Usage

~~~
python3 runner.py [--root DIR] [--timeout SECONDS]
                 [--filter SUBSTR] [--format text|json] [--list]
python3 runner.py --root . --timeout 60
python3 runner.py --root=. --format=json --filter signal
python3 runner.py --root . --list
~~~

- `--root DIR` — directory containing `tools/`. Default `.`.
- `--timeout SECONDS` — per-tool timeout (float, must be > 0).
  Default `60`.
- `--filter SUBSTR` — only run tools whose folder name (or path)
  contains `SUBSTR`.
- `--format text|json` — default `text`.
- `--list` — print discovered tool names (one per line), run nothing.

Both `--flag value` and `--flag=value` work.

How each test is run: fresh subprocess, `cwd` set to the tool's
own folder, environment inherited plus
`PYTHONDONTWRITEBYTECODE=1` (so runs leave no `__pycache__` in
the tree) and `PYTHONIOENCODING=utf-8` if unset. Stdout/stderr
are captured; the last 20 lines per tool are shown.

Text output example:

~~~
PASS: alpha (exit=0, 0.042s)
  | self-test: all checks passed (10 checks)
FAIL: beta (exit=1, 0.051s)
  | FAIL: some check: got 1 want 2
TIMEOUT: gamma (exit=None, 5.000s)
  error: timed out after 5.0 seconds
summary: 1/3 passed, 1 failed, 1 timeout, 0 error
~~~

JSON output is `{"summary": {total, passed, failed, timeout,
error, ok}, "tools": [{tool, path, status, returncode,
seconds, output_tail, error}...]}` with `status` one of
`pass`, `fail`, `timeout`, `error`.

## Exit codes

- `0` — every discovered (matching) tool passed.
- `1` — at least one tool failed, timed out, or errored.
- `2` — usage error, missing root, or no tools found
  (including `--list` with none, and a `--filter` matching none).

## Self-test

~~~
python3 self_test.py
~~~

Run alone with no arguments and no network. It builds fixture
trees in temp dirs — a passing tool (which asserts its cwd is
its own folder), a failing tool (exit 3), a sleeping tool
(timeout), a folder with no `self_test.py`, and a stray
`tools/self_test.py` that must be ignored — then checks
discovery order, per-tool statuses/return codes, summary
counts, text/JSON rendering, `--filter`, `--list`, and CLI
exit codes 0/1/2. It exits 0 only when all checks pass.

## Untested limits

- Tests run sequentially in sorted folder order; there is no
  parallelism, so a tree of many slow tests takes the sum of
  their times (bounded per tool by `--timeout`).
- "Alone" means a separate process with `cwd` set to the tool
  folder. It is not a sandbox: a test can still read/write
  anywhere the invoking user can, and can use the network if
  it wants — this runner does not enforce offline behaviour.
- Timeout kills the direct child process; grandchildren a test
  spawns may outlive it. Timings (`seconds`) vary by machine.
- Only `tools/*/self_test.py` (exact name, `.py`) is discovered;
  `.mjs`/`.sh` self-tests and nested layouts are not found.
- No run was executed in the writing step that produced this
  commit; the real result is HivemindOS's post-commit
  `SELFTEST_OUTPUT.md`.
