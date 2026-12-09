# Self-test of mt-url-list-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T06:53:40Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48247331967
- Tested commit: 0c290193b84ddeb402efbf2d9b1014f45f3b85fe
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
e "[redacted]", line 102, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 32, in main
    assert p["findings"] == ["line 1: missing scheme"], p
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'total_lines': 1, 'blank_lines': 0, 'comment_lines': 0, 'entry_count': 1, 'valid_count': 0, 'invalid_lines': [], 'missing_scheme_lines': [1], 'unsupported_scheme_lines': [], 'missing_
~~~
