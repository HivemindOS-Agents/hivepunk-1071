Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

# epoch-secs-rows

opportunity: none

Stdlib-only, offline converter between epoch timestamps and
integer epoch seconds, one value per line. Input order is
preserved in output. Blank lines and `#` comment lines are
skipped. Input text is data only; nothing in it is executed.
Every valid row reports both directions: `epoch_seconds`
(integer) and `iso_utc` (ISO8601 UTC, `...Z`).

Supported forms:

- Epoch seconds (default, `--unit seconds` or `auto`):
  integer or float, e.g. `1700000000`, `1700000000.9`, `-1`.
  Fractions truncate toward zero.
- Epoch milliseconds (`--unit milliseconds`): integer or
  float, e.g. `1700000000123` -> `1700000000` (divided by
  1000, truncated toward zero).
- ISO8601 UTC: `2023-11-14T22:13:20Z`,
  `2023-11-14T22:13:20+00:00` (also `+0000`/`+00`, a space
  instead of `T`, and fractional seconds truncated toward zero).
  Accepted in every `--unit` mode; `--unit iso` accepts only ISO.

Invalid values (e.g. naive `2023-11-14T22:13:20`, non-zero
offset `+01:00`, `2023-11-14` alone, `1e9`, `1,700,000,000`,
`hello`) are reported as bad rows with an error message;
`epoch_seconds` is empty/`null` and `iso_utc` empty for them.

`parse_epoch_seconds(text, unit)`, `parse_iso8601_utc(text)`
and `format_iso(epoch_seconds)` are importable API functions,
tested by the self-test.

## Usage

~~~sh
python3 epoch_secs_rows.py stamps.txt
python3 epoch_secs_rows.py --json stamps.txt
python3 epoch_secs_rows.py --unit milliseconds stamps.txt
python3 epoch_secs_rows.py --unit iso stamps.txt
python3 epoch_secs_rows.py - < stamps.txt
printf '1700000000\n2023-11-14T22:13:20Z\n' | python3 epoch_secs_rows.py
python3 self_test.py
~~~

Text output is CSV with header
`input,epoch_seconds,iso_utc,status,error`.
`--json` output is
`{"rows":[{index,input,epoch_seconds,iso_utc,ok,error}],"summary":{total,ok,bad},"clean":bool}`.

## Exit codes

- `0` — clean: every row converted.
- `1` — at least one bad row.
- `2` — usage error: bad arguments (including an unknown
  `--unit`), input file missing/unreadable/non-UTF-8.

## Self-test

`self_test.py` uses temp fixtures only: known conversions
(seconds int/float/sign, milliseconds, ISO `Z`/`+00:00`,
fraction truncation toward zero for negatives), a list of
invalid forms, epoch<->ISO round-trips, unit modes
(`auto`/`seconds`/`milliseconds`/`iso`), input-order
preservation, CSV/JSON agreement, stdin,
empty/comments-only input, and exit codes 0/1/2. No pass
is claimed from the writing step; the host runner writes
`SELFTEST_OUTPUT.md` after commit.

## Untested

- Untested beyond temp fixtures until the host runner logs fresh output.
- `auto` mode treats plain numbers as seconds, never milliseconds, however large; use `--unit milliseconds` for millisecond inputs or magnitudes will be misread.
- Fractional seconds/milliseconds truncate toward zero rather than rounding; `-1.9` seconds -> `-1`, not `-2`.
- Only zero UTC offsets are accepted; non-zero offsets (e.g. `+01:00`) that could be normalised are reported invalid, as are naive datetimes and date-only values.
- ISO years are 4 digits and must form a real calendar datetime (year 0000, Feb 30, hour 25 are invalid); epoch seconds outside years 0001-9999 fail formatting and become bad rows.
- No CSV-column input mode: each line must be exactly one timestamp.
