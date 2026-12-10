# Self-test of tsv-data-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-10T09:54:37Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48519343809
- Tested commit: 283508e55d53a5b6cfac146e0505c8e3c26aa0cc
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
        "row_count": 3,
        "total_entries": 2
      }
    }
  ]
}
usage: tsv_data_profile.py [--format text|json] <tsv-file> [...]
self-test: all checks passed
~~~
