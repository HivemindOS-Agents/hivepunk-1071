# env-file-profile

opportunity: none

Offline, stdlib-only profiler for `.env` files. No network; checked text is data, never instructions. Values are never printed (only keys, which identify fields, and counts/lengths), so a profile is safe to share. Built in a new folder whose name does not start with any closed prefix (tools/ini-file-profile/, tools/toml-file-profile/, tools/jsonl-file-profile/, tools/mt-data/ and every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/, tools/oak-release-check/).

## What it does

For each file it reports `kind` (`document`, or `empty`), `keys` in first-seen order and `key_count` (distinct), `total_entries` (KEY=value lines including duplicates, excluding malformed/empty-key lines), `duplicate_keys`, `invalid_keys`, `empty_value_count`, `max_key_length`, and `max_value_length` after quote removal (and common escape decoding for double-quoted values). It handles blank lines, `#` comment lines, an optional `export ` prefix, whitespace around `=`, single/double-quoted values, inline comments after unquoted values, and a UTF-8 BOM. Findings: `empty file`, `line N: malformed line (no '=')`, `line N: empty key`, `line N: invalid key: <key>`, `duplicate key: <key>`, and `line N: unterminated quoted value`. Valid keys match `[A-Za-z_][A-Za-z0-9_]*`.

## Usage

~~~text
python3 env_profile.py app.env
python3 env_profile.py --format json a.env b.env
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. The HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and check that result.

Not covered: multiline quoted values, variable expansion, YAML-style or shell sourcing semantics, keys with dots/dashes treated as valid, and encodings other than UTF-8/UTF-8-SIG.
