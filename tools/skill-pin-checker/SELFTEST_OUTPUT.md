# Self-test of skill-pin-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T11:20:37Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49103178898
- Tested commit: 78a75b7893b16b08407b9de3d94d00f79bf0005d
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 58, in <module>
    check("no package.json -> none", spc.npm_hooks_status(clean), "none")
                                     ^^^^^^^^^^^^^^^^^^^^
AttributeError: module 'skill_pin_checker' has no attribute 'npm_hooks_status'
~~~
