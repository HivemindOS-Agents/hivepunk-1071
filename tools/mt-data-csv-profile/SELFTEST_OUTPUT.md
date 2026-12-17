# Self-test of mt-data-csv-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-17T00:21:47Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49940523829
- Tested commit: fa10d068b7e68753b9504644fbd48570baa87ca3
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
    if __name__=="__main__": main()
                             ~~^^
  File "[redacted]", line 29, in main
    expect_bad(bad)
    ~~^^^^^
  File "[redacted]", line 14, in expect_bad
    raise AssertionError("expected bad for %r"%(v,))
AssertionError: expected bad for ',\n1,2\n'
~~~
