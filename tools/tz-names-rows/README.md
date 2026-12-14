# tz-names-rows

opportunity: none

Stdlib-only generator that emits one deterministic row per timezone
name from the running interpreter's `zoneinfo.available_timezones()`.
No network calls, no third-party packages, and nothing beyond what
`zoneinfo` itself loads from the host.

Columns (in order): `zone,key,region,aliases,note`

- `zone` -- the zoneinfo key, e.g. `Europe/London`.
- `key` -- identical to `zone` (`zoneinfo` exposes keys only; there is
  no separate canonical name to report).
- `region` -- text before the first `/`, or empty for top-level keys
  such as `UTC`.
- `aliases` -- always empty. `available_timezones()` does not expose
  link/alias relationships, and this tool does not invent them by
  reading system tzdata files itself.
- `note` -- provenance, always `zoneinfo.available_timezones()`.

Rows are sorted alphabetically by `zone` (plain string sort), so
output is byte-for-byte reproducible for a given interpreter and
zoneinfo data set.

## Usage

~~~bash
python3 tz_rows.py                          # CSV to stdout
python3 tz_rows.py --json                   # JSON object to stdout
python3 tz_rows.py --out-dir out/           # writes out/timezones.csv + out/timezones.json
python3 tz_rows.py --override "UTC,Europe/London"
python3 tz_rows.py --region Europe          # only rows whose region starts with Europe
python3 tz_rows.py --region Eur --json      # prefix match is case-sensitive (Eur matches Europe)
python3 tz_rows.py --group-by region        # grouped counts CSV: region,count
python3 tz_rows.py --group-by region --json # grouped counts JSON
python3 tz_rows.py --group-by region --region America --override "America/New_York,UTC,America/Chicago"
python3 tz_rows.py --group-by region --out-dir out/  # grouped files written to out/timezones.csv/.json
~~~

`--json` output is one object: `{"count": N, "zones": [row, ...]}`
with the same fields in the same order as the CSV columns.

`--override ZONES` replaces the live zoneinfo set with a
comma-separated list (sorted, de-duplicated before output). It is
mainly for fixtures/tests: names are validated for shape (no empty
entries, no absolute paths, no `..` components, zone-name alphabet
only) but are not required to exist in the live set. An empty
override, an empty entry (`,,` or a trailing comma), or a bad name
exits `2` with a message on stderr and no rows on stdout.

`--region PREFIX` keeps only rows whose `region` starts with PREFIX
(case-sensitive plain prefix: `Eur` matches `Europe`, but rows with
empty region such as `UTC` never match a non-empty prefix). An empty
prefix or a prefix containing whitespace or characters outside
`[A-Za-z0-9_+]` plus `-` exits `2` with no stdout. A well-formed
prefix that matches nothing is success (`0`): header-only CSV, or
`{"count": 0, "zones": []}` in JSON.

`--group-by region` (the only supported value; anything else is an
argparse error, exit `2`) emits one row per distinct region in the
(filtered) row set, sorted by region with plain string sort (empty
region `""` first when present). CSV columns are `region,count`.
JSON is `{"total": T, "group_count": G, "groups": [{"region": ..., "count": ...}, ...]}`
where `total` is the number of rows counted and `group_count` the
number of groups. Grouping an empty row set yields header-only CSV /
`{"total": 0, "group_count": 0, "groups": []}` and exit `0`.
`--group-by` combines with `--region`, `--override`, `--json`, and
`--out-dir` (with `--out-dir`, `timezones.csv`/`timezones.json` hold
the grouped representation instead of rows).

Programmatic use:

~~~python
from tz_rows import (get_zones, build_rows, rows_to_csv, rows_to_json,
                     filter_by_region_prefix, group_by_region,
                     grouped_to_csv, grouped_to_json)
zones = get_zones()                    # sorted list of str
rows = build_rows(zones)               # list of dicts, FIELDS order
print(rows_to_csv(rows))
print(rows_to_json(build_rows(["UTC", "Europe/London"])))
rows = filter_by_region_prefix(rows, "Europe")  # raises ValueError on bad prefix
print(grouped_to_csv(group_by_region(rows)))
print(grouped_to_json(group_by_region(rows)))
~~~

Exit codes: `0` success (including empty filter/group results);
`2` bad arguments (argparse), empty/bad `--override`, empty/bad
`--region`, or an unwritable `--out-dir`. On exit `2` from
`--override`/`--region` validation nothing is written to stdout.

## Self-test

~~~bash
python3 self_test.py
~~~

Fixture-backed checks (no network, temp dirs only): import/API
shape, live count > 0, sorted order matching an independent
`sorted(available_timezones())`, row fields and region derivation,
CLI text mode emits parseable sorted CSV, CLI `--json` agrees with
text mode, `--out-dir` writes both files matching stdout output,
byte-identical regeneration, `--override` with fixture zones,
exit `2` for empty/bad override via API and CLI, plus `--region`
(prefix/exact/case-sensitive, fixture and live sets, empty-result
success, empty/bad prefix exit `2`) and `--group-by region`
(sorted deterministic counts summing to the row total, agreement
between CSV and JSON, combination with `--region`/`--override`,
empty-group success, and `--out-dir` grouped files matching stdout).

## Untested / limits

- Untested on interpreters/hosts other than the one running
  `self_test.py`: the zone set and count follow whatever tzdata the
  running `zoneinfo` loads, so counts differ between hosts and
  Python releases. If a host has no tzdata visible to `zoneinfo`,
  the live count is 0 and the count>0 self-test check fails there
  by design (it reports the host, it does not fix it).
- `aliases` is deliberately always empty: link/alias data (e.g. which
  zones are links to which canonical zones) is not exposed by the
  `zoneinfo` public API and is not derived from system files here.
- `--override` validates name shape only; it does not check that a
  zone exists in the live set or loads via `ZoneInfo`.
- `--region` is a case-sensitive prefix on the derived `region`
  field only; there is no substring/glob/case-insensitive mode, and
  prefixes containing `/` are rejected (regions never contain `/`).
- `--group-by` supports only `region`; adding another key would
  change the grouped CSV/JSON shapes described above.
- No pass is claimed from the writing step: run `python3 self_test.py`
  folder-alone and read the real `SELFTEST_OUTPUT.md` beside this README.
