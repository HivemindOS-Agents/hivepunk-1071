# Self-test of whitespace-count-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-17T12:08:57Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/50049305346
- Tested commit: 3fb2d8be0916925834fa09d79807830163080a80
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 30, in <module>
    if __name__=="__main__": main()
                             ~~^^
  File "[redacted]", line 15, in main
    assert whitespace_counts("abc123 !?\u00a0")["summary"]["total_whitespace"]==0
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
