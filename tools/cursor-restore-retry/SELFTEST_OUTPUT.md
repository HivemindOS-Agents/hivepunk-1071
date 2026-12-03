# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T17:40:51Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47165033398
- Tested commit: cf8cf253f8bf5f5e16517250f22f98c18d127dc1
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
y/self_test.py", line 81, in <module>
    sys.exit(main())
             ~~^^
  File "[redacted]", line 42, in main
    check(p["completed"] is True and p["retry_count"] == 2 and p["max_attempt"] == 2 and p["last_marker"] == "sync-done" and p["source"].startswith("saved-export"), "parse completed fixture")
                                                                                                                             ^^^^^^^^^^^^^^^^^^^^^^
AttributeError: 'NoneType' object has no attribute 'startswith'
~~~
