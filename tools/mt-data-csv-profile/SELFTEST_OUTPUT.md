# Self-test of mt-data-csv-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-16T20:58:27Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49903173546
- Tested commit: 3d3498afdaa1e344d8611328bfcaf9d50ce9ac6a
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 41, in <module>
    if __name__ == "__main__": main()
                               ~~^^
  File "[redacted]", line 35, in main
    p = cli(f); assert p.returncode == 1 and [r[0] for r in rows_of(p.stdout)[1:]] == ["#f00", "bad"]
                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
