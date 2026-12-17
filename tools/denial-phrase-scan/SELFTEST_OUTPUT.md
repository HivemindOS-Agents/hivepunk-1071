# Self-test of denial-phrase-scan

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-17T03:10:42Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49965340463
- Tested commit: 277448f3bc34fa1f3ba53b7803a689204660c41c
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
in <module>
    if __name__=="__main__": main()
                             ~~^^
  File "[redacted]", line 15, in main
    assert redact_text("Do "+"not "+"mention this.")==("["+"redacted"+"] this.",[{"phrase":DNM,"position":0}]).__class__ is tuple and redact_text("Do "+"not "+"mention this.")[0]==RED+" this."
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
