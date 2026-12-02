# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-02T19:53:36Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46957081563
- Tested commit: 4a06163660c49369127c07bb33d408ecc5804eca
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
error: FileNotFoundError: [Errno 2] No such file or directory: '/tmp/tmpgxcmjn2s/nope.json'
ok: unreadable file -> UNKNOWN report, no crash
ok: --json parses with verdict and disclosure
ok: CLI --expected-commit override can yield MISMATCH
usage: python3 oak_release_check.py [--json] SAVED_FILE
UNOFFICIAL CHECKER: This is an unofficial, offline checker. It is not affiliated with, endorsed by, or published by OakAgentKit. It does not fetch live data and does not prove a published release is o
ok: CLI exits 2 without saved file
Results: 32/32 checks passed
~~~
