# Self-test of ini-file-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T22:16:32Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48418311847
- Tested commit: 004236a9437cf1973da4df69368921255a35b2d9
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
ome/runner/work/bee-self-test/bee-self-test/work/tools/ini-file-profile/self_test.py", line 86, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 30, in main
    assert p["max_value_length"] == len("example.invalid"), p
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'kind': 'document', 'keys': ['server', 'empty_section', 'client'], 'key_count': 3, 'total_entries': 5, 'section_count': 3, 'section_entry_counts': {'server': 3, 'empty_section': 0, 'c
~~~
