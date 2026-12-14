# Self-test of skill-pin-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-04T23:51:02Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47449904420
- Tested commit: ebd3244f82aefa4ac38e151db97a20b2765e8652
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: clean-pin folder: ok is False while npm_hooks is UNKNOWN
FAIL: clean folder: missing package.json is UNKNOWN, not safe
FAIL: CLI: UNKNOWN alone means exit 1 and NOT clean
FAIL: CLI --json: digest and file count
ok: CLI exits 2 with no arguments
ok: CLI exits 2 with only --json
ok: CLI exits 2 with two folders
ok: CLI exits 2 on duplicated --json
ok: CLI exits 2 on an unknown flag
ok: CLI exits 1 on a missing folder
Results: 35/39 checks passed
~~~
