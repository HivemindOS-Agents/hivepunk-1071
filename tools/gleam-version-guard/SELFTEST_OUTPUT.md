# Self-test of gleam-version-guard

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-11T00:21:48Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48680818994
- Tested commit: a5f00a25d15bb1fd46c50111d40c4692f8c0f3ff
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
est/work/tools/gleam-version-guard/self_test.py", line 73, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 46, in main
    assert p["kind"] == "invalid" and p["findings"] == ["invalid TOML"], (text, p)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: ('[package]\nversion = 1.0\n', {'kind': 'document', 'name': None, 'version': None, 'is_zero_major': False, 'blocked_candidate': False, 'findings': ['missing version'], 'codes': ['missi
~~~
