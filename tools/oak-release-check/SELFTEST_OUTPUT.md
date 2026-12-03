# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T15:46:59Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47142607689
- Tested commit: f151a3161b64fd7b8efea8d18f857222a6be1b1b
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI exits 1 on parse error
ok: CLI exits 1 on unreadable file
ok: CLI exits 2 with no arguments
ok: CLI exits 2 on duplicated --json
ok: CLI exits 2 on duplicated --check-provenance
ok: CLI exits 2 on unknown flag
Results: 41/41 checks passed
~~~
