# Self-test of word-count-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-17T07:25:44Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/50000533410
- Tested commit: e4e1dde17e7d6c3a0f3270502fe4e4f6de19cb46
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 31, in <module>
    if __name__=="__main__": main()
                             ~~^^
  File "[redacted]", line 26, in main
    p=cli("-",inp="xX y"); assert p.returncode==0 and "xx,2" in p.stdout
                                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
