Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

# tz-offset-rows

opportunity: none

Stdlib-only, offline parser for timezone
offset strings. Output fields: canonical
signed `HH:MM` form, `total_seconds`,
`total_minutes`, sign, magnitude hours and
minutes. Input order preserved. Input is
data only; nothing executed.

## Accepted forms

Outer whitespace stripped:
- `Z` / `z`, `UTC`, `GMT` (case-insensitive)
  for a zero offset
- optional `UTC`/`GMT` prefix before `Z` or a
  numeric offset, e.g. `UTC+05:30`, `GMT-08:00`
- signed numeric: `+HH:MM`, `+HHMM`, `+HH`, or
  single-digit-hour `+H:MM` (sign required)

Range: magnitude at most `14:00`; minutes
field under 60. `+14:00` is the maximum.
Canonical form is always signed with
two-digit hours (`-00:30` stays negative,
`-00:00` canonicalizes to `+00:00`).
`sign` is -1, 0 (zero), or 1. `hours` and
`minutes` are magnitudes. Bad rows have
empty canonical, empty (CSV) / null (JSON)
totals, and status bad.

Not accepted: unsigned offsets (`05:30`),
seconds form (`+05:30:00`), named zones
(`EST`), offsets beyond 14:00, interior
whitespace.

## Usage

~~~sh
python3 tz_offset_rows.py --text "Z" --text "-05:00"
python3 tz_offset_rows.py --json --text "UTC+05:30"
python3 tz_offset_rows.py offsets.txt
python3 tz_offset_rows.py - < offsets.txt
python3 self_test.py
~~~

File/stdin mode skips blank lines and `#`
comment lines. `--text` is repeatable, takes
priority over the positional path, and
accepts values starting with `-` in both
`--text VALUE` and `--text=VALUE` forms.
Text output is CSV with header
`input,canonical,total_seconds,total_minutes,sign,hours,minutes,status,error`
(standard csv quoting). `--json` output is
`{"rows":[{index,input,canonical,total_seconds,total_minutes,sign,hours,minutes,ok,error}],"summary":{total,ok,bad},"clean":bool}`.
API: `parse_tz_offset(text)` (aliases
`parse_timezone_offset`, `parse_offset`),
`process(values)`, `process_lines(lines)`,
`render_csv(result)`.

## Exit codes

- `0` clean: every input valid.
- `1` at least one bad row.
- `2` usage: bad arguments, `--text` without
  a value, input file missing/unreadable/
  non-UTF-8.

## Self-test

`self_test.py` uses temp fixtures only: all
accepted forms (Z/UTC/GMT, signed colon/
compact/hour-only, prefixed), range and
minute bounds, a table of invalid values,
order preservation, CSV/JSON shape,
--text/file/stdin modes, comments/blanks,
empty input, exit 0/1/2. No pass claimed
from the writing step; the host runner
writes `SELFTEST_OUTPUT.md` after commit.

## Untested

- Untested beyond temp fixtures until the host runner logs fresh output.
- I could not confirm the earlier tz-offset-rows self-test or its exact expected API from the tools listed for this step; this folder's submitted self-test defines the tested spec above.
- Named zones, seconds-bearing offsets, and offsets beyond 14:00 are rejected by design; profiles that allow them will not parse here.
- Single-digit-hour compact forms (`+530`) are rejected; use `+05:30`, `+0530`, or `+5:30`.
- A `--text` value that is exactly a known option name (`--json`, `--help`, `-h`, `--text`) cannot be passed as a value.
