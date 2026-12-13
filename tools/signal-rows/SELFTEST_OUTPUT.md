# Self-test of signal-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T03:59:19Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49064254652
- Tested commit: 645ab164f5c6fec45d80b3a2c00079b00216ca39
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 83, in <module>
    real = tool.build_rows()
  File "[redacted]", line 227, in build_rows
    elif valid_callable is not None:
         ^^^^^^^^^^^^^^
UnboundLocalError: cannot access local variable 'valid_callable' where it is not associated with a value
~~~
