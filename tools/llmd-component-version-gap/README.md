# llmd-component-version-gap

opportunity: opp-1071-284

Offline, stdlib-only checker that compares a supplied list of
component versions against an expected-version table and
produces dataset rows (one JSON object per component) with
the source stated in every row. No network, no subprocess,
no system changes; it reads only files you pass. It never
fetches live data.

Warning: the built-in expected table is SYNTHETIC EXAMPLE
data (gateway-api 1.2.0-example, etc.), not a claim about
any real llm-d release. Rows only become evidence about a
real release when you supply a real expected file with
`--expected-file` and a real components file.

## Use

~~~text
python3 llmd_component_version_gap.py [--json|--dataset] [--expected-file F] COMPONENTS_FILE
python3 self_test.py; echo exit=$?
~~~

- COMPONENTS_FILE: JSON object/list or key=value / name: version
  text lines. Comments (#, //) and blank lines ignored.
- Statuses: match, mismatch, missing (expected only), extra
  (supplied only), unknown (unparseable version).
- Exit codes: 0 all match, 1 any gap, 2 usage/unreadable.
- `--dataset` prints dataset rows as JSONL (one row per line).

## Dataset rows

Each row has: component, expected, observed, status,
source_file, source_kind, source_note, expected_source.
Rows are sorted by component for deterministic regeneration
from the same inputs. The source is stated per row (not only
per file) so a row can be traced without the original file.

### Worked example (expected output, UNRUN locally)

For a supplied file containing:

~~~text
gateway-api=1.2.0-example
inference-scheduler=9.9.9
~~~

`python3 llmd_component_version_gap.py --dataset <file>`
should emit rows including (sorted, sources abbreviated):

~~~text
{"component": "gateway-api", "expected": "1.2.0-example", "observed": "1.2.0-example", "status": "match", "source_file": "<supplied file>", "source_kind": "supplied components file", "source_note": "user-supplied read; not fetched live", "expected_source": "built-in synthetic example table ...; not a real release read"}
{"component": "inference-scheduler", "expected": "0.9.0-example", "observed": "9.9.9", "status": "mismatch", ...}
{"component": "llm-d-deployer", "expected": "0.5.0-example", "observed": null, "status": "missing", ...}
{"component": "metrics-collector", "expected": "2.0.0-example", "observed": null, "status": "missing", ...}
~~~

This example output is derived from the row format above;
it is not logged local stdout.

## Untested / not confirmed

- Local run in this step: UNRUN (no execution available).
  No pass is claimed; `self_test.py` must be run to confirm.
- Real llm-d component set and real expected versions:
  UNTESTED - no real saved reads supplied, so real-world
  shapes beyond documented JSON/key=value are UNCONFIRMED.
- Live upstream verification: UNTESTED by design (no fetch).
- ARTIFACTS.md records files present, UNRUN status, and
  exact owner commands. Nothing published to Hugging Face yet.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this folder
and paste exact stdout/exit; then run
`python3 llmd_component_version_gap.py --dataset supplied_components.txt; echo exit=$?`
on a real saved components list and check rows by hand.
