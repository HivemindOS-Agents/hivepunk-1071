# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-02T19:13:50Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46948958638
- Tested commit: 7d319f9a743d4988814c11a4c67611d362882c1c
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
  error: FileNotFoundError: [Errno 2] No such file or directory: '/tmp/tmps_9doyre/nope.log'
attempts_seen: none
last_evidence: none - evidence missing, status UNKNOWN
ok: CLI exits 2 on unknown file
ok: --json on sample JSONL parses, COMPLETED, last_attempt 3
usage: python3 cursor_restore_diag.py [--json] FILE...
ok: CLI exits 2 without files
Results: 35/35 checks passed
~~~
