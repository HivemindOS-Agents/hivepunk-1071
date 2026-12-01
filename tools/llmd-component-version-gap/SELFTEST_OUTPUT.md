# Self-test of llmd-component-version-gap

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-01T12:31:14Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46646881959
- Tested commit: f845572c9ff8dfe35a8967fba68f2d84dcdab714
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: four pins found
FAIL: two mismatches vs v1.0.0
FAIL: custom expected changes mismatch count
mismatches: 0
ok: CLI exit 0 when no pins
error: path does not exist: /tmp/tmp9wxv1hpe/missing
ok: CLI exit 2 on missing path
FAIL: text format reports count
FAIL: report is JSON-serializable
Results: 10/15 checks passed
~~~
