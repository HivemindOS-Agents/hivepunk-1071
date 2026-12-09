# Self-test of ini-file-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T16:09:13Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48345279645
- Tested commit: c972691fac0acd764c344a020be290ee1fdd9807
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
er/work/bee-self-test/bee-self-test/work/tools/ini-file-profile/self_test.py", line 71, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 39, in main
    assert p["sections"] == ["a", "b"] and p["key_count"] == 5, p
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'section_count': 2, 'sections': ['a', 'b'], 'keys_by_section': {'a': ['x', 'y'], 'b': ['x']}, 'key_count': 4, 'empty_value_count': 0, 'findings': ['duplicate key in section a: x', 'du
~~~
