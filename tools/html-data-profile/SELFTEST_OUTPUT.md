# Self-test of html-data-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-10T16:25:49Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48592503525
- Tested commit: e1e6eac176f67e6b988c775c10f67831109d9a4b
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
t/work/tools/html-data-profile/self_test.py", line 72, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 24, in main
    assert p["ok"] is True and p["total_entries"] == 3 and p["max_depth"] == 1, p
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'kind': 'document', 'total_entries': 3, 'element_count': 3, 'attribute_count': 0, 'max_depth': 2, 'tags': ['br', 'hr', 'p'], 'attributes': [], 'findings': [], 'codes': [], 'ok': True}
~~~
