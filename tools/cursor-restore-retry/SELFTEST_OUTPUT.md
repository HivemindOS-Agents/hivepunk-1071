# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T05:56:07Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47046153655
- Tested commit: 0ba946947fbb61baa3be62c9a34411244219e526
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: restoring cursor: attempt + restored success
ok: negative bound raises ValueError
ok: string bound raises ValueError
ok: None bound raises ValueError
ok: CLI exits 2 without path
ok: CLI exits 2 with two paths
ok: CLI exits 2 on --max-retries without value
ok: CLI exits 2 on negative --max-retries
ok: CLI --max-retries=4 bound respected
ok: CLI exits 2 on unknown flag
Results: 31/32 checks passed
~~~
