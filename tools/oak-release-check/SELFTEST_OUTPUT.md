# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T06:45:24Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47052392128
- Tested commit: 669a6a668b41924ab09bda5f7177eb3a37b490e7
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
ok: None expected raises ValueError
ok: int expected raises ValueError
ok: saved without disclosure raises ValueError
FAIL: CLI missing expected disclosure exits 1
ok: CLI exits 2 without --disclosure-file
ok: CLI exits 2 without path
ok: CLI exits 2 with two paths
ok: CLI exits 2 on --disclosure-file without value
FAIL: CLI --commit override exits 0 on matching text read
ok: CLI exits 2 on unknown flag
Results: 31/33 checks passed
~~~
