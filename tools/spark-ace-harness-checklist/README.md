# spark-ace-harness-checklist

opportunity: opp-1071-453
ask: https://github.com/XHToken/spark-ace-harness/issues/7

A small offline checklist and validator for a later build based on
HER Hack-Astron 10 Spark x SparkACEHarness, issue 7.

## Contents

- CHECKLIST.md - later-build checklist citing the source issue.
  Items not confirmed from the information available for this step
  are marked UNKNOWN and must be confirmed from the live issue
  before building.
- checklist.py - parser/validator: load_checklist, parse_headings,
  count_unknown, check_checklist, main_check.
- self_test.py - imports checklist.py, parses CHECKLIST.md, and
  checks the issue URL, required headings, and UNKNOWN labels.

## How to use

1. Read CHECKLIST.md.
2. Re-open the source issue and replace each UNKNOWN with a cited
   statement from that issue.
3. Run the self-test from this folder with no arguments:

~~~sh
python3 self_test.py
~~~

The self-test exits 0 only when every check passes.

## Untested / not confirmed

- The live issue page was not re-fetched offline, so the full
  requirements and deliverables in issue 7 are not confirmed here
  and are marked UNKNOWN in CHECKLIST.md.
- Nothing was run by the author of this step, so no pass is claimed;
  verification is left to the runner's SELFTEST_OUTPUT.md.
- A maintainer must confirm the live issue contents before a later
  build starts.
