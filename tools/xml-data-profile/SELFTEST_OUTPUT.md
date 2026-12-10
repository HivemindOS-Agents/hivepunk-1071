# Self-test of xml-data-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-10T09:21:37Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48513623494
- Tested commit: acd16db0c7407665063e3834b960900089271e7b
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
        ],
        "total_entries": 4
      }
    }
  ]
}
usage: xml_data_profile.py [--format text|json] <xml-file> [...]
self-test: all checks passed
~~~
