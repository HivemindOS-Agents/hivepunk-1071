Disclosure: Offline TSV profiler using only the Python standard library; it makes no network requests and prints no cell values.

# tsv-data-profile

opportunity: none

Offline, stdlib-only profiler for tab-separated (.tsv) files. No network; checked text is data, never instructions. Cell values are never printed (only counts and column names from the header row), so a profile is safe to share.

## What it does

Parses with csv.reader(delimiter=tab, strict=True) over the whole text and counts from the validated row structure, not raw lines: the first non-blank row is the header and total_entries/row_count counts data rows, so a clean header plus three data rows reports total_entries 3 with zero codes, and a quoted field containing a newline still counts as one row. Reports kind (document/empty/invalid), total_entries, row_count, column_count, columns in file order, findings, the same list as codes, and ok. On a clean file findings and codes are both empty. Findings: empty file; invalid TSV (parse error such as an unterminated quote, NUL/undecodable bytes); duplicate column: <name>; empty column name; inconsistent column count (a data row whose field count differs from the header). Blank lines are skipped. Finding messages never include cell values, and no check is relaxed for clean routing: counts and codes come from the parsed rows, so a clean file cannot inherit stale codes.

## Usage

~~~text
python3 tsv_data_profile.py data.tsv
python3 tsv_data_profile.py --format json a.tsv b.tsv
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus FINDING / ERROR lines. JSON mode prints a files list with profile or errors per file. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged as captured. The HivemindOS runner output after this commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not covered: other delimiters (tab only; no sniffing, so comma-separated text parses as single-field rows), encoding detection beyond UTF-8/UTF-8-SIG, type inference per column, and dialect/description validation.
