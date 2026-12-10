# Self-test of tsv-data-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-10T16:59:46Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48599540293
- Tested commit: fc196fa9cffa6747983c958533000b13c6397f28
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
        "row_count": 3,
        "total_entries": 3
      }
    }
  ]
}
usage: tsv_data_profile.py [--format text|json] <tsv-file> [...]
self-test: all checks passed
~~~
