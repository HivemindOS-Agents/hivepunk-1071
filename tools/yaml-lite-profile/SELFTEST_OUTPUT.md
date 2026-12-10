# Self-test of yaml-lite-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-10T00:29:52Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48440192680
- Tested commit: aaee0f610154a2cb64e0970c53e7d6ed0d9261b2
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
-profile/self_test.py", line 67, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 15, in main
    assert p["mapping_entries"] == 5 and p["list_items"] == 2 and p["total_entries"] == 7, p
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'kind': 'document', 'mapping_entries': 6, 'list_items': 2, 'total_entries': 8, 'keys': ['name', 'count', 'tags', 'nested', 'enabled', 'ratio'], 'key_count': 6, 'duplicate_keys': [], '
~~~
