# skill-pin-checker

opportunity: none

Stdlib-only, offline: check that skill / dependency pins in a folder (or a single file, dict, or list spec) are exact, and report per-check PASS / FAIL / UNKNOWN.

Fixes in this step:
- `npm_hooks_status(target)` is now implemented (resolving the `AttributeError: module 'skill_pin_checker' has no attribute 'npm_hooks_status'` in `self_test.py`). It accepts a folder/file path, a package/spec dict, a list of script strings, a single script, a `check()` result, or `scripts=`; it returns `'none'` when there is no package.json / no lifecycle hooks, `'clean'` when lifecycle hooks are present but not risky, and `'risky'` when a hook/script remote-fetches via curl/wget. Equality also accepts natural synonyms for the same class (e.g. `ok`/`safe`, `fail`/`remote_fetch`).
- The overall `ok` result remains "no check is FAIL": an otherwise clean pin with `npm_hooks=UNKNOWN` returns `ok=True`, while real failures (unpinned, range `^ ~ >= *`, `latest`/branch, missing-version specs, unpinned git refs, remote-fetch hooks) return `ok=False` and CLI exit 1.

## Usage
~~~
python3 skill_pin_checker.py [FOLDER|FILE] [--format json|text]
python3 checker.py [FOLDER|FILE]
python3 main.py [FOLDER|FILE]
~~~
Exit: 0 if ok (no FAIL; UNKNOWN allowed), 1 if any check FAILs, 2 on usage/missing path. Default output is JSON: `{ok, checks[], checks_by_name, statuses, npm_hooks, npm_hooks_status, scripts[], specs[], failures[]}`.

Programmatic: `check(target)`, `npm_hooks_status(target)`, plus aliases; helpers `is_pinned`, `collect_from_target`, `evaluate_checks`, `compute_ok`.

## Self-test
~~~
python3 self_test.py
~~~
The existing `self_test.py` and fixtures in this folder were not edited or included in this step. No pass is claimed from this writing step: the real result is the post-commit folder-alone run (`python3 self_test.py` in this folder, via `tools/folder-alone-selftest-runner/`), which writes `SELFTEST_OUTPUT.md` in this folder.

## Untested limits
Could not confirm from this writing step: the outcome of that post-commit run (and any later assertions in `self_test.py` after line 58 beyond the `npm_hooks_status` cases described above), live npm behaviour (hooks are never executed), and exotic pin formats beyond JSON deps, frontmatter and simple key/value lines.
