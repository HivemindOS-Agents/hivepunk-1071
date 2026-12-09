# Self-test of md-local-link-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T11:57:04Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48296486636
- Tested commit: 7a8b9f730151efefbb3fa79b89ed1eed9bec236c
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 51, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 18, in main
    assert p["link_count"] == 7, p
           ^^^^^^^^^^^^^^^^^^^^
AssertionError: {'total_lines': 3, 'link_count': 1, 'checked_count': 1, 'skipped_count': 0, 'links': [{'line': 3, 'target': 'other.md', 'kind': 'reference'}], 'findings': [], 'ok': True}
~~~
