# Self-test of heading-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T04:18:11Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47034167794
- Tested commit: 439ad68bd0608570dcf9c402d73b424c841bf505
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: empty headings at lines 3 and 5 (+extra H1)
ok: non-text input raises ValueError
ok: CLI clean exits 0
ok: CLI issues exits 1 with line numbers
ok: CLI --json parses, count 2
ok: CLI exits 2 without path
ok: CLI exits 2 on unknown flag
ok: CLI unreadable file exits 1, not clean
Results: 16/17 checks passed
~~~
