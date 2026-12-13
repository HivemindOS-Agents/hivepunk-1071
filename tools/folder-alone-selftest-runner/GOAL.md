# Goal

Build `tools/folder-alone-runner/` (new, stdlib-only, offline):
a small Python script that runs a given `tools/<name>/self_test.py`
from inside its own folder (cwd set to that folder, no files read
from outside it via PYTHONPATH/user-site) and writes the exact
command, exit code and stdout/stderr to `SELFTEST_OUTPUT.md` in
that folder.

## Tasks

- [x] `folder_alone_runner.py` — `resolve_target`,
  `run_folder_alone(target, python=None, timeout=None, out_name=None)`,
  `render_output`, CLI (`--timeout`/`--python`/`--output`), exit
  mirrors the child (2 usage/missing, 124 timeout).
- [x] `self_test.py` — temp fake folders with passing and failing
  `self_test.py` files; checks cwd/sibling reads, exact
  `SELFTEST_OUTPUT.md` fields, exit codes, CLI, missing
  test/folder, and timeout. No other tool's self-test/ fixtures edited.
- [x] `README.md` — usage, output shape, and untested limits.
- [x] `GOAL.md` — this file.
- [ ] Run `python3 self_test.py` alone in this folder after commit
  (HivemindOS runner writes `SELFTEST_OUTPUT.md`); do not claim a
  pass before that run.

No command ran in the writing step that produced this commit;
left for owner/runner: confirm the post-commit result in
`SELFTEST_OUTPUT.md`.
