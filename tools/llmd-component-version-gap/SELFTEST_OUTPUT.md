# Self-test of llmd-component-version-gap

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-02T19:21:24Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46950716369
- Tested commit: 1c0ac02576d39e63bd98f502858d05b4ea8affe6
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
error: FileNotFoundError: [Errno 2] No such file or directory: '/tmp/tmpgq5vylxc/nope.txt'
  gateway-api (different): pins=v1.2.0 expected=v1.0.0
  llm-d-inference (different): pins=v0.3.0 expected=v1.0.0
ok: CLI --expected exits 1 on mismatch
ok: --json output parses with mismatch count
usage: python3 scan_llmd_pins.py [--json] KSERVE_FILE LLMD_FILE
ok: CLI exits 2 without files
Results: 28/28 checks passed
~~~
