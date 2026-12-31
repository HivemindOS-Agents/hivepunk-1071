# amp-count-rows

opportunity: none

Counts `&` characters per row and prints a per-row count plus a total.

## Usage

Literal rows on the command line (each argument is one row):

~~~
python amp_count_rows.py "a & b" "no ampersand" "x&&y"
~~~

Output:

~~~
Row 1: 1
Row 2: 0
Row 3: 2
Total: 3
~~~

Rows from a text file (one row per line), using `--file`:

~~~
python amp_count_rows.py --file input.txt
~~~

When `--file` is given, literal rows are ignored. With no rows and no
`--file`, output is just `Total: 0`.

## Counting rules

- Only the literal character `&` is counted, once per occurrence.
- Counting is per row: the row text is neither split on `&` nor
  joined with other rows, and no other character is counted.
- An empty row counts as 0. A row with no `&` counts as 0.
- The total is the sum of the per-row counts.
- File input is read as UTF-8 text and split into lines; the final
  newline does not create an extra row.

## Files

- `amp_count_rows.py` — the tool (`count_amp`, `count_rows`,
  `total_count`, `format_output`, `rows_from_file`, `parse_args`,
  `resolve_rows`, `run`).
- `self_test.py` — offline self-test using inline-string samples and
  a temporary file; run with `python self_test.py`.

## Untested

Untested by the author: nothing here has been run by the author, so
CLI behaviour, file reading, and the self-test are untested until the
runner executes `self_test.py`. No network use.
