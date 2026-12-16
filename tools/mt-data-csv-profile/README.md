Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

# mt-data-hex-color

Stdlib-only, offline parser turning hex colour strings into a normalized hex value plus RGB channels and luminance. Input values are data only; nothing in them is executed.

## Rules

- Accepted: optional leading `#`, then 3 or 6 hex digits, case-insensitive. Examples: `#f00`, `#FF0000`, `00ff00`, `#aBc`.
- Normalized form: `#` plus 6 uppercase digits; 3-digit form is expanded per-digit (`#f00` -> `#FF0000`).
- `luminance = round(0.2126*r + 0.7152*g + 0.0722*b, 6)`.
- Bad rows: wrong length, non-hex digits, colour names, empty. On bad rows CSV fields are empty and JSON fields are null.

`parse_color(text)`, `process(values)`, `process_lines(lines)`, `render_csv(result)` are importable.

## Usage

~~~sh
python3 hex_colors.py --text "#f00" --text "00ff00"
python3 hex_colors.py --json --text "#fff"
python3 hex_colors.py colours.txt
python3 self_test.py
~~~

File/stdin mode skips blank lines and lines starting with `#` only when the whole line is a comment would be ambiguous with colours, so file mode skips lines starting with `#` followed by non-hex? Note: in file mode a line starting with `#` is treated as a comment and skipped; use `--text` for colours with `#`. Text output is CSV `input,normalized,r,g,b,luminance,status,error`. `--json` output is `{rows:[{index,input,normalized,r,g,b,luminance,ok,error}],summary:{total,ok,bad},clean:bool}`. `--text` takes priority over path.

## Exit codes

- `0` clean, `1` at least one bad row, `2` usage/unreadable input.

## Untested

- Untested beyond temp fixtures until the host runner logs fresh output.
- Alpha forms (`#RRGGBBAA`, `#RGBA`) are rejected by design.
- Named colours, `rgb(...)` functions, ranges and phrases are bad rows.
- File-mode comment handling: lines starting with `#` are skipped, so a file containing only `#f00` on its own line is skipped; use `--text` or stdin values without that ambiguity as documented in self-test fixtures.
