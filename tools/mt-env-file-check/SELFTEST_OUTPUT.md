# Self-test of mt-env-file-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T07:26:31Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48251987497
- Tested commit: f4df69d3685c94c2fcd75186aa3b0f6d341cab7f
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
ile "[redacted]", line 111, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 48, in main
    assert p["whitespace_around_equals_lines"] == [2], p
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'total_lines': 3, 'blank_lines': 0, 'comment_lines': 0, 'entry_count': 3, 'valid_count': 1, 'keys': ['A', 'B', 'C'], 'missing_equals_lines': [], 'invalid_key_lines': [], 'empty_value_
~~~
