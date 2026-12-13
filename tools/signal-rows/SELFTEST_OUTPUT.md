# Self-test of signal-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T02:52:15Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49058553801
- Tested commit: 25ac956b62044ab8011ad45b530ee415f2729e74
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 29, in <module>
    rows = tool.build_rows(members=FAKE, valid=VALID)
TypeError: build_rows() got an unexpected keyword argument 'members'
~~~
