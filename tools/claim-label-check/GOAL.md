# GOAL - claim-label-check (opp-1071-319)

Why chosen: claim discipline for the checkers in this
repository (oak-release-check, cursor-restore-wrap) is
only useful if notes and reports mark each factual
claim as FACT, DERIVED or UNKNOWN with a source. This
tool enforces that labelling mechanically, offline,
before a note is committed.

Checkable goal: stdlib-only tool in
tools/claim-label-check/ that scans a Markdown file,
reports the line number of every sentence-like claim
line lacking a same-line FACT/DERIVED/UNKNOWN label
plus `source:` field, and exits 1 when any are found,
0 when none, 2 on usage error.

Done criteria:
- [x] Offline scanner (stdlib only, no network,
      read-only) with documented claim heuristic.
- [x] Same-line label + source required; line numbers
      and missing parts reported; JSON mode.
- [x] self_test.py: standalone, temp-dir fixtures
      only, no args, no network; covers clean, dirty
      (label-only, source-only, neither), exemptions,
      whole-word labels, CLI exits 0/1/2.
- [x] README.md: use, label format, heuristic,
      untested areas.
- [x] Runner failure 18/19 fixed in checker only:
      period-anywhere claim heuristic (see ARTIFACTS).
- [ ] Owner local run recorded with exact stdout/exit
      (UNRUN in this step; no local pass claimed).

Tasks (5):
1. Same-line FACT/DERIVED/UNKNOWN + source scanner
   with line numbers and exit 1 - done.
2. Standalone temp-fixture self-test - done.
3. README (use + untested) and this GOAL - done.
4. Fix runner failure 'dirty: counts' in checker
   only, not test expectations - done (see ARTIFACTS).
5. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files committed in this step: claim_label_check.py
(fix), self_test.py (one added pre-label-period check
only where it exercises the fixed heuristic; no prior
expectation changed), README.md, GOAL.md (this file,
including this ARTIFACTS section; a separate
ARTIFACTS.md would be a 5th file and is not committed).

Supplied runner record for the previous code:
state=failed, ranAt 2026-12-03 03:13 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47025897601
digest/output tail ending 'Results: 18/19 checks
passed', single failing check: 'dirty: counts'.
Root cause read from the fixture: line
'All good. FACT source: checked' has no listed
claim verb and no digit, and does not end with a
period, so the old _is_claim missed it, making
claim_lines/labelled counts wrong. Fix: _is_claim
now also returns True when '.' appears in the
line. No self_test expectation was loosened or
changed to make the old code pass; the checker
was fixed.

Local run status: UNRUN - no execution was
available in this step, so `python3 self_test.py`
has not been run here on the fixed code, no
stdout/exit are quoted for the fixed code, and
no pass is claimed or invented. The 18/19 record
above is the supplied runner record for the
pre-fix code only. Nothing fetched, published
or posted.

Exact owner command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Left for owner: run that command unedited in this
folder and paste exact full stdout/exit; if it
fails, fix claim_label_check.py only (never
self_test.py or fixtures), rerun, and update
this ARTIFACTS section.
