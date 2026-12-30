# at-count-rows

opportunity: none

Counts the character `@` in each row and prints a per-row count plus a total.

## Usage

Literal rows (each command-line argument is one row):

```
python3 at_count_rows.py "a@b" "no sign" "@@"
```

Output:

```
1: 1
2: 0
3: 2
total: 3
```

From a file (one row per line):

```
python3 at_count_rows.py --file rows.txt
```

## Counting rules

- Rows are numbered from 1 in input order.
- Every occurrence of `@` in a row counts; there is no escaping or special syntax.
- Empty rows count 0. A final line without a trailing newline is still a row when read from a file.
- `total:` is the sum of all per-row counts.
- With no arguments and no `--file`, there are no rows and output is `total: 0`.
- Passing both `--file` and literal rows is an error.

## Untested

- Not run by the author; the repository runner's self-test result is the first evidence.
- Very large files, non-UTF-8 files, and files with unusual line endings are untested.
- Rows containing newlines cannot be passed as a single literal argument without shell quoting tricks.
