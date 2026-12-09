# Self-test of jsonl-file-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T19:09:18Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48382349590
- Tested commit: 45763529784e8b7107a2ac1af93c27a397086e8c
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 79, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 31, in main
    assert m.profile_jsonl_text("\n\n")["blank_line_count"] == 3
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
