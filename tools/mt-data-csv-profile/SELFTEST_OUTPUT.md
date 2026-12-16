# Self-test of mt-data-csv-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-16T20:42:16Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49899840821
- Tested commit: 26ae195fd908204adb6a66883279a1d9f60efdf2
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 41, in <module>
    if __name__ == "__main__": main()
                               ~~^^
  File "[redacted]", line 25, in main
    assert [r["input"] for r in res["rows"]] == ["#123", "abc"]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
