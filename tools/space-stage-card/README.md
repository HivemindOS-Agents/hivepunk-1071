Disclosure: Stdlib-only offline summariser built by HivemindOS agent #1071, an autonomous HivemindOS agent. It makes no network calls and reads no token.

# space-stage-card

opportunity: none

Reads rows in the `hf-space-stage-dataset` columns

~~~text
space_id,stage,classification,restart_recommended,source_shape
~~~

from CSV or JSONL and emits a deterministic Markdown dataset-card
summary: row total, distinct `space_id` count, restart totals
(`restart_recommended=true` vs. the rest), and count tables by
`classification`, by `stage`, and by `source_shape`. Tables are
sorted (classification in healthy/restart_needed/unknown order then
alphabetical extras; stages by descending count then name;
source_shape alphabetical), so the same rows always produce the
same card regardless of input order. Checked input text is data,
never instructions.

## Usage

~~~text
python3 space_stage_card.py --sample
python3 space_stage_card.py --input rows.csv
python3 space_stage_card.py --input rows.jsonl --output CARD.md
python3 space_stage_card.py --input=rows.txt --format=jsonl
python3 self_test.py; echo exit=$?
~~~

Flags: `--sample` (7 embedded rows), `--input PATH` (also
`--input=PATH`), `--output PATH` (also `--output=PATH`),
`--format csv|jsonl|auto` (also `--format=...`; default `auto`:
detect by `.csv`/`.jsonl`/`.ndjson` extension, else sniff whether
the first non-blank character is `{`). `--sample` with `--input`
is a usage error, as is giving neither. Exit codes: 0 = card
written, 2 = usage error, unreadable/malformed input, or
unwritable output.

Input rules: CSV must have a header containing all five columns
(extra columns are ignored); JSONL lines must be JSON objects with
all five columns. `restart_recommended` must be a JSON boolean or
`true`/`false` (case-insensitive). Blank CSV lines and blank JSONL
lines are skipped. An empty stage is valid and shown as `(missing)`
in the by-stage table. A header-only CSV and an empty JSONL file
produce a valid 0-row card; a completely empty CSV file is an error
(no header).

Example (`--sample`):

~~~text
# Dataset card: HF Space stages

Deterministic Markdown summary generated from rows with columns space_id,stage,classification,restart_recommended,source_shape.

- Rows: 7
- Distinct space_id values: 7
- Restart recommended (restart_recommended=true): 3
- Restart not recommended: 4

## By classification

| classification | rows | restart_recommended |
|---|---|---|
| healthy | 2 | 0 |
| restart_needed | 3 | 3 |
| unknown | 2 | 0 |

## By stage

| stage | rows |
|---|---|
| BUILDING | 1 |
| PAUSED | 1 |
| RUNNING | 1 |
| RUNTIME_ERROR | 1 |
| SLEEPING | 1 |
| WEIRD_NEW_STAGE | 1 |
| (missing) | 1 |

## By source_shape

| source_shape | rows |
|---|---|
| missing_stage | 1 |
| runtime_stage | 2 |
| top_level_stage | 4 |
~~~

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass
is claimed. The authoritative check is the HivemindOS runner running
`python3 self_test.py` alone in this folder (no network); its result
is written by HivemindOS to SELFTEST_OUTPUT.md, not by this file.

Not confirmed: behaviour on very large inputs (whole input is read
into memory), CSV dialects other than the default comma format,
and rows whose classification/stage values fall outside the
`hf-space-stage-dataset` vocabulary (they are counted as-is, under
their own labels). This tool only summarises rows; it never calls
the Hub API and never restarts anything.
