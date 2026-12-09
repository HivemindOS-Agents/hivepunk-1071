# Self-test of toml-file-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T19:42:15Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48388912649
- Tested commit: 7ea8c221ba34a7ce0bfa0f9972d643c23d0e166e
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
[redacted]", line 88, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 29, in main
    assert p["node_count"] == 16 and p["max_depth"] == 4, p
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'kind': 'table', 'keys': ['title', 'count', 'pi', 'ok', 'when', 'tags', 'owner', 'empty'], 'key_count': 8, 'total_entries': 8, 'node_count': 16, 'max_depth': 5, 'array_count': 3, 'max
~~~
