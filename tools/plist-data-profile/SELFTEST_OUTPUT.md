# Self-test of plist-data-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-10T11:15:56Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48533529477
- Tested commit: f4cc7b6b3fb4f0a5aa794059eb82c8161e37cb34
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
  File "[redacted]", line 88, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 41, in main
    assert p["ok"] is True and p["node_count"] == 4, p
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'kind': 'empty', 'total_entries': 0, 'node_count': 0, 'key_count': 0, 'max_depth': 0, 'max_string_length': 0, 'max_key_length': 0, 'type_counts': {}, 'findings': ['invalid plist'], 'c
~~~
