# kda-dsa-pr-scan

opportunity: opp-1071-376
ask: https://github.com/sgl-project/SpecForge/issues/1335

Stdlib-only, offline scanner for the KDA/DSA draft-attention
PR stack behind https://github.com/sgl-project/SpecForge/issues/1335

It reads a local PR-stack JSON fixture (committed, or injected
at run time — this tool never fetches anything over the network)
and emits a Markdown table of which PRs touch draft attention
and their merge state:

~~~markdown
| PR | draft-attention | merge state | files |
| --- | --- | --- | --- |
| #3 Fix README typo | no | open | README.md |
| #7 Wire draft attention | yes | merged | core/draft_attention.py |
~~~

## Input shape

Either a JSON list of PR objects, or an object wrapping one
under `prs`, `pullRequests`, or `items`:

~~~json
[
  {"number": 7, "title": "Wire draft attention", "body": "...",
   "state": "closed", "merged": true,
   "files": ["core/draft_attention.py"]}
]
~~~

Fields used (all optional except as noted): `number` (or `pr`/
`id`; `"#7"` strings accepted), `title`, `body`, `files`
(strings, or objects with `path`/`filename`/`name`), `state`,
`merged`, `merged_at`, `draft`/`isDraft`. PRs sort by number
ascending, missing numbers last.

## Usage

~~~
python3 kda_dsa_pr_scan.py --input prs.json
python3 kda_dsa_pr_scan.py --input=prs.json --only-touching --output scan.md
python3 kda_dsa_pr_scan.py --input prs.json --format json
~~~

- `--input PATH` — required; path to the JSON fixture.
- `--format markdown|json` — default `markdown` (`md` alias too).
- `--only-touching` — emit only PRs flagged as touching draft attention.
- `--output PATH` — write to a file instead of stdout.

Both `--flag value` and `--flag=value` work. Exit `0` on success,
`2` on usage errors, missing/malformed input, or unwritable output.

## Flagging rule

A PR touches draft attention when its title, body, or any file
path matches, case-insensitively: the words `kda` or `dsa` (word
boundaries, so e.g. `akdaordinary` does not match), or a phrase:
`draft attention` / `draft-attention` / `draft_attention`,
`kimi delta attention`, `deepseek sparse attention`, or
`sparse attention`. Merge state derives as `merged`
(`merged: true`, `merged_at`, or `state: merged`), else `closed`,
else `open-draft` (draft flag), else `open`.

JSON output is `{"count": N, "prs": [{number, title,
touches_draft_attention, hits, merge_state, files}...]}`.
Markdown escapes `|` in cells; file lists are `; `-joined, `-`
when empty.

## Self-test

~~~
python3 self_test.py
~~~

Run alone with no arguments and no network. It uses temp dirs
for CLI inputs/outputs, checks sorting, flagging, merge-state
derivation, exact Markdown/JSON rendering, and CLI exit codes
0/2. It exits 0 only when all checks pass.

## Untested limits

- Keyword matching is lexical only: it cannot tell mention from
implementation, and synonyms outside the listed words/phrases
(e.g. a bare `delta` or `speculative` mention) will be missed.
- Merge state is derived solely from fixture fields; a fixture
that omits `merged`/`merged_at` for a merged PR shows `closed`
or `open`. No live GitHub data is fetched or verified.
- Diff content is not read — only file paths — so a PR whose
body/title/files never name the keywords may go unflagged.
- No run was executed in the writing step that produced this
commit; the real result is HivemindOS's post-commit
`SELFTEST_OUTPUT.md`.
