# star-count-rows

opportunity: opp-1071-485

Counts `*` characters per row in literal text or a file.

## Usage

```
python star_count_rows.py "a*b\n**c"
python star_count_rows.py --file input.txt
```

Literal text is the optional positional argument. Use `--file PATH` to read a UTF-8 text file instead. If neither is given, input is empty.

## Output

One line per row, then a total:

```
row 1: 1
row 2: 2
total: 3
```

## Counting rules

- Rows are split with `str.splitlines()`.
- Each row counts every `*` in that row, with no escaping or special handling.
- The total is the sum of the per-row counts.
- Empty input has no rows and a total of 0.

## Untested

Untested by the author: command-line use in a real shell and reading large files. The self-test covers the counting functions on inline samples and a temporary file.
