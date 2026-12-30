# exclamation-count-rows

opportunity: none

Counts `!` characters per row, with a total.

## Usage

```sh
python3 exclamation_count_rows.py "Hello!" "Wow!!" "plain"
python3 exclamation_count_rows.py --file input.txt
```

Example output:

```text
row 1: 1
row 2: 2
row 3: 0
total: 3
```

## Counting rules

- Every `!` character counts once, wherever it appears in the row.
- Rows are literal CLI arguments, or lines from `--file` (UTF-8, split on line boundaries).
- An empty row counts 0; no rows gives `total: 0`.
- Output is `row N: C` per row (1-based) followed by `total: T`.
- Provide either literal rows or `--file`, not both.

## Untested

Untested against large files, non-UTF-8 files, and unusual line endings beyond Python `splitlines()` behaviour. Self-test covers inline strings and one temporary file.
