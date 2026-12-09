# Self-test of jsonl-file-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T17:31:12Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48362534006
- Tested commit: 554003eb853f840999b4e0cd4b245c0e545dcdf9
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
-test/work/tools/jsonl-file-profile/self_test.py", line 68, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 34, in main
    assert [f.split(':')[0] for f in p["findings"]] == ["line 2", "line 4"], p
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'line_count': 4, 'blank_lines': 0, 'invalid_lines': 2, 'total_entries': 2, 'object_count': 1, 'array_count': 1, 'scalar_count': 0, 'types': ['object', 'array'], 'keys': ['a'], 'key_co
~~~
