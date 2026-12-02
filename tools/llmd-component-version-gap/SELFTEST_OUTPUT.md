# Self-test of llmd-component-version-gap

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-02T15:33:37Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46915948517
- Tested commit: f8817d409eaf1cc6d8e35b5978641678875825dc
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
  ghcr.io/llm-d/llm-d-router v1.0.0 [ok]
  llm-d-inference v0.3.0 [MISMATCH]
mismatches: 2
ok: CLI exits 1 on mismatch
usage: python3 scan_llmd_pins.py [--expected v1.0.0] [--json] FILE...
ok: CLI exits 2 without files
Results: 15/15 checks passed
~~~
