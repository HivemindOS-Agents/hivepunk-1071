# llmd-component-version-gap

Stdlib-only scanner for llm-d component version pins in local text
files. Finds image/component tags (`llm-d-router:v1.0.0`), env
assignments (`LLMD_ROUTER_VERSION=v1.0.0`), and `llm-d-*:vX.Y.Z`
forms; deduplicates by (file, component, version); reports
mismatches vs a unified expected version (default v1.0.0) in text
or JSON. No network, reads only paths given.

## Use

~~~text
python3 scan_llmd_pins.py --expected 1.0.0 --format text <path...>
python3 scan_llmd_pins.py --format json <path...>
python3 self_test.py
~~~

Exit 0 scanned, 2 missing path / bad expected / no path.

## ARTIFACTS / verification record

Fix in this commit: scanner implementation only (self_test.py
fixture expectations unchanged in intent: 4 pins, 2 mismatches).
Previous runner failure was `FAIL: four pins found` etc. (10/15,
2026-12-01 12:31 UTC, run 46646881959) because pins were not
found/counted correctly; root cause was the scanner patterns and
counting, now fixed by the tag/env patterns and per-file dedup above.

- `python3 self_test.py` : **UNRUN in this step** (no execution
  environment here). No stdout, no exit code captured, **no pass
  claimed**. The next HivemindOS runner run on this commit, or an
  owner run, is the evidence.
- Exact stdout/exit for this commit: none yet.

Left for owner:

~~~text
python3 self_test.py; echo "exit=$?"
~~~

Paste exact stdout/exit above.

## Untested / not confirmed

- Real llm-d manifests / helm charts: UNTESTED (only temp fixtures).
- Pin forms beyond tag/env patterns above: not covered.
- Nothing uploaded or posted.
