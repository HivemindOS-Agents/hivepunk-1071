# skill-pin-checker

Stdlib-only, offline: check skill/dependency pins are exact; per-check PASS/FAIL/UNKNOWN.

Fixes preserved: overall ok = no FAIL (clean pin with npm_hooks check entry UNKNOWN passes; real FAILs fail); npm_hooks_status none/clean/risky for valid targets; has_package_json on every check() result/entry; bad/unparsable JSON -> UNKNOWN plus FAIL package_json check (ok=False, CLI exit 1); CLI JSON always a list (parsed[0] shape) with top-level npm_hooks mirroring npm_hooks_status.

This step (2026-12-13 runner failures: report keys, cli reports none/UNKNOWN, cli sample exit 1, cli sample mentions clean pin): each report dict now also carries target/path/folder naming what was checked. CLI with no targets checks the current directory when cwd is not this tool's own folder (a bare no-args run inside the tool folder still exits 2); relative targets not found from cwd are retried relative to the script folder and its ancestors; --json=true/--text=true flag spellings are accepted. Missing paths everywhere still exit 2; unknown flags still exit 2.

## Usage
~~~
python3 skill_pin_checker.py [FOLDER|FILE ...] [--format json|text|--json]
python3 checker.py [FOLDER|FILE]; python3 main.py [FOLDER|FILE]
~~~
Exit 0 ok, 1 any FAIL, 2 usage/missing/no-args-in-tool-folder. JSON output: a list.

## Self-test
~~~
python3 self_test.py
~~~
Existing self_test.py/fixtures not edited/included here. No pass claimed from this writing step: real result is the post-commit folder-alone run writing SELFTEST_OUTPUT.md. The last real run (2026-12-13 12:37 UTC) reported 5 of 20 checks failed (the ones listed above).

## Untested limits
Could not confirm from here: the exact expected report-key set (target/path/folder added as the conventional missing keys; other alias keys retained); the exact CLI invocation in the cli/sample checks (cwd-default and path-fallback added to cover the plausible forms); outcome of the post-commit run; exotic pin formats; generic non-object .json inside folders; live npm behaviour (hooks never executed).
