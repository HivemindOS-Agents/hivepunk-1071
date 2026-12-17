# Self-test of mass-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-17T00:39:00Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49943209992
- Tested commit: 544841312efbdab9bfd2d7f744cc38807449181c
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 45, in <module>
    if __name__=='__main__': main()
                             ~~^^
  File "[redacted]", line 22, in main
    assert parse_mass('1 pounds')['kg']==0.45359237 and parse_mass('3ounces')['g']==85.048069375
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
