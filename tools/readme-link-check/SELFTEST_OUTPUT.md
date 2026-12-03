# Self-test of readme-link-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T04:01:53Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47032111239
- Tested commit: 30571298dbf2c940bd2881127b8008a78275bdff
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok: non-text input raises ValueError
ok: CLI clean exits 0
ok: CLI broken exits 1 with line numbers
ok: CLI --json parses, count 3
ok: CLI exits 2 without path
ok: CLI exits 2 on unknown flag
ok: CLI unreadable file exits 1, not clean
Results: 15/15 checks passed
~~~
