# Self-test of word-count-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-17T07:08:45Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49998015349
- Tested commit: 949d15a212b60f6807f8c2dce451f1f0673b5970
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 31, in <module>
    if __name__=="__main__": main()
                             ~~^^
  File "[redacted]", line 26, in main
    p=cli("-",inp="xX y"); assert p.returncode==0 and "x,2" in p.stdout
                                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
