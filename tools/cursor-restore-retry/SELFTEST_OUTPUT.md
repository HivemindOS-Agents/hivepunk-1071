# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T09:12:47Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47073719786
- Tested commit: 2444b5cef80cb035c07db5c01e245dd9377a0d58
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: empty command raises ValueError
ok: attempts=0 raises ValueError
ok: non-int attempts raises ValueError
ok: negative backoff raises ValueError
ok: CLI exits 2 with no args
ok: CLI exits 2 on attempts=0
ok: CLI exits 2 on non-numeric attempts
ok: CLI exits 2 on unknown option
ok: CLI exits 2 on --attempts without value
ok: CLI treats args after -- as the command, not options
Results: 27/27 checks passed
~~~
