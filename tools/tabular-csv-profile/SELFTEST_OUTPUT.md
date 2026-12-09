# Self-test of tabular-csv-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-09T15:36:01Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48338219191
- Tested commit: 52c9a336eb07769a4ccef37ba7f5027a03b2d56d
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check also passes the code from before the change, so it may have been loosened. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
        "total_lines": 2
      }
    }
  ]
}
usage: csv_profile.py [--format text|json] [--delimiter X] <csv-file> [more ...]
usage: csv_profile.py [--format text|json] [--delimiter X] <csv-file> [more ...]
self-test: all checks passed
~~~
