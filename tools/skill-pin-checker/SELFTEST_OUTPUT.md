# Self-test of skill-pin-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T12:18:30Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49108563871
- Tested commit: 6a430a9bbef0c6534efd09b6ebbe33e0d94eba6e
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 85, in <module>
    check("cli json shape", parsed[0]["npm_hooks"], "none")
                            ~~^^^
KeyError: 0
~~~
