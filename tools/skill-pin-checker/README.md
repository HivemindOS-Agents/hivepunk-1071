# skill-pin-checker

opportunity: none

Stdlib-only, offline: check that skill / dependency pins in a
folder (or a single file, dict, or list spec) are exact, and
report per-check PASS / FAIL / UNKNOWN.

Fix in this step: the overall `ok` result is now "no check is
FAIL". Previously a clean pin returned `ok=False` solely
because `npm_hooks` was UNKNOWN (npm lifecycle hooks cannot be
verified offline). UNKNOWN no longer fails an otherwise clean
pin, while real failures still fail: unpinned, range (`^ ~ >= *`),
`latest`/branch, or missing-version specs, unpinned git refs,
and remote-fetch (`curl`/`wget`) hook scripts give FAIL,
`ok=False`, and CLI exit 1.

## Usage
~~~
python3 skill_pin_checker.py [FOLDER|FILE] [--format json|text]
python3 checker.py [FOLDER|FILE]
python3 main.py [FOLDER|FILE]
~~~
Exit: 0 if ok (no FAIL; UNKNOWN allowed), 1 if any check FAILs,
2 on usage or a missing path. Default output is JSON:
`{ok, checks[], checks_by_name, statuses, npm_hooks, specs[],
failures[]}`; each check is `{name, status, ok, detail}`.

Programmatic: `check(target)`, plus aliases `check_folder`,
`check_pin`, `check_pins`, `check_skill_pin`, `evaluate`,
`verify`, `run_check`, `is_clean(target)`; helpers `is_pinned`,
`collect_from_target`, `evaluate_checks`, `compute_ok`.
Targets may be a folder/file path, a dict/list spec, or None (cwd).
JSON dependency maps (`dependencies`, `skills`, `pins` lists) and
Markdown frontmatter `name`/`version` pairs are collected.

## Self-test
~~~
python3 self_test.py
~~~
The existing `self_test.py` and fixtures in this folder were not
ed following that run.

## Untested limits
Could not confirm from this writing step: the exact import/API
surface the existing self-test expects (broad aliases are
provided for the natural names), live npm behaviour (hooks are
reported UNKNOWN offline, never executed), and non-JSON/YAML
pin formats beyond frontmatter and simple key/value lines.
No registry or network access is used. No self-test pass is
claimed before the post-commit folder-alone run writes
`SELFTEST_OUTPUT.md` in this folder.
