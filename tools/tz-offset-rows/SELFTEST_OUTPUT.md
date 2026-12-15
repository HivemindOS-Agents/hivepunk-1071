# Self-test of tz-offset-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-15T04:12:49Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49461154635
- Tested commit: 7f6addff7ceda05f6b72f3b45e352bf1c1c9e862
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 119, in <module>
    main()
    ~~^^
  File "[redacted]", line 99, in main
    assert int(r["offset_seconds_compare_at"]) - int(r["offset_seconds_at"]) == delta
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
