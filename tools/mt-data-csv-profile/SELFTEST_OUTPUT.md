# Self-test of mt-data-csv-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-17T00:55:25Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49945829592
- Tested commit: fca196ba00c919a87a18c6d6f4e0e730ddd51a1b
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 45, in <module>
    if __name__=="__main__": main()
                             ~~^^
  File "[redacted]", line 38, in main
    p=cli("-",inp=SAMPLE); assert p.returncode==0 and "rows" not in p.stdout.splitlines()[0]
                                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
