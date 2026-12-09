# Self-test of mt-data-csv-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-09T06:04:05Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48240737684
- Tested commit: 0a5e680e8fbec376d4cd10beaf974eb7012bd1a4
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
mt_data_csv_profile.py [--format text|json] [--delimiter X] <csv-file> [more ...]
usage: mt_data_csv_profile.py [--format text|json] [--delimiter X] <csv-file> [more ...]
usage: mt_data_csv_profile.py [--format text|json] [--delimiter X] <csv-file> [more ...]
usage: mt_data_csv_profile.py [--format text|json] [--delimiter X] <csv-file> [more ...]
usage: mt_data_csv_profile.py [--format text|json] [--delimiter X] <csv-file> [more ...]
ok: /tmp/tmpjdf_13b4/good.csv columns=name,age,city rows=2 duplicate_rows=0 ragged=0
FINDING /tmp/tmpjdf_13b4/good.csv: single column
self-test: all checks passed
~~~
