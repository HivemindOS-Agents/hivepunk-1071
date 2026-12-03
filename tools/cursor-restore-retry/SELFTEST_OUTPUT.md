# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T08:40:12Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47068544293
- Tested commit: 525360696921c2f2bd97fac63bcc0df44e64bdb0
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
    sys.exit(main())
             ~~^^
  File "[redacted]", line 55, in main
    r = c.run_restore(cmd, attempts=3, backoff=0, log_path=str(log))
  File "[redacted]", line 101, in run_restore
    _now(), attempt, attempts, code, duration, outcome, note).rstrip())
                                                              ^^^^^^
AttributeError: 'tuple' object has no attribute 'rstrip'
~~~
