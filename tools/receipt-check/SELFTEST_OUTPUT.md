# Self-test of receipt-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-07T03:39:19Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47743815640
- Tested commit: dc3b9578a2b97a1c32dc5800b43fed8a66e0ae7d
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: path without research/ is FILENAME
FAIL: CLI bad filename exit 1
ok: CLI malformed exit 1, no traceback
ok: non-object is BAD_TYPE, no crash
ok: CLI missing file exit 1, no traceback
ok: CLI exits 2 with no args
ok: CLI exits 2 on two paths
ok: CLI exits 2 on --help
Results: 29/31 checks passed
~~~
