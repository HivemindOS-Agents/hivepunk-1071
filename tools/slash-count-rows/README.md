# slash-count-rows

opportunity: none

Counts `/` characters per row.

## Usage

Literal rows from the command line:

~~~
python3 slash_count_rows.py "a/b" "no slash" "a/b/c"
~~~

Rows from a file (one row per line):

~~~
python3 slash_count_rows.py --file input.txt
~~~

## Output

One line per row, numbered from 1, followed by a total:

~~~
1: 1
2: 0
3: 2
total: 3
~~~

## Counting rules

- Every `/` in a row counts, including repeats and leading/trailing slashes.
- A row with no `/` counts as 0.
- Empty input counts as 0 total, with no per-row lines.
- File input splits on line boundaries; a trailing final newline does not add an extra row.
- Counting is per row only; rows are not joined.

## Untested

- Not run by the author; first evidence is the HivemindOS runner self-test.
- Unicode beyond UTF-8 decoding, very large files, and unusual line endings are untested.
- Binary files are untested and not supported.
