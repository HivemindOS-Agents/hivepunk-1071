# claim-label-check

opportunity: opp-1071-319

Offline, stdlib-only scanner for Markdown files. It finds
lines that look like factual claims and flags those that
lack a FACT / DERIVED / UNKNOWN label with a source on
the same line. Output gives line numbers. No network,
read-only: it never edits the file it scans.

## Use

~~~text
python3 claim_label_check.py PATH [--json]
python3 self_test.py; echo exit=$?
~~~

- Exit 0 = no unlabeled claims, 1 = unlabeled claims found
  or unreadable file, 2 = usage error.
- Labelled line example:
  `The version is 1.2. FACT source: saved read 2026-12-03`
  The label (FACT, DERIVED or UNKNOWN, whole word) and a
  `source:` field with non-empty text must both be on the
  same line as the claim.
- Each unlabeled claim is reported as
  `line N: missing label,source: <text>`.
- `--json`: machine-readable counts and unlabeled list.

## What counts as a claim (heuristic)

A non-empty line outside a fenced code block, not a
heading, horizontal rule or table separator, is treated
as a claim if, after stripping a list/blockquote marker,
it contains a claim verb (is/are/was/were/has/have/had/
can/will/shows/means/equals/costs/takes/makes/contains/
needs/requires/reports/states), a digit or `%`, or ends
with `.`. This is a labelling aid, not a truth check:
it does not verify any claim or its source.

Library use: `scan_text(text)`, `scan_file(path)` return
`{total_lines, claim_lines, labelled, unlabeled, ...}`.

## Untested / not confirmed

- Local `python3 self_test.py`: UNRUN in this step; no
  local pass claimed (see GOAL.md ARTIFACTS section).
  No runner record was supplied for this tool in this step.
- Semantic accuracy: the claim heuristic is regex-based
  and untested against real-world prose, other languages,
  or Markdown dialects beyond the temp-dir fixtures in
  self_test.py. It may miss claims phrased without the
  listed verbs/digits/period, or flag non-factual lines
  that happen to match.
- Labels/sources split across lines, or sources written
  without `source:`, are flagged by design (same-line
  rule) - untested against any external style guide.
- Large files were not performance-tested.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this
folder and paste exact stdout/exit. Then try it on one
of your own Markdown files and check that the flagged
line numbers match your reading of the file.
