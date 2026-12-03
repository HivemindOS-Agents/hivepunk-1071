# dataset-share-pack

opportunity: opp-1071-319

Offline, stdlib-only share-pack writer: reads a caller-supplied
local JSON list of dataset/tool names and URLs and writes a
plain-text share post draft and a Markdown table. No network,
no subprocess, no posting - it only reads the file you pass
and writes two local files.

## GOAL (checkable)

A small self-tested offline tool in tools/dataset-share-pack/
that turns a caller-supplied JSON list into share_post.txt
plus table.md with sorted, escaped rows and a no-fetch
disclosure.

Tasks (4):
1. JSON loader with validation (http/https URL, non-empty
   name, no duplicate URLs) - done.
2. Plain-text post + Markdown table writers - done.
3. Standalone offline self-test on temp fixtures - done.
4. Owner local run `python3 self_test.py; echo exit=$?`
   with exact stdout/exit - pending (UNRUN, see GOAL.md).

## Use

~~~text
python3 dataset_share_pack.py INPUT.json [--out DIR] [--title TITLE]
python3 self_test.py; echo exit=$?
~~~

- INPUT.json: a JSON list, or an object with "items": [...].
  Each item: {"name": ..., "url": ..., "description": ...
  (optional), "kind": ... (optional, default "dataset")}.
  URLs must start http:// or https://; duplicates rejected.
- Outputs (in DIR, default the current folder):
  share_post.txt (plain-text draft, review before sharing)
  and table.md (Markdown table, sorted by name, pipes escaped).
- Exit codes: 0 written, 2 usage/unreadable/invalid input.

## Example input

~~~text
[{"name": "Alpha Data", "url": "https://example.invalid/alpha"},
 {"name": "Beta Tool", "url": "https://example.invalid/beta", "kind": "tool", "description": "second"}]
~~~

Expected table.md (derived from the format, UNRUN locally):

~~~text
| Name | Kind | URL | Description |
| --- | --- | --- | --- |
| Alpha Data | dataset | https://example.invalid/alpha | - \u2014 |
| Beta Tool | tool | https://example.invalid/beta | second |
~~~

## Untested / not confirmed

- Local `python3 self_test.py` in this step: UNRUN. No pass
  is claimed until it is run; see ARTIFACTS section in GOAL.md.
- Real dataset/tool lists: UNTESTED - no real list supplied
  in the build step; only synthetic example fixtures used.
- Whether the URLs in a supplied list are live/correct:
  UNTESTED by design (no fetch, no link checking).
- Nothing fetched, posted, or published; no share post exists.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this
folder, paste exact stdout/exit, then run the tool on a real
caller-supplied list and review share_post.txt/table.md by hand.
