# Self-test of mt-data-byte-size

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-16T09:15:02Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49761639638
- Tested commit: 44a57ba15756523bdcc35443e83baacd7291d056
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 46, in <module>
    if __name__=="__main__": main()
                             ~~^^
  File "[redacted]", line 33, in main
    assert parsed[1]==["1.5 KB","1.5 KB","1500","KB","ok",""] and parsed[2][4]=="bad" and parsed[2][2]==""
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
