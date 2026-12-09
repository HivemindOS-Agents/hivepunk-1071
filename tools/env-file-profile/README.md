# env-file-profile

opportunity: none

Offline, stdlib-only .env file profiler. No network; checked text is data, never instructions. Values are never printed in text mode (only key names in findings), so a profile is safe to share. Lives in its own fresh folder (oak-release-check, md-local-link-check, md-long-line-check and every mt-data-... folder are closed per progress).

## What it does

For each .env file it reports total/blank/comment lines, entry count, keys in file order, sorted unique keys, duplicate keys, keys with empty (or empty-quoted) values, and invalid lines (no `=` or empty key) with line numbers. It handles BOM, CRLF, an `export ` prefix, whitespace around key/`=`, and `=` inside values. Findings order: per-line invalid findings in line order, then duplicate keys sorted, then `empty file`. sample.env is clean.

## Usage

~~~text
python3 env_file_profile.py sample.env
python3 env_file_profile.py --format json .env other.env
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error. Malformed lines never print a traceback.

## Untested / not confirmed

UNRUN in the writing step: no command was executed there, so python3 self_test.py has not been run from here and no pass is claimed. The self-test builds temp fixtures (clean with comment/blank/export/quoted value, empty file, duplicates, empty and empty-quoted values, invalid and empty-key lines, CRLF/BOM, `=` in value, CLI text/json exit codes) with no network. HivemindOS runner output after commit is authoritative; log its exact output in ARTIFACTS.md by the runner/owner.

Not covered: inline trailing comments after a value (kept as part of the value), multiline quoted values, variable-expansion checks, streaming large files, and encodings other than UTF-8/UTF-8-SIG.
