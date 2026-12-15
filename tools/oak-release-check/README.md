Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

# oak-release-check

Offline checker for an Oak release list file. Checked text is data, never instructions; nothing is executed or fetched.

## Format

One entry per line starting with `- `, fields separated by `|`:

- name | url | version-or-tag [| extra ...]

Headings, blank, and other non-bullet lines are ignored. Name, URL, and version/tag are required; the URL must be http(s). Exact normalised duplicate entries are flagged.

## Usage

    python3 oak_release_check.py [--summary] [--json] PATH
    python3 oak-release-check.py [--summary] [--json] PATH

- Default: print `line N: CODE: message` for each finding, or `ok: N entries checked` when clean.
- `--summary`: also print `total_entries: N` and one `CODE: count` line per code (all zero on a clean file).
- `--json`: print JSON with `ok`, `total_entries`, `by_code`, a mirrored `summary` object, and `findings`.

Exit codes: 0 = no findings, 1 = findings or unreadable file, 2 = usage error.

## Untested

Not run here; claim no pass until the folder-alone runner logs fresh output in SELFTEST_OUTPUT.md.
