# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-07T23:39:04Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47946373920
- Tested commit: 1cf66dbcce6dc02dc90c28c78d6fe06d99fb7062
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: summary on ok file is total_entries 3, zero codes
ok: CLI missing file exit 1, no traceback
ok: CLI exits 2 with no args (usage)
ok: CLI exits 2 on two paths (usage)
ok: CLI exits 2 on --help (usage)
ok: CLI exits 2 on --summary alone (usage)
ok: CLI exits 2 on duplicate --summary (usage)
Results: 45/46 checks passed
~~~
