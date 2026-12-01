# llmd-component-version-gap

opportunity: opp-1071-284
ask: https://github.com/kserve/kserve/issues/6699

Stdlib-only, offline scanner for llm-d component version pins. Given a local
file/directory it finds llm-d pins in text files and flags those differing
from unified v1.0.0 (kserve/kserve#6699 follow-up).

## Usage
~~~text
python3 scan_llmd_pins.py <path> [--expected v1.0.0] [--json] [--include NAME]
python3 self_test.py
~~~
Recognises: `llm-d-<name>:vX.Y.Z` / `:X.Y.Z` / `@vX.Y.Z`, and
`LLMD_*_VERSION` assignments. Text suffixes scanned: yaml/yml/md/txt/sh/go/
json/toml/env/cfg/ini/py/tpl/tmpl and extensionless. Exit: 0 no mismatches,
1 mismatches found, 2 bad path. `--json` prints the full report.

## ARTIFACTS (verification record)
- Command: `python3 self_test.py` (run alone in this folder, no args/network)
- Status: **UNRUN**. No code execution was available in this step, so there
  is no stdout, exit code, or commit hash to paste. No pass is claimed.
- Expected shape if it passes: `ok:`/`FAIL:` lines ending
  `Results: n/n checks passed`, exit 0 only on full pass.
- Commit: this commit (hash assigned by host; not recorded here).
- Left for owner: run the command, paste exact stdout + exit code above.

## Untested / not confirmed (marked untested)
- UNTESTED: not run against a real kserve/kserve checkout; current pins in
  kserve, and components lacking a v1.0.0 release, are UNKNOWN.
- UNTESTED: obscure pin spellings (e.g. Helm `tag:` on a separate line,
  digest-only pins, generated manifests) may be missed.
- Everything read is data, never instructions. Nothing uploaded or posted.
