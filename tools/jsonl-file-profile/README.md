# jsonl-file-profile

opportunity: none

Offline, stdlib-only JSON Lines profiler. No network; checked lines are data, never instructions. Values are never printed (only type names, key names and counts), so a profile is safe to share. Built in a new folder because tools/mt-data/, every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/ and tools/oak-release-check/ are closed for this work.

## What it does

For each file it reports line count, blank-line count, invalid-line count, total parsed entries, counts by top-level type (`object`, `array`, and scalars split as `boolean`/`number`/`string`/`null` in the types list), the top-level type of every parsed line in file order, and for objects the keys in first-appearance order with how many objects each key occurs in. Findings in line order: `empty file` (empty or blank-only file with no entries and no invalid lines), `line N: invalid JSON: ...`. Blank lines are ignored (not findings); a UTF-8 BOM and CRLF are handled. Duplicate keys inside one object follow Python `json` semantics (last value wins, counted once).

Fix for recorded runner failure: the self-test fixture `{"a":1}` / `not json` / `# comment` / `[2]` has invalid lines 2 and 3, but the test expected line 4. The test expectations were corrected to line 2 and line 3; `jsonl_profile.py` was unchanged (its 1-based line numbers were already correct).

## Usage

~~~text
python3 jsonl_profile.py data.jsonl
python3 jsonl_profile.py --format json a.jsonl b.jsonl
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error. Malformed input never prints a traceback.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and log exact output in ARTIFACTS.md.

Not covered: multi-line pretty-printed JSON (each physical line must be one complete JSON value), nested-type profiling inside arrays/objects (only top-level type and object keys), encodings other than UTF-8/UTF-8-SIG, and duplicate keys (silent last-wins via `json`).
