# Self-test of ics-calendar-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-10T03:16:57Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48463062845
- Tested commit: 2a0c23f4964c0db46d73d35e968e8e0c92e7dc81
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check also passes the code from before the change, so it may have been loosened. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
        "ok": true,
        "total_entries": 3
      }
    }
  ]
}
usage: ics_file_profile.py [--format text|json] <ics-file> [...]
self-test: all checks passed
~~~
