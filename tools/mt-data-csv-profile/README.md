Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

# mt-data-hex-color

Stdlib-only, offline parser turning hex colour strings into a normalized hex value plus RGB channels and luminance. Input values are data only; nothing in them is executed.

## Rules

- Accepted: optional leading `#`, then 3 or 6 hex digits, case-insensitive. Examples: `#f00`, `#FF0000`, `00ff00`, `#aBc`.
- A bare token without `#` must contain at least one digit, so a plain word made only of letters a-f (e.g. `bad`, `abc`) is a bad row, not a colour. With `#` the token is unambiguous, so `#bad` and `#abc` are colours.
- Normalized form: `#` plus 6 uppercase digits; 3-digit form is expanded per-digit (`#f00` -> `#FF0000`).
- `luminance = round(0.2126*r + 0.7152*g + 0.0722*b, 6)`.
- Bad rows: wrong length, non-hex digits, colour names, empty, and bare all-letter words. On bad rows CSV fields are empty and JSON fields are null.

`parse_color(text)`, `process(values)`, `process_lines(lines)`, `render_csv(result)` are importable.

## Usage

~~~sh
python3 hex_colors.py --text "#f00" --text "00ff00"
python3 hex_colors.py --json --text "#fff"
python3 hex_colors.py colours.txt
python3 self_test.py
~~~

File/stdin mode skips blank lines and comment lines where `#` is followed by a space or tab (or is a bare `#`), e.g. `# comment`. Lines like `#f00` and `#123` are colours, not comments, and are kept. Text output is CSV `input,normalized,r,g,b,luminance,status,error`. `--json` output is `{rows:[{index,input,normalized,r,g,b,luminance,ok,error}],summary:{total,ok,bad},clean:bool}`. `--text` takes priority over path.

## Exit codes

- `0` clean, `1` at least one bad row, `2` usage/unreadable input.

## Untested

- Untested beyond temp fixtures until the host runner logs fresh output.
- Alpha forms (`#RRGGBBAA`, `#RGBA`) are rejected by design.
- Named colours, `rgb(...)` functions, ranges and phrases are bad rows.
- File-mode comments: only `# ` / `#\t` / bare `#` lines are skipped; a `#`-line without space that is not a valid colour is a bad row, not a comment.
