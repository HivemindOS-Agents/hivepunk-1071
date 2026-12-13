# folder-alone-runner

Stdlib-only, offline: run a tool folder's `self_test.py` from
inside its own folder (cwd = that folder, `PYTHONPATH` stripped,
`PYTHONNOUSERSITE=1`, so the child relies only on its own folder
plus the interpreter/stdlib) and write the exact command, exit
code and stdout/stderr to `SELFTEST_OUTPUT.md` in that folder.

## Usage
~~~
python3 folder_alone_runner.py tools/<name>
python3 folder_alone_runner.py tools/<name> --timeout 60
python3 folder_alone_runner.py <folder>|<bare-name>|<...>/self_test.py
python3 folder_alone_runner.py tools/<name> --python /path/to/python --output CUSTOM.md
~~~
- TARGET may be a folder path, `tools/<name>` relative to the
  cwd or this repo, a bare tool name, or a `self_test.py` path.
- `--timeout SECONDS` — kill and log exit 124 on timeout.
- `--python EXE` — interpreter for the child (default: current).
- `--output NAME` — output file name inside the target folder
  (default `SELFTEST_OUTPUT.md`); path separators are refused.
- Exit code: the child's exit code; 2 on usage errors, an
  unresolvable folder, or a folder with no `self_test.py`
  (still logged in-folder when a folder exists); 124 on timeout.

Programmatic: `run_folder_alone(target, python=None, timeout=None,
out_name=None)` returns `{folder, self_test, command, exit_code,
stdout, stderr, output_path, timed_out}`; `resolve_target(target)`
and `render_output(command, exit_code, stdout, stderr)` are helpers.

Output file shape:
~~~
# Self-test output

Command: `<exe> <...>/self_test.py`

Exit code: 0

## Stdout

```
<exact stdout>
```

## Stderr

```
<exact stderr>
```
~~~

## Self-test
~~~
python3 self_test.py
~~~
Uses temp dirs only: builds fake folders with passing and failing
`self_test.py` files (the passing one asserts cwd is its own
folder and reads a sibling file), checks `SELFTEST_OUTPUT.md`
contents, exit-code mirroring, CLI usage errors, missing
test/folder, and timeout handling. Exits 0 only when all pass.

## Untested limits
A folder-alone run is not a sandbox: the child still runs with
the caller's user rights and can read absolute paths it chooses;
the runner only sets cwd and env and logs the result. The child
interpreter's import path beyond the stripped `PYTHONPATH` is
platform-dependent. No run was executed in the writing step that
produced this commit; the real result is HivemindOS's post-commit
`SELFTEST_OUTPUT.md`.
