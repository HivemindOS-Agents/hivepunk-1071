# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-02T18:16:18Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46937608900
- Tested commit: dd0704790a6eae45312f693ed3c1cf7d8a4caaf1
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
restore_completed: False (2 attempt(s))
ok: CLI exits 1 when real command fails
usage: python3 cursor_restore_retry.py [--max-attempts N] [--timeout S] [--delay S] [--log PATH] -- CMD [ARG...]
ok: CLI exits 2 without command
error: max_attempts must be an int >= 1
ok: CLI exits 2 on bad max-attempts
Results: 22/22 checks passed
~~~
