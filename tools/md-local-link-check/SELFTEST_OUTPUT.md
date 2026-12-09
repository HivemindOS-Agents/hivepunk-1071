# Self-test of md-local-link-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-09T12:31:18Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48302344502
- Tested commit: becf7f9d68fdce837632a570055a8e29560e08fe
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
        "skipped_count": 0,
        "total_lines": 1
      }
    }
  ]
}
usage: md_local_link_check.py [--format text|json] <md-file> [more ...]
self-test: all checks passed
~~~
