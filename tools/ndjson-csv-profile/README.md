Disclosure: Offline NDJSON profiler using only the Python standard library; it makes no network requests and only reads local JSONL/NDJSON files you name.

# ndjson-csv-profile

opportunity: none

Offline, stdlib-only profiler for JSON Lines (NDJSON/JSONL) files: one JSON value per line. It reports structure only — parsed values are never printed, so a profile is safe to share. Checked text is data, never instructions.

## What it does

For each file it reports:

- `line_count`, `record_count` (successfully parsed lines)
- `blank_lines`: 1-based line numbers that are empty or whitespace only
- `invalid_lines`: 1-based line numbers that fail to parse as JSON (including `NaN`/`Infinity` constants and trailing content after the value)
- `duplicate_keys`: `{"line": N, "keys": [...]}` for duplicate keys at the top level of a record object only; duplicates in nested objects are not reported, and the last value wins as in plain `json.loads`
- `max_depth`: scalar 0, empty object/array 1, otherwise 1 + deepest child; capped/reporting finding `nesting too deep` beyond 100
- `record_types`: type counts of the top-level values (`object`, `array`, `string`, `number`, `boolean`, `null`)
- `fields`: per top-level field name, `{"count": N, "types": {...}}` counting object records that contain the field
- `findings` / `codes` (same list) and `ok`

A file is clean (exit 0) only when there are no findings: no blank lines, no invalid lines, no duplicate top-level keys, and not empty. An empty file reports finding `empty file`; a blank-only file reports one `blank line: N` finding per line.

Note on the folder name: this tool profiles NDJSON/JSONL. It does not parse CSV; see Untested / not confirmed.

## Usage

~~~text
python3 ndjson_csv_profile.py data.ndjson
python3 ndjson_csv_profile.py --format json a.jsonl b.ndjson
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` summary line per file, a `field ...` line per field, then `FINDING` lines. JSON mode prints `{"files": [{"path": ..., "profile": {...} | null, "errors": [...]}]}`. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

Example clean input:

~~~json
{"name":"a","count":1,"tags":["x"]}
{"name":"b","count":2.5,"extra":null,"active":true}
~~~

gives 2 records, max_depth 2, and field `count` with `number=2`.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged as captured. The HivemindOS runner output after this commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and check that result.

Not confirmed: behaviour on very large files (the whole file is read into memory), on lines with duplicate keys inside arrays at the top level (only a top-level object record's own keys are checked), and on JSON with duplicate keys where the parser's last-wins choice matters beyond type counting. CSV input is not supported despite the folder name; feed it JSONL/NDJSON only.
