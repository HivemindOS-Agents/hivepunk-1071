# Self-test of space-stage-card

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-12T03:28:39Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48925274941
- Tested commit: 94c5511b90f59245c4eb2bdbe57c9da8670c404e
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
self-test/work/tools/space-stage-card/space_stage_card.py", line 159, in render_card
    for stage in sorted(by_stage, key=lambda s: (-by_stage[s], stage)):
                 ~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "[redacted]", line 159, in <lambda>
    for stage in sorted(by_stage, key=lambda s: (-by_stage[s], stage)):
                                                               ^^^^^
NameError: cannot access free variable 'stage' where it is not associated with a value in enclosing scope
~~~
