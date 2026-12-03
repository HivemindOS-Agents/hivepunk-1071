# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T12:14:35Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47103625776
- Tested commit: 8f65a163caa2045c6ec94208b59c9c7591ccbf9b
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI exits 2 on zero timeout
ok: CLI exits 2 on duplicated --json
ok: run_check raises ValueError for empty command
ok: run_check raises ValueError for attempts=0
ok: run_check raises ValueError for timeout too large
ok: run_check raises ValueError for negative delay
Results: 27/27 checks passed
~~~
