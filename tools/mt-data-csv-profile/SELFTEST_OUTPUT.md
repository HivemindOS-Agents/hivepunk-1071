# Self-test of mt-data-csv-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T05:31:08Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48236580437
- Tested commit: eb5f458af14eb3e44ac29ee25ff93189b06eb5c4
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 69, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 21, in main
    assert m.profile_csv_text("a,b\n")["row_count"] == 1
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
