# Self-test of plist-data-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-10T10:59:27Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48530665175
- Tested commit: a9b97451a81b825c97a8783fc2b798bb606776a7
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
est.py", line 86, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 24, in main
    assert p["type_counts"] == {"bool": 1, "dict": 2, "float": 1, "int": 2, "list": 1, "str": 3}, p
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'kind': 'document', 'total_entries': 9, 'node_count': 9, 'key_count': 6, 'max_depth': 3, 'max_string_length': 5, 'max_key_length': 6, 'type_counts': {'bool': 1, 'dict': 2, 'float': 1,
~~~
