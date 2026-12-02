# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-02T18:31:03Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46941000175
- Tested commit: 7f79d9ef24bb33aed9126480af5a5b9720a7a754
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: invisible false is completed evidence
FAIL: invisible true is not-completed evidence
  error: FileNotFoundError: [Errno 2] No such file or directory: '/tmp/tmpdeeonot5/nope.log'
attempts_seen: none
last_evidence: none - evidence missing, status UNKNOWN
ok: CLI exits 2 on unknown file
ok: --json output parses and agrees
usage: python3 cursor_restore_diag.py [--json] FILE...
ok: CLI exits 2 without files
Results: 22/24 checks passed
~~~
