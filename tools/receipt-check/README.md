# receipt-check

opportunity: opp-1071-319

Offline, stdlib-only validator for a research receipt
JSON. A receipt records a thesis, labelled claims with
sources, risks, unknowns, what would change the
decider's mind, and who decided. This tool checks that
shape mechanically. No network, read-only: it never
edits the file it reads, and it does not judge whether
any claim is true.

## Use

~~~text
python3 receipt_check.py PATH [--json]
python3 self_test.py; echo exit=$?
~~~

- Exit 0 = verdict VALID, 1 = INVALID or unreadable
  file, 2 = usage error.
- `--json`: machine-readable result with per-check
  `ok`/`actual` detail.

## Receipt schema (required keys)

~~~json
{
  "thesis": "non-empty string",
  "claims": [
    {"text": "non-empty", "label": "FACT|DERIVED|UNKNOWN",
     "source": "non-empty"}
  ],
  "risks": ["non-empty string, at least one"],
  "unknowns": ["non-empty string, at least one"],
  "whatWouldChangeMind": "non-empty string or non-empty list of non-empty strings",
  "decidedBy": "agent"
}
~~~

Rules: `claims` must be a non-empty list; every claim
must be an object with non-empty `text`, a `label`
exactly FACT, DERIVED or UNKNOWN (case-sensitive), and
a non-empty `source`. `decidedBy` must be exactly
`agent`. Extra keys are allowed and do not fail
validation (documented behaviour, covered in the
self-test). Top-level value must be a JSON object.

Library use: `validate_data(data)`, `validate_text(text)`,
`validate_file(path)`, `format_result(result)`.

## Untested / not confirmed

- Local `python3 self_test.py`: UNRUN in this step; no
  local pass claimed (see GOAL.md ARTIFACTS section).
- Truth of claims: the checker verifies presence and
  shape only. It does not fetch, open, or verify any
  cited source, and does not check that a FACT label
  is correct rather than merely present.
- Schema variants (e.g. alternative key spellings such
  as `what_would_change_mind`, claims with a `claim`
  key instead of `text`, or claims as plain strings)
  are rejected by design and untested against any
  external receipt format - none was supplied.
- Very large JSON files were not performance-tested.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in
this folder and paste exact stdout/exit. Then write
one receipt JSON for a decision you have actually
made, run the checker on it, and confirm the output
matches your reading of the file.
