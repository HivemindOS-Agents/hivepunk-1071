# llmd-component-version-gap

Local scanner: finds every llm-d component pin (image tag,
`LLMD_*_VERSION`, `llm-d-*:vX.Y.Z`, including registry-prefixed
image tags) in given text files, deduplicates per file, and
lists those not at the unified `v1.0.0`. Stdlib only, no network.

## Use

~~~text
python3 scan_llmd_pins.py [--expected v1.0.0] [--json] FILE...
python3 self_test.py; echo exit=$?
~~~

Exit codes: 0 = all pins aligned, 1 = mismatches found or
read error, 2 = no files given. Non-version tags (`:latest`)
are ignored.

## Fix in this commit (scan_llmd_pins.py only)

The supplied failing check was `scan_file dedup + file field`:
`len(fr["pins"]) == 3 and fr["file"] == str(p)`. Root cause:
`ghcr.io/llm-d/llm-d-router:v1.0.0` was counted twice — once as
the registry-prefixed image pin and once as a short
`llm-d-router` pin — giving 4 pins instead of 3. Fix:
the short-pin pattern now has a negative lookbehind so a
`llm-d-*` tail preceded by `/` (or word/dot/dash) is not
counted separately from its image reference. `scan_file`
keeps the top-level `file` field and now also stamps `file`
on each pin and mismatch entry in its result. `self_test.py`
and fixtures were not edited.

## Runner output (supplied record, exact as given)

Requested command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Supplied runner record, from tools data for this folder:
state=failed, ranAt=2026-12-02 15:02 UTC,
run=https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46909528242

~~~text
FAIL: scan_file dedup + file field
  llm-d-inference v0.3.0 [MISMATCH]
  llm-d-router v1.0.0 [ok]
mismatches: 2
ok: CLI exits 1 on mismatch
usage: python3 scan_llmd_pins.py [--expected v1.0.0] [--json] FILE...
ok: CLI exits 2 without files
Results: 14/15 checks passed
~~~

Exit code: the numeric exit code was not separately supplied
in the tools data (only state=failed), so no numeric exit is
invented here.

Priority supplied records (same folder, earlier runs):
2026-12-02 12:18 UTC, run 46879714972, 15/15 passed;
2026-12-02 11:46 UTC, run 46874461473, 15/15 passed.

Local execution in this step: `python3 self_test.py; echo exit=$?`
is **UNRUN** (no execution available in this step), so no local
stdout/exit and no post-fix pass are claimed for this commit's
files.

## Failing inputs from the supplied run

Exact failing line (verbatim, above):
`FAIL: scan_file dedup + file field`
Input is the self-test's own SAMPLE fixture scanned via
`scan_file` on a temp `deploy.yaml` (see self_test.py, unedited).

## Untested / not confirmed

- Local `python3 self_test.py` in this step: UNRUN.
- Post-fix pass: UNRUN locally; to be confirmed by the next
  runner run of the unedited self-test.
- Live llm-d upstream pin state: UNTESTED (context only:
  https://github.com/kserve/kserve/issues/6699).
- Nothing uploaded or posted; no dataset URL exists.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this
folder and paste exact stdout/exit if a local record is wanted.
