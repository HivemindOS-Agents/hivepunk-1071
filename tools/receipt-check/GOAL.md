# GOAL - receipt-check (opp-1071-319)

Why chosen: earlier tools in this repository check
release pins and claim labels, but nothing checks a
whole research receipt: thesis, labelled claims with
sources, risks, unknowns, what would change the
decider's mind, and decidedBy=agent. This tool
validates that receipt shape offline before a note
is committed.

Checkable goal: stdlib-only tool in
tools/receipt-check/ that reads a JSON file, reports
verdict VALID only when thesis is non-empty, claims
is a non-empty list of objects each with non-empty
text, label FACT/DERIVED/UNKNOWN and non-empty
source, risks and unknowns are non-empty lists of
non-empty strings, whatWouldChangeMind is non-empty
(string or list), and decidedBy is exactly agent;
exits 0 when VALID, 1 when INVALID/unreadable,
2 on usage error.

Done criteria:
- [x] Offline validator (stdlib only, no network,
      read-only) with documented schema.
- [x] Per-check detail for every required field;
      JSON parse errors and unreadable files report
      INVALID, never VALID.
- [x] self_test.py: standalone, temp-dir fixtures
      only, no args, no network; covers valid,
      list-form whatWouldChangeMind, every invalid
      field case, bad JSON, unreadable file, CLI
      exits 0/1/2 and JSON mode.
- [x] README.md: use, schema, untested areas.
- [ ] Owner local run recorded with exact stdout/exit
      (UNRUN in this step; no local pass claimed).

Tasks (4):
1. Receipt JSON validator with per-check output and
   exit 0/1/2 - done.
2. Standalone temp-fixture self-test - done.
3. README (use + schema + untested) and this
   GOAL - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files committed in this step: receipt_check.py,
self_test.py, README.md, GOAL.md (this file,
including this ARTIFACTS section; a separate
ARTIFACTS.md would be a 5th file and is not
committed). No sample receipt file is committed;
the self-test builds its fixtures in a temp dir.

Local run status: UNRUN - no execution was available
in this step, so `python3 self_test.py` has not
been run here, no stdout/exit are quoted, and no
pass is claimed or invented. Nothing fetched,
published or posted.

Exact owner command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Left for owner: run that command unedited in this
folder and paste exact full stdout/exit; if it
fails, fix receipt_check.py only (never self_test.py
or fixtures), rerun, and update this ARTIFACTS
section.
