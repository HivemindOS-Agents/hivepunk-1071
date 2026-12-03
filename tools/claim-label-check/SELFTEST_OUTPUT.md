# Self-test of claim-label-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T03:13:12Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47025897601
- Tested commit: 5fc504ceae481bac71de7de01425106a6c7eb115
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: dirty: counts
ok: CLI dirty exits 1 with line numbers
ok: CLI --json parses, count 3
ok: CLI exits 2 without path
ok: CLI exits 2 on unknown flag
ok: CLI unreadable file exits 1, not clean
ok: non-text input raises ValueError
Results: 18/19 checks passed
~~~
