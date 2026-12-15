Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

# hex-color-rows

opportunity: none

Stdlib-only, offline converter from hex colors to
`r,g,b,a` integer components and normalized hex.
Input order is preserved in output. Input values are
data only; nothing in them is executed.

Accepted forms (leading `#` required):

- `#rgb` — shorthand, each nibble doubled, alpha 255:
  `#f00` -> normalized `#ff0000`, r=255,g=0,b=0,a=255;
  `#0F8` -> `#00ff88`.
- `#rrggbb` — alpha 255, normalized lowercase:
  `#FF8800` -> `#ff8800`, r=255,g=136,b=0,a=255.
- `#rrggbbaa` — alpha from the final byte, and the
  normalized form keeps 8 digits:
  `#ff000080` -> r=255,g=0,b=0,a=128.

Anything else is a bad row: missing `#` (`ff0000`),
`#rgba` 4-digit form, 1/2/5/7/more-than-8 digits,
non-hex characters (`#ggg`), bare `#`, or empty.
Uppercase input is accepted and normalized to lowercase.

`parse_hex_color(text)`, `process(values)`,
`process_lines(lines)` and `render_csv(result)` are
importable API functions, tested by the self-test.

## File/stdin vs --text (important)

Like the other row tools, blank lines and lines starting
with `#` are treated as comments in file/stdin mode — but
a hex color itself starts with `#`. So in file/stdin mode
a line `#ff0000` is skipped as a comment. Use `--text`
for actual colors:

~~~sh
python3 hex_color_rows.py --text "#f00" --text "#FF8800" --text "#ff000080"
~~~

In file/stdin mode a bare value such as `ff0000` is kept
and reported as a bad row (missing `#`), so mistakes are
visible rather than silently skipped. `process()` (API /
`--text`) never skips `#` values.

## Usage

~~~sh
python3 hex_color_rows.py --text "#f00" --text "#12345678"
python3 hex_color_rows.py --json --text "#f00" --text "bogus"
python3 hex_color_rows.py colors.txt
python3 hex_color_rows.py - < colors.txt
python3 self_test.py
~~~

Text output is CSV with header
`input,normalized,r,g,b,a,status,error` (standard `csv`
quoting). `--json` output is
`{"rows":[{index,input,normalized,r,g,b,a,ok,error}],"summary":{total,ok,bad},"clean":bool}`,
with `r,g,b,a` as `null` and `normalized` empty on bad rows.
With `--text`, the positional path is ignored.

## Exit codes

- `0` — clean: every row was a valid color.
- `1` — at least one bad row (invalid hex color).
- `2` — usage error: bad arguments, input file
  missing/unreadable/non-UTF-8.

## Self-test

`self_test.py` uses temp fixtures only: `#rgb` nibble
expansion, `#rrggbb`, `#rrggbbaa` alpha handling,
case normalization, whitespace trimming, a table of
invalid forms (including `#rgba`, missing `#`, wrong
lengths, non-hex), input-order preservation, CSV
shape, `--text` mode, file/stdin comment behaviour,
empty/comments-only input, and exit codes 0/1/2.
No pass is claimed from the writing step; the host
runner writes `SELFTEST_OUTPUT.md` after commit.

## Untested

- Untested beyond temp fixtures until the host runner logs fresh output.
- `#rgba` (4 digits) is deliberately invalid; use `#rrggbbaa` for alpha shorthand needs.
- Named colors (`red`, `rebeccapurple`), `rgb()`/`hsl()` functions, percentages, and colors without `#` are not accepted.
- No conversion to/from HSL, CMYK or floats in [0,1]; components are integers 0-255 only.
- File/stdin mode cannot carry `#` colors (they look like comments); see the --text note above.
