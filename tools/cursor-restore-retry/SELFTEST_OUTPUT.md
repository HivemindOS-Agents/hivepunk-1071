# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-04T16:12:46Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47373320650
- Tested commit: 831be8010befa3be6b1bb9dbecf89f65c37cc93f
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI text completed
ok: CLI exits 1 on unreadable file
ok: CLI exits 1 on non-UTF8 file
ok: CLI exits 2 with no arguments
ok: CLI exits 2 on duplicated --json
ok: CLI exits 2 on unknown flag
Results: 20/20 checks passed
~~~
