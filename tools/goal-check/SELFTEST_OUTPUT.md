# Self-test of goal-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-07T10:41:33Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47802574675
- Tested commit: 31b18cea6a5f99e5b49abac67276b242ca8a8e31
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: two current and six tasks flagged
ok: CLI missing file exit 1, no traceback
ok: CLI exits 2 with no args (usage)
ok: CLI exits 2 on two paths (usage)
ok: CLI exits 2 on --help (usage)
ok: CLI exits 2 on --summary alone (usage)
ok: CLI exits 2 on duplicate --summary (usage)
Results: 20/21 checks passed
~~~
