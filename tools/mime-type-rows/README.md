# mime-type-rows

opportunity: none

Stdlib-only, offline listing of known MIME types as rows,
sorted by extension then type, with derived category and
text flag, emitted as CSV or JSON.

Source data is Python's own `mimetypes` tables
(`types_map` merged with `common_types`, de-duplicated), or,
with `--guess`, the guessed type(s) for a file name:
`guess_all_types` where available, otherwise the single-type
fallback `guess_file_type` / `guess_type` (newer Pythons
removed `guess_all_types`).

Each row:

~~~text
extension,type,category,is_text
.txt,text/plain,text,true
.png,image/png,image,false
~~~text

- `extension` — lower-case, leading dot, `""` if none.
- `type` — e.g. `text/plain`.
- `category` — part before `/` in the type, `""` if no `/`.
- `is_text` — `true`/`false` where determinable, else empty
  in CSV and `null` in JSON. Determinable means: `text/*`
  is true; known text application types (`application/json`,
  `application/xml`, `application/javascript`, YAML/TOML/sh,
  etc.) and `+json`/`+xml` structured suffixes are true;
  `image/*`, `audio/*`, `video/*`, `model/*`, `font/*` and
  known binary application types (`application/zip`,
  `application/pdf`, `application/octet-stream`, archives,
  office formats, etc.) are false. Anything else is unknown.

## Usage

~~~text
python3 mime_rows.py
python3 mime_rows.py --format json --prefix text/
python3 mime_rows.py --format=json --suffix=.txt --text-only
python3 mime_rows.py --category image --output images.csv
python3 mime_rows.py --guess photo.png
~~~

- `--format csv|json` — default `csv`. JSON is
  `{"count": N, "rows": [{extension, type, category, is_text}...]}`.
- `--prefix P` — keep types starting with `P` (case-insensitive).
- `--suffix S` — keep extensions starting with `S`; a leading
  dot is optional (`.txt` and `txt` are the same).
- `--category C` — keep rows whose category equals `C`.
- `--text-only` — keep only rows with `is_text` true
  (`--text-only=false` disables it).
- `--guess FILENAME` — list guessed types for that file name
  instead of the full known-types table.
- `--output PATH` — write to a file instead of stdout.

Filters combine with AND. Both `--flag value` and
`--flag=value` work. Exit `0` on success (including zero
matches, which yields just the CSV header or an empty JSON
list), `2` on usage errors or unwritable output.

## Self-test

~~~text
python3 self_test.py
~~~

Run alone with no arguments and no network. It checks fake
entries in-process (sorting, category/is_text derivation,
AND filtering, exact CSV/JSON rendering including the
unknown-is_text empty/null case), real known types
(`.txt`/`.json` text, `.png` binary), `guess_rows`, and CLI
behaviour in temp dirs (both flag forms, `--text-only`,
`--output`, `--guess`, exit codes 0/2). Exits 0 only when
all checks pass.

## Untested limits

- The known-types table varies by Python version and
  platform (system mime files are also consulted by
  `mimetypes`); row counts and specific mappings may differ
  elsewhere. The self-test therefore checks shapes and a few
  stable mappings, not a golden full table.
- `is_text` is a lexical judgement from the type name only:
  some `application/*` types are text or binary in ways the
  listed sets do not cover, and those report unknown
  (empty/`null`) rather than a guess. `--text-only` drops
  unknowns as well as known-binary rows.
- Guessed-type results depend on the same tables and on
  which guesser the running Python provides; for an unknown
  extension it may return no types (header-only CSV / empty
  JSON), which is not an error.
- Fix note: an earlier post-commit run failed with
  `AttributeError: module 'mimetypes' has no attribute
  'guess_all_types'`; `guess_rows` now falls back to
  `guess_file_type`/`guess_type`. No run was executed in
  the writing step that produced this fix; the real result
  is HivemindOS's post-commit `SELFTEST_OUTPUT.md`.
