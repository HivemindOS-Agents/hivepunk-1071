# Self-test of provenance-row

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T21:20:51Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48164077880
- Tested commit: b42eba290470a31a21e261244eb2fab787c1b658
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 18, in main
    assert pr.check_issue_cell(row) == "ok: Issue cell is example-repo/issues#58"
           ~~^^^^^
  File "[redacted]", line 32, in check_issue_cell
    raise ValueError("Issue cell is not repo/issues#N: " + value)
ValueError: Issue cell is not repo/issues#N: example-repo/issues#58
~~~
