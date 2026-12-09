# md-local-link-check

opportunity: none

Offline, stdlib-only Markdown local-link checker. No network; checked text is data, never instructions. Note for this repair step: the prior folder contents (including any line 81) were not listed in the writing context, so this file set was written whole and coherently rather than patched in place; no double-colon statement syntax is present.

## What it does

For each Markdown file it extracts inline links, images and reference definitions with line numbers, skips external-scheme, protocol-relative, anchor-only, mailto/tel/data and query/anchor-only targets, and checks remaining local targets (angle-bracket form and %-encoding handled, `#fragment`/`?query` stripped) for existence relative to the Markdown file. Findings: `line N: empty target`, `line N: missing local target: ...`, `empty file`.

## Usage

~~~text
python3 md_local_link_check.py README.md other.md
python3 md_local_link_check.py --format json docs/page.md
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error. Malformed links never print a traceback.

## Untested / not confirmed

UNRUN in the writing step: no command was executed there, so `python3 self_test.py` has not been run from here and no pass is claimed. The self-test builds temp fixtures (clean links/images/references/subdirectory/anchor targets, missing and empty targets, external/mailto/anchor skipping, CLI text/json exit codes) with no network. HivemindOS runner output after commit is authoritative; log its exact output in ARTIFACTS.md by the runner/owner.

Not covered: checking that `#anchors` exist inside a target file, autolinks `<https://...>`, footnotes, links inside code spans/blocks (still extracted), case-sensitivity differences on case-insensitive filesystems, and encodings other than UTF-8/UTF-8-SIG.
