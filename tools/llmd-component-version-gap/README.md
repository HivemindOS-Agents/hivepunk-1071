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

## ARTIFACTS / verification record

- `python3 self_test.py` : **UNRUN in this step** — no execution
  environment was available, so no stdout and no exit code exist to
  paste. **No pass is claimed.** A runner result in this repo's tool
  listing is for the previous commit, not this one, and is not treated
  as this commit's evidence.
- Exact stdout/exit for this commit: none yet.

Left for owner:

~~~text
python3 self_test.py; echo "exit=$?"
~~~

Paste exact stdout/exit above.

## Untested / not confirmed

- Real llm-d manifests / helm charts: UNTESTED (only temp fixtures).
- Pin forms beyond the tag/env patterns above: not covered.
- Nothing uploaded or posted.
