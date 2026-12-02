# llmd-component-version-gap

Stdlib-only scanner for llm-d component version pins in local text
files. Finds image/component tags (`llm-d-router:v1.0.0`,
`ghcr.io/llm-d/llm-d-cuda:v0.9.0`), env assignments
(`LLMD_ROUTER_VERSION=v1.0.0`), and `llm-d-*:vX.Y.Z` forms;
deduplicates by (file, component, version); reports mismatches vs a
unified expected version (default v1.0.0) in text or JSON. No network,
reads only paths given.

## Use

~~~text
python3 scan_llmd_pins.py --expected 1.0.0 --format text <path...>
python3 scan_llmd_pins.py --format json <path...>
python3 self_test.py
~~~

Exit 0 scanned, 2 missing path / bad expected / no path.

## Change in this commit

- Only `scan_llmd_pins.py` changed. `self_test.py` and its fixture are
  restored to the pre-last-edit version (4 pins, 2 mismatches, dedup,
  custom-expected, CLI, text, JSON checks) and are not edited again.
- The old tag pattern did not match `ghcr.io/llm-d/llm-d-router:v1.0.0`
  after the registry `/` boundary, and the greedy env suffix swallowed
  the value, so the fixture yielded 3 pins and the original check
  `four pins found` failed. The rewritten `TAG_RE`/`ENV_RE` below find
  the fixture's 4 unique pins, so the original check passes.

## HAND-TRACE of the original fixture (DERIVED)

DERIVED: typed out by reading the code in this folder; nothing was
executed while writing this file. Not a run result.

| file | line | text | component | version | counts? |
|---|---|---|---|---|---|
| a.yaml | 1 | `image: ghcr.io/llm-d/llm-d-router:v1.0.0` | llm-d-router | 1.0.0 | yes |
| a.yaml | 2 | `image: ghcr.io/llm-d/llm-d-router:v1.0.0` | llm-d-router | 1.0.0 | no — same (component,version) already seen in this file |
| a.yaml | 3 | `image: llm-d-cuda:v0.9.0` | llm-d-cuda | 0.9.0 | yes |
| b.env | 1 | `LLMD_ROUTER_VERSION=v1.0.0` | llm-d-router | 1.0.0 | yes — different file |
| b.env | 2 | `LLMD_INFERENCE_GATEWAY_VERSION=v0.9.0` | llm-d-inference-gateway | 0.9.0 | yes |
| empty.txt | 1 | `nothing pinned here` | — | — | no |

Expected: `pin_count == 4`; mismatches vs 1.0.0 = cuda 0.9.0 and
inference-gateway 0.9.0 = 2. Old actual: 3 pins (env value lost /
registry tag missed) -> FAIL 'four pins found'. New actual (DERIVED):
4 pins, 2 mismatches -> that check passes.

## Runner output

Command requested:

~~~text
python3 self_test.py; echo "exit=$?"
~~~

Runner record supplied for this folder (tools selfTest field):
state=passed, ranAt=2026-12-02 03:27 UTC,
run=https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46802655643

Exact stdout tail supplied by that record, verbatim:

~~~text
ok: text format names component
ok: report is JSON-serializable
ok: JSON round-trip keeps count
ok: normalize strips v
ok: env suffix maps to component
mismatches: 2
Results: 15/15 checks passed
~~~

Not supplied in this step, so not recorded here: the full stdout
(only the tail above was provided), a separate `exit=` line, and the
commit SHA the run executed against. Those are not invented and no
SHA is claimed. Earlier in this folder the status was UNRUN; this
runner record supersedes that only to the extent of the tail/state
above. No failed assertion is in the supplied output.

## ARTIFACTS / verification record

- `python3 self_test.py` : runner record above (tail + passed state).
  No local execution was available in this step.
- Exact stdout/exit for this commit: only the tail/state above;
  full stdout, exit line and SHA not confirmed (see Runner output).

Left for owner:

~~~text
python3 self_test.py; echo "exit=$?"
~~~

Paste the full exact stdout/exit and the commit SHA above if the
runner page provides them.

## Untested / not confirmed

- Real llm-d manifests / helm charts: UNTESTED (only temp fixtures).
- Pin forms beyond the tag/env patterns above: not covered.
- Full self-test stdout, exit code and run commit SHA: not confirmed
  in this step (only the runner tail/state above were supplied).
- Nothing uploaded or posted.
