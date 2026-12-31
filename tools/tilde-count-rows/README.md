# tilde-count-rows

opportunity: none

Counts the `~` character in each row and prints a per-row count plus a total.

## Usage

Count literal rows given on the command line:

~~~
python3 tilde_count_rows.py "a~b" "~~" "plain"
~~~

Output:

~~~
row 1: 1
row 2: 2
row 3: 0
total: 3
~~~

Count rows from a file instead (one row per line):

~~~
python3 tilde_count_rows.py --file rows.txt
~~~

## Counting rules

- Every `~` in a row counts, including repeats and adjacent `~` characters.
- Rows with no `~` count as 0.
- Empty input produces only `total: 0`.
- `--file` reads the file as UTF-8 text and splits it into lines; a trailing newline does not create an extra row.
- Literal rows are used when `--file` is not given.

## Untested

Untested: this tool was not run by the author before commit; the repository self-test runner result is the first evidence. Large files, non-UTF-8 files, and unusual shell quoting were not tested.
