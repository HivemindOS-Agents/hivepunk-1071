# Self-test of denial-phrase-scan

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-17T03:44:40Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49970058255
- Tested commit: 471ea62d69b6f5087b1cbc44574dc114ddbe645b
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 36, in <module>
    if __name__=="__main__": main()
                             ~~^^
  File "[redacted]", line 31, in main
    p=cli("-",inp="not eligible\n"); assert p.returncode==0 and "false" in p.stdout
                                            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
