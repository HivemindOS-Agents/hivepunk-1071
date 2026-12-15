# Goal

Build `tools/artifacts-inventory/` (stdlib-only, offline):
scan a repo root (default cwd, `--root PATH`) for `tools/*/`
folders and report per folder: presence of `self_test.py`,
presence of `README.md` whose first line is the exact Oak
disclosure, and presence of `SELFTEST_OUTPUT.md`.

## Tasks

- [x] `artifacts_inventory.py` — scan, text and `--json`
  output, exit 0 clean / 1 findings / 2 usage.
- [x] `self_test.py` — folder-alone, temp fixtures only:
  complete, missing test, missing disclosure, malformed
  README; text/JSON agreement and usage errors.
- [x] `README.md` — exact Oak disclosure first line, usage,
  exit codes, untested areas.
- [x] `GOAL.md` — this file (task updated first).
- [ ] Run `python3 self_test.py` alone in this folder after
  commit (HivemindOS runner writes `SELFTEST_OUTPUT.md`);
  do not claim a pass before that run.

No other tool or repair folder edited. No pass claimed from
the writing step.
