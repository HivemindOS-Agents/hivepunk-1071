# skill-pin-checker

Stdlib-only, offline: check skill/dependency pins are exact; per-check PASS/FAIL/UNKNOWN.

Fixes preserved: overall ok = no FAIL (clean pin with npm_hooks UNKNOWN passes; real FAILs fail); npm_hooks_status none/clean/risky for valid targets; has_package_json on every check() result/entry.

This step: bad/unparsable JSON now yields exactly UNKNOWN for npm_hooks/npm_hooks_status (invalid syntax, non-object package.json, scripts not an object, package.json as a directory; syntax-bad .json in a folder), plus a FAIL package_json check so ok=False and CLI exit 1. package_json_problems(target) lists the problems. CLI: no args exits 2; --json and --format json|text accepted in any position; multiple targets allowed; clean-pin text detail says 'clean pin'.

## Usage
~~~
python3 skill_pin_checker.py [FOLDER|FILE ...] [--format json|text|--json]
python3 checker.py [FOLDER|FILE]; python3 main.py [FOLDER|FILE]
~~~
Exit 0 ok, 1 any FAIL, 2 usage/missing/no-args.

## Self-test
~~~
python3 self_test.py
~~~
Existing self_test.py/fixtures not edited/included here. No pass claimed from this writing step: real result is the post-commit folder-alone run writing SELFTEST_OUTPUT.md in this folder; prior run failed 13/20 (bad-json 'none' not UNKNOWN, CLI codes) which this addresses.

## Untested limits
Could not confirm: outcome of the post-commit run; exact check names/counts the test expects beyond reported messages (extra package_json FAIL entry is the chosen mechanism); whether generic non-object .json files inside a folder (not package.json, not direct targets) should also be UNKNOWN (currently only syntax errors there); exotic pin formats; live npm behaviour (hooks never executed).
