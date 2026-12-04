# Self-test of skill-pin-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-04T19:27:14Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47408400403
- Tested commit: a66de42af9859e70a323ce935367fdc55478c577
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: clean folder: ok is True
FAIL: clean folder: digest_match is a clean FACT
FAIL: CLI --json: digest and file count
Traceback (most recent call last):
  File "[redacted]", line 270, in <module>
    sys.exit(main())
             ~~^^
  File "[redacted]", line 151, in main
    check(ns["pinned_commit"]["kind"] == "UNKNOWN"
          ~~^^^^^^^^^^^^^^^^^
KeyError: 'pinned_commit'
~~~
