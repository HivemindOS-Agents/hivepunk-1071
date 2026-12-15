# Self-test of uuid-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-15T15:46:44Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49580272647
- Tested commit: 5c1264bd7f05c9ad7d160550fe88c3141b95e08b
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
):
  File "[redacted]", line 72, in <module>
    main()
    ~~^^
  File "[redacted]", line 51, in main
    out = rows_of(p.stdout); assert out[2][4] == "ncs" and out[2][3] == "1", out
                                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: [['input', 'canonical', 'hex', 'version', 'variant', 'status', 'error'], ['550E8400-E29B-41D4-A716-446655440000', '550e8400-e29b-41d4-a716-446655440000', '550e8400e29b41d4a716446655440
~~~
