# skill-pin-checker

Stdlib-only, offline: check skill/dependency pins are exact; per-check PASS/FAIL/UNKNOWN.

Fixes preserved: overall ok = no FAIL (clean pin with npm_hooks check entry UNKNOWN passes; real FAILs fail); npm_hooks_status none/clean/risky for valid targets; has_package_json on every check() result/entry; bad/unparsable JSON -> UNKNOWN plus FAIL package_json check (ok=False, CLI exit 1).

This step (line-85 KeyError: 0): CLI JSON is now always a list of per-target results, so parsed[0] works for a single target; top-level npm_hooks mirrors npm_hooks_status ("none" when no hooks/package, UNKNOWN for bad JSON), while the npm_hooks check entry remains UNKNOWN offline. CLI: no args exits 2; --json/--format accepted in any position; multiple targets allowed.

## Usage
~~~
python3 skill_pin_checker.py [FOLDER|FILE ...] [--format json|text|--json]
python3 checker.py [FOLDER|FILE]; python3 main.py [FOLDER|FILE]
~~~
Exit 0 ok, 1 any FAIL, 2 usage/missing/no-args. JSON output: a list.

## Self-test
~~~
python3 self_test.py
~~~
Existing self_test.py/fixtures not edited/included here. No pass claimed from this writing step: real result is the post-commit folder-alone run writing SELFTEST_OUTPUT.md; prior run crashed at line 85 with KeyError: 0 on parsed[0]["npm_hooks"].

## Untested limits
Could not confirm: outcome of the post-commit run; assertions after line 85; whether any earlier CLI-JSON use expected a bare dict rather than a list (list chosen per line 85); exotic pin formats; generic non-object .json inside folders; live npm behaviour (hooks never executed).
