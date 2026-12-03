# Self-test of markdown-link-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T11:07:42Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47092807253
- Tested commit: b3a8fec4122f64e4ed0f6f9a383e466e32de93dc
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok: CLI exits 2 with --json and no files
ok: CLI exits 2 on duplicated --json
ok: CLI exits 2 on an unknown flag
ok: CLI exits 2 on a short unknown flag
ok: check_markdown('') raises ValueError
ok: check_files([]) raises ValueError
Results: 23/23 checks passed
~~~
