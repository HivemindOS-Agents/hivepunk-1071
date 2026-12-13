# Self-test of signal-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T03:25:45Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49061434453
- Tested commit: 4459ff876fc69a0c1b5b3eeadee125f206b0d0cb
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 73, in <module>
    check("csv SIGUSR1 row", [r for r in parsed[1:] if r[1] == "SIGUSR1"][0], ["10", "SIGUSR1", "false"])
                             ~~^^^
IndexError: list index out of range
~~~
