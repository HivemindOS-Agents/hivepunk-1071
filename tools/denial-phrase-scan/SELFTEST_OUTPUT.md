# Self-test of denial-phrase-scan

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-17T01:47:06Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49953584410
- Tested commit: 47dd2f25164a0ff9d8bdb01e54e28eebb4173887
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
  File "./self_test.py", line 13
    assert {m["phrase"] for m in scan_text("Do not mention this denial.")==["do not mention"]
           ^
SyntaxError: '{' was never closed
~~~
