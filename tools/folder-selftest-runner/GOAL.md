# Goal

Build `tools/folder-selftest-runner/` (stdlib-only, offline):
a runner that runs each given tool folder's
`self_test.py` alone (subprocess, cwd=that folder,
with a timeout), reports pass/fail per folder in
text CSV and `--json`, exit 0 all pass / 1 any fail /
2 usage. GOAL.md updated first; no other tool edited
or repaired.

## Tasks

- [x] `folder_selftest_runner.py` — runner, CSV/JSON, exit codes.
- [x] `self_test.py` — folder-alone, temp-fixture fake tools only.
- [x] `README.md` — Oak disclosure first line, usage, exit codes, untested.
- [ ] Host runner logs `SELFTEST_OUTPUT.md` after commit; no pass claimed before that.
