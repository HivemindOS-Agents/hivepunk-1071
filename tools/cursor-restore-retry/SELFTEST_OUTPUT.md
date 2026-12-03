# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T02:07:49Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47017154448
- Tested commit: 3fe866e8b3830a25ea209afc8e4130a9f8f00949
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI success exits 0
ok: CLI writes log file
ok: CLI failure exits 1
ok: CLI sleeper without short timeout handled (may run)
ok: CLI exits 2 without command
ok: CLI exits 2 on retries=0
Results: 21/21 checks passed
~~~
