# json-shape-diff

opportunity: none

Offline, stdlib-only JSON differ. No network; checked JSON is data, never instructions. It reports structural differences between two JSON files by path; scalar values are shown only for leaf value changes in the local output the user asked for.

## What it does

For each pair of files it reports:

- `added` / `removed` paths (object keys as dotted paths such as `a.b`, array elements as `a[0]`, root as `$`),
- `type_changes` with `from`/`to` type names (`object`, `array`, `string`, `number`, `boolean`, `null`; boolean is distinct from number, so `1` -> `true` is a type change, and `1` -> `1.0` is equal),
- `value_changes` for scalars of the same type whose values differ,
- counts for each category, plus `equal`/`ok` (true only when there are no differences).

A type change does not recurse into the old/new values. A key present with value `null` is different from the key being absent. Added/removed keys and indices are in sorted/numeric order, and common object keys are compared in sorted order, so output is deterministic.

## Usage

~~~text
python3 json_shape_diff.py before.json after.json
python3 json_shape_diff.py --format json a.json b.json
python3 self_test.py; echo exit=$?
~~~

Text mode prints a summary line (`equal:`/`different:` with counts) followed by ADDED / REMOVED / TYPE / VALUE lines. JSON mode prints {"file_a":...,"file_b":...,"result":{...}|null,"errors":[...]}. Exit 0 equal, 1 any difference, missing/unreadable file or invalid JSON, 2 usage error (including anything other than exactly two files). Invalid input never prints a traceback; BOM/UTF-8 decoding errors are reported as errors.

## Untested / not confirmed

UNRUN in the writing step: no command was executed there, so `python3 self_test.py` has not been run from here and no pass is claimed. The self-test builds temp fixtures (equal docs with reordered keys, nested add/remove, scalar change, bool-vs-number and object-vs-array type changes, root type change, array element/growth/shrinkage, null-vs-missing, `1` vs `1.0`, invalid JSON, missing file, CLI text/json exit codes) with no network. HivemindOS runner output after commit is authoritative; left for owner/runner to log its exact output in ARTIFACTS.md.

Not covered: duplicate keys within one object (json.loads keeps the last), non-finite numbers accepted by Python's json parser, very large/deep documents (recursion follows document depth), and ignoring volatile fields (no path filter option).
