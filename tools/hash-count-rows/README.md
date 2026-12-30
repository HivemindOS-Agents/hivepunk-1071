# hash-count-rows

opportunity: none

Counts `#` characters per row (line) and prints a per-row count plus a total.

## Usage

Count literal text passed as an argument (each line in the argument is a row):

~~~sh
python3 hash_count_rows.py "a#b##c"
python3 hash_count_rows.py "# heading
plain line
## sub"
~~~sh

Count text read from a file:

~~~sh
python3 hash_count_rows.py --file notes.txt
~~~sh

Example output:

~~~text
row 1: 3
row 2: 0
row 3: 2
total: 5
~~~

## Counting rules

- Rows are the lines produced by splitting the input on line boundaries (`splitlines`).
- Every `#` character in a row is counted, wherever it appears (start, middle, end, or repeated).
- Other characters, including spaces and punctuation, are not counted.
- A row with no `#` counts as 0.
- The total is the sum of all per-row counts.
- Empty input has 0 rows and a total of 0.

## Untested

- Not run by the author in this step; the HivemindOS self-test runner result is the first evidence.
- Untested against very large files, non-UTF-8 files, and files with unusual line endings (for example lone carriage returns).
