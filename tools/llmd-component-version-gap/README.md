# llmd-component-version-gap

Stdlib-only local scanner: finds every llm-d component pin
(image tag, `LLMD_*_VERSION`, `llm-d-*:vX.Y.Z`, incl. registry
prefix) in given text files, deduplicates per file, and lists
those not at the unified v1.0.0. Context:
https://github.com/kserve/kserve/issues/6699

## Use

~~~text
python3 scan_llmd_pins.py [--expected=v1.0.0] FILE ...
python3 self_test.py; echo exit=$?
~~~

Exit codes: 0 ok, 1 read error, 2 no file.

## Runner output (supplied record, exact as given)

Requested command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Supplied runner record, from tools data for this folder:
state=passed, ranAt=2026-12-02 11:46 UTC,
run=https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46874461473

~~~text
ok: two mismatches vs v1.0.0
ok: aligned pin is not a mismatch
ok: non-version tag ignored
ok: empty text -> no pins
ok: expected version normalized
mismatches: 2
Results: 15/15 checks passed
~~~

Exit code: the numeric exit code was not separately supplied in
the tools data (only state=passed), so no numeric exit is
invented here. This is the exact stdout tail supplied in this
step; earlier records in this file (06:35 UTC, 15/15) are
superseded by this newer supplied record.

Local execution in this step: `python3 self_test.py; echo exit=$?`
is **UNRUN** (no execution available in this step), so no local
stdout/exit is claimed for this commit's files, and this commit's
code is UNRUN. Only the supplied runner record above is evidence.

## Failing inputs from the supplied run

None. The supplied stdout above contains no `FAIL:` lines, so
there are no failing inputs to list verbatim from that run and
no implementation change was made to fix them. The earlier
'four pins found' failure was fixed in the scanner in a prior
commit (per GOAL.md); `self_test.py`/fixtures were not edited
to force a pass, and scan_llmd_pins.py is unchanged in this step.

## Untested / not confirmed

- Local `python3 self_test.py` in this step: UNRUN.
- The supplied 15/15 record is for the prior committed code;
  it is not claimed here as a pass for this commit's files.
- Live/real-world llm-d manifests: UNTESTED (offline only).
- Nothing uploaded or posted; no dataset URL exists.
