# Self-test of md-local-link-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-09T09:41:29Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48273244415
- Tested commit: 48ebc61daa27d9c4fcf1a95913188410cb9f8080
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
    }
  ]
}
ok: /tmp/tmpna6v0mod/bad.md lines=3 links=3 local=2 external=0 anchors=0 empty=1 missing=1
FINDING /tmp/tmpna6v0mod/bad.md: line 1: empty link target
FINDING /tmp/tmpna6v0mod/bad.md: line 2: missing local target: nope.md
FINDING /tmp/tmpna6v0mod/bad.md: line 3: empty link text
self-test: all checks passed
~~~
