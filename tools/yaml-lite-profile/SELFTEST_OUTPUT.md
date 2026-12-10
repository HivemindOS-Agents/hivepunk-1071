# Self-test of yaml-lite-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-10T00:46:14Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48442592577
- Tested commit: 0a2b669e28d5db5bf759dd398ccd7ebd5485bb1a
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check also passes the code from before the change, so it may have been loosened. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
        "ok": false,
        "total_entries": 2
      }
    }
  ]
}
usage: yaml_lite_profile.py [--format text|json] <yaml-file> [...]
self-test: all checks passed
~~~
