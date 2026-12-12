# Goal

In `tools/skill-pin-checker/` only: report a folder's skill-pin status
and its npm hook scripts, offline and stdlib-only. A folder with no
`package.json` has no npm hooks, so `npm_hooks` is `none`. `UNKNOWN` is
kept only for a present-but-unreadable or malformed `package.json`
(including a directory named `package.json`), or a malformed
`scripts` field.

## ARTIFACTS

- `skill_pin_checker.py` — `npm_hooks_status(folder)` returning
  `none`/`present`/`UNKNOWN` per the rule above (missing file ->
  `none`; existing non-file path -> `UNKNOWN`), `check_folder(folder)`
  returning `{folder, has_package_json, npm_hooks, ok, reason}`, and a
  CLI (`PATH ...`, `--json`, `--sample`) with exit codes 0/1/2.
- `self_test.py` — no-argument, no-network self-test over run-time temp
  folders covering every value rule and the CLI exit codes; exits 0
  only when all checks pass. Unchanged by any tool fix.
- `README.md` — usage, the value rules, and untested limits.
- `GOAL.md` — this file.

ARTIFACTS.md is updated only after a passing run. No command ran in the
writing step that produced this commit; left for owner/runner: confirm
the post-commit result in `SELFTEST_OUTPUT.md`, written by HivemindOS
from its run of `python3 self_test.py` alone in this folder.
