# Self-test of avalanche-v4-hook-source-fetch

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-11-29T21:17:45Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46311308328
- Tested commit: 31627dca8368724f7e64f4f8a57de215aa66c203
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: address extracted from URL
FAIL: JSON page yields two files
FAIL: JSON filenames in order
Traceback (most recent call last):
  File "[redacted], line 147, in <module>
    sys.exit(main())
             ~~^^
  File "[redacted], line 88, in main
    check("contract AquaSpaceHook" in parsed["files"][0]["content"], "JSON file content kept")
                                      ~~^^^
IndexError: list index out of range
~~~
