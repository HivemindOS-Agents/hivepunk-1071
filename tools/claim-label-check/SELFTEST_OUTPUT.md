# Self-test of claim-label-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T03:29:35Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47028012014
- Tested commit: f76520e2ce6b5de86b3f8e8e52a50cc548f85b17
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI dirty exits 1 with line numbers
ok: CLI --json parses, count 3
ok: CLI exits 2 without path
ok: CLI exits 2 on unknown flag
ok: CLI unreadable file exits 1, not clean
ok: non-text input raises ValueError
Results: 20/20 checks passed
~~~
