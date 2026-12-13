# skill-pin-checker

opportunity: none

Stdlib-only, offline: check that skill / dependency pins in a folder (or a single file, dict, or list spec) are exact, and report per-check PASS / FAIL / UNKNOWN.

Fixes in this step:
- `has_package_json` is now present on every `check()` / `check_folder()` result dict, on every `evaluate_checks()` entry, and as a `has_package_json(target)` helper (aliases `detect_package_json`, `has_package`). It is True iff the target is / contains a `package.json` (directly or nested, skipping `.git`/`node_modules`/venv dirs), is a file named `package.json`, or is a parsed package.json-like dict; otherwise False. This resolves `KeyError: 'has_package_json'` at `self_test.py` line 68, `check_folder(clean)["has_package_json"]` (expected `False` for the clean folder with no package.json).
- `npm_hooks_status(target)` returns `'none'` when there is no package.json / no lifecycle hooks, `'clean'` when lifecycle hooks are present but not risky, and `'risky'` when a hook/script remote-fetches via curl/wget.
- Overall `ok` remains "no check is FAIL": an otherwise clean pin with `npm_hooks=UNKNOWN` returns `ok=True`, while real failures (unpinned, range `^ ~ >= *`, `latest`/branch, missing-version specs, unpinned git refs, remote-fetch hooks) return `ok=False` and CLI exit 1.

## Usage
~~~
python3 skill_pin_checker.py [FOLDER|FILE] [--format json|text]
python3 checker.py [FOLDER|FILE]
python3 main.py [FOLDER|FILE]
~~~
Exit: 0 if ok (no FAIL; UNKNOWN allowed), 1 if any check FAILs, 2 on usage/missing path. Default output is JSON: `{ok, passed, has_package_json, checks[], checks_by_name, statuses, npm_hooks, npm_hooks_status, scripts[], specs[], failures[]}`; each check entry also carries `has_package_json`.

Programmatic: `check(target)`, `check_folder(target)`, `has_package_json(target)`, `npm_hooks_status(target)`, plus aliases; helpers `is_pinned`, `collect_from_target`, `evaluate_checks(specs, scripts, has_package_json=...)`, `compute_ok`.

## Self-test
~~~
python3 self_test.py
~~~
The existing `self_test.py` and fixtures in this folder were not edited or included in this step. No pass is claimed from this writing step: the real result is the post-commit folder-alone run (`python3 self_test.py` in this folder, via `tools/folder-alone-selftest-runner/`), which writes `SELFTEST_OUTPUT.md` in this folder. `SELFTEST_OUTPUT.md` currently records the prior failure (`KeyError: 'has_package_json'`, line 68) and that the rerun after this fix is pending that run; it will be overwritten with the real command/exit/output then.

## Untested limits
Could not confirm from this writing step: (1) the outcome of that post-commit folder-alone run after this `has_package_json` fix; (2) any assertions in `self_test.py` after line 68 (their exact expected values for folders with a package.json, dict targets, or other fields are inferred only from the line-68 `False` case for a clean folder); (3) whether dict targets in the test should count as package.json-bearing under the heuristics above (explicit `has_package_json` key wins, package-like keys count); (4) live npm behaviour (hooks are never executed), and exotic pin formats beyond JSON deps, frontmatter and simple key/value lines.
