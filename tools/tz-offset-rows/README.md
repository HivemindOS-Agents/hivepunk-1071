# tz-offset-rows

opportunity: none

Stdlib-only tool that lists every zone from the running interpreter's
`zoneinfo.available_timezones()`, sorted by zone, with its UTC offset
at a chosen instant. No network calls, no third-party packages.

Columns (rows mode, in order): `zone,region,utc_offset,offset_seconds`

- `zone` -- zoneinfo key, e.g. `Europe/London`.
- `region` -- text before the first `/`, or empty for top-level keys such as `UTC`.
- `utc_offset` -- offset from UTC at `--at`, formatted `+HH:MM` (with `:SS` only if non-zero seconds exist), e.g. `+00:00`, `-05:00`, `+05:45`.
- `offset_seconds` -- the same offset in whole seconds, e.g. `-18000`.

Offsets are computed as `ZoneInfo(zone)` utcoffset at the `--at`
instant (the instant is converted into each zone, so DST is evaluated
correctly for that moment). Output is sorted by `zone` (plain string
sort) and is byte-for-byte reproducible for a given interpreter,
zoneinfo data, and `--at` value.

## Usage

~~~bash
python3 tz_offsets.py                                  # CSV for all zones, today (UTC)
python3 tz_offsets.py --at 2024-01-15                  # winter offsets
python3 tz_offsets.py --at 2024-07-15                  # summer offsets (DST differs)
python3 tz_offsets.py --at 2024-07-15T12:00:00Z --json
python3 tz_offsets.py --at 2024-01-15 --region Europe  # only European regions
python3 tz_offsets.py --at 2024-01-15 --group-by offset        # counts per offset (CSV)
python3 tz_offsets.py --at 2024-01-15 --group-by offset --json # counts per offset (JSON)
python3 tz_offsets.py --at 2024-01-15 --compare-at 2024-07-15          # zones whose offset changes (CSV)
python3 tz_offsets.py --at 2024-01-15 --compare-at 2024-07-15 --json   # same, JSON
python3 tz_offsets.py --at 2024-01-15 --compare-at 2024-07-15 --region Europe --json
~~~

`--at` accepts:

- a date `YYYY-MM-DD` (midnight UTC),
- a naive datetime `YYYY-MM-DDTHH:MM:SS` (assumed UTC),
- a trailing `Z`, or an explicit offset such as `+02:00`.

`).`With no `--at`, today at midnight UTC is used; `--compare-at` accepts the same forms and, on its own, compares today against it. A bad, empty, or impossible date (e.g. `2024-13-40`, `not-a-date`) in either `--at` or `--compare-at` exits `2` with a message on stderr and nothing on stdout.

`--json` rows output is one object:
`{"at": "<iso instant>", "count": N, "zones": [row, ...]}` with the
same fields in the same order as the CSV columns.

`--compare-at ISO` lists only zones whose UTC offset differs between
`--at` and `--compare-at`, sorted by `zone`. Columns:
`zone,region,offset_at,offset_seconds_at,offset_compare_at,offset_seconds_compare_at,delta_seconds`
where `delta_seconds = offset_seconds_compare_at - offset_seconds_at`
(signed integer seconds; e.g. `Europe/London` winter->summer is
`3600`, `Australia/Sydney` winter->summer is `-3600`). Zones with no
change (e.g. `UTC`, `Asia/Kathmandu`) and zones with an unloadable
offset at either instant are excluded. JSON is
`{"at": ..., "compare_at": ..., "count": N, "zones": [...]}` with the
same fields. Comparing an instant to itself yields an empty result
(header-only CSV / `count: 0`) with exit `0`. `--compare-at` may be
combined with `--region` and `--json`, but not with `--group-by`
(that combination exits `2`).

`--region PREFIX` keeps only rows whose `region` starts with PREFIX
(case-sensitive plain prefix). Empty/whitespace/bad-character prefixes
exit `2`. A well-formed prefix matching nothing is success (`0`):
header-only CSV, or `{"count": 0, "zones": []}` in JSON (with `at`).
The filter applies in rows, group-by, and compare modes.

`--group-by offset` (the only supported value) emits one row per
distinct offset in the (filtered) row set, sorted numerically by
`offset_seconds` then by `utc_offset` string. CSV columns are
`utc_offset,offset_seconds,count`. JSON is
`{"at": ..., "total": T, "group_count": G, "groups": [...]}`.
Grouping an empty set yields header-only CSV /
`{"total": 0, "group_count": 0, "groups": []}` and exit `0`. If a zone
cannot be loaded its offset fields are empty and it forms a final
empty-offset group in grouped mode.

Programmatic use:

~~~
from tz_offsets import parse_at, parse_compare_at, build_rows, build_compare_rows, rows_to_csv, compare_to_csv, group_by_offset, grouped_to_csv
at = parse_at("2024-01-15")
cmp = parse_compare_at("2024-07-15")
rows = build_rows(at)                       # all zones, sorted
print(rows_to_csv(rows))
changed = build_compare_rows(at, cmp)       # only zones whose offset differs
print(compare_to_csv(changed))
print(grouped_to_csv(group_by_offset(rows)))
~~~

Exit codes: `0` success (including empty filter/group/compare results);
`2` bad arguments, bad `--at`/`--compare-at`, empty/bad `--region`, or
`--compare-at` combined with `--group-by`. On exit `2` nothing is
written to stdout.

## Self-test

~~~
python3 self_test.py
~~~

Fixture-backed checks (no network): import/API shape, live zone count
> 0 and sorted order matching an independent
`sorted(available_timezones())`, known winter/summer offsets for
`Europe/London`, `America/New_York`, `UTC`, `Asia/Kathmandu`,
`Australia/Sydney` at fixed `--at` dates, CSV/JSON agreement, region
filtering, group-by-offset counts summing to the row total and sorted
numerically, compare mode (known DST deltas, no-change zones excluded,
both offsets + `delta_seconds`, region filter, determinism, empty
compare), and exit `2` for bad dates (including bad `--compare-at`)
and bad region prefixes via API and CLI.

## Untested / limits

- Untested on interpreters/hosts other than the one running
  `self_test.py`: the zone set, offsets, and any historical/future
  DST rules follow whatever tzdata the running `zoneinfo` loads, so
  results differ between hosts and Python releases. If a host has no
  tzdata visible to `zoneinfo`, the live count is 0 and the count>0
  self-test check fails there by design.
- `--at`/`--compare-at` with an explicit offset or naive datetime is
  treated as an instant (naive = UTC); there is no "wall time in each
  zone" mode. Around DST transitions the offset depends on the exact
  instant, by design.
- Historical offsets with non-zero seconds (pre-standardisation
  zones) are formatted with `:SS` in offset fields; `offset_seconds`
  is truncated to whole seconds via `int(total_seconds())`, and
  `delta_seconds` is the difference of those whole-second values.
- Zones that fail to load yield empty offset fields rather than an
  error in rows/group mode; in compare mode a zone with an empty
  offset at either instant is excluded (no delta can be computed).
- No pass is claimed from the writing step: run `python3 self_test.py`
  folder-alone and read the real `SELFTEST_OUTPUT.md` beside this README.
