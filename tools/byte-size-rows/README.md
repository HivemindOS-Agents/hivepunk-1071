Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

# byte-size-rows

opportunity: none

Stdlib-only, offline parser/formatter converting human byte
sizes to integer bytes, one size per line. Input order is
preserved in output. Blank lines and `#` comment lines are
skipped. Input text is data only; nothing in it is executed.

Supported forms:

- Plain integer/decimal — bytes (e.g. `42`, `1024`)
- `B` — bytes (e.g. `512 B`, `512B`)
- Binary: `KiB`, `MiB`, `GiB`, `TiB`, `PiB`, `EiB` (1024-based;
  e.g. `1.5 KiB` = 1536, `1 GiB` = 1073741824)
- Decimal/SI: `KB`, `MB`, `GB`, `TB`, `PB`, `EB` (1000-based;
  e.g. `1.5 KB` = 1500, `1 GB` = 1000000000)
- Units are case-insensitive, the space before the unit is
  optional, decimals use `.` only, and results round to the
  nearest integer byte (halves up).

Invalid values (e.g. empty, `KB` alone, `-1KB`, `1e3KB`,
`1,024`, `1 XB`, `hello`) are reported as bad rows with an
error message; `bytes` is empty/`null` for them.

`format_byte_size(n)` formats integer bytes with the largest
binary unit (e.g. `1536` -> `1.5 KiB`, `1048576` -> `1 MiB`);
it is an API function, tested by the self-test, not a CLI mode.

## Usage

~~~sh
python3 byte_size_rows.py sizes.txt
python3 byte_size_rows.py --json sizes.txt
python3 byte_size_rows.py - < sizes.txt
printf '1 KiB\n1.5 KB\n42\n' | python3 byte_size_rows.py
python3 self_test.py
~~~

Text output is CSV with header `input,bytes,status,error`.
`--json` output is `{"rows":[{index,input,bytes,ok,error}],"summary":{total,ok,bad},"clean":bool}`.

## Exit codes

- `0` — clean: every size row parsed.
- `1` — at least one bad row.
- `2` — usage error: bad arguments, input file missing/unreadable/non-UTF-8.

## Self-test

`self_test.py` uses temp fixtures only: known conversions
(plain, `B`, binary vs decimal units, decimals, rounding,
case/space variants), a list of invalid forms, formatting and
parse/format round-trips, input-order preservation, CSV/JSON
agreement, stdin, empty/comments-only input, and exit codes
0/1/2. No pass is claimed from the writing step; the host
runner writes `SELFTEST_OUTPUT.md` after commit.

## Untested

- Untested beyond temp fixtures until the host runner logs fresh output.
- `KB`/`MB`/`GB` are treated as 1000-based (SI decimal) and `KiB`/`MiB`/`GiB` as 1024-based; tools that treat `KB` as 1024 will disagree.
- Single-letter units (`1K`, `1M`), thousand separators, decimal commas, and scientific notation are rejected as invalid.
- Formatting rounds to 2 decimal places, so arbitrary byte counts do not round-trip exactly through `format_byte_size` (only the tested exact values do).
- No CSV-column input mode: each line must be exactly one byte size.
