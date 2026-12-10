# Self-test of json-data-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-10T06:21:31Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48486617578
- Tested commit: d048cd1a86220ab88684258c9b622ca1aa594097
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check also passes the code from before the change, so it may have been loosened. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
        "top_level_type": "object",
        "total_entries": 8
      }
    }
  ]
}
usage: json_data_profile.py [--format text|json] <json-file> [...]
self-test: all checks passed
~~~
