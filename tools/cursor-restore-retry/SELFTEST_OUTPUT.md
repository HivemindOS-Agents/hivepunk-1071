# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T08:56:34Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47071092954
- Tested commit: e2da06abbe18d9ea2372fee9cb3a618db28e7c58
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: succeeds after two retries
FAIL: log records failed attempts and retry delays
ok: empty command raises ValueError
ok: attempts=0 raises ValueError
ok: CLI exits 2 with no args
ok: CLI exits 2 on attempts=0
ok: CLI exits 2 on non-numeric attempts
ok: CLI exits 2 on unknown option
ok: CLI exits 2 on --attempts without value
ok: CLI treats args after -- as the command, not options
Results: 25/27 checks passed
~~~
