# Self-test of url-query-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-15T12:38:38Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49541769562
- Tested commit: c4ff6ccc3962934fbfde3b9a18abd6a863a1fdde
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 120, in <module>
    main()
    ~~^^
  File "[redacted]", line 72, in main
    assert bad(s), repr(s)
           ~~^^^
AssertionError: 'https://e.example/path'
~~~
