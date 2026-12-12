# Self-test of errno-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-12T23:10:04Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49038493144
- Tested commit: 3fcd514a774cf17202f20f37e4d551e732d4d74d
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 107, in <module>
    check("cli json count matches", data["count"], len(data["entities"]))
                                                       ~~^^^^^^^^^^^^
KeyError: 'entities'
~~~
