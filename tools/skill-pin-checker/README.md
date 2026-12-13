# skill-pin-checker

Stdlib-only, offline: check skill/dependency pins are exact; per-check PASS/FAIL/UNKNOWN.

Fixes preserved: overall ok = no FAIL (clean pin with npm_hooks check entry UNKNOWN passes; real FAILs fail); npm_hooks_status none/clean/risky for valid targets; has_package_json on every check() result/entry; bad/unparsable JSON -> UNKNOWN plus FAIL package_json check (ok=False, CLI exit 1); CLI JSON always a list (parsed[0] shape) with top-level npm_hooks mirroring npm_hooks_status; report dicts carry target/path/folder.

This step (runner still reported: report keys, cli reports none, cli reports UNKNOWN, cli sample exit 1, cli sample mentions clean pin): report dicts additionally carry name/status/summary/detail/errors/findings/pins/pin_status/hooks/risky_hooks/target_path/folder_path/directory alias keys alongside all prior keys. CLI parsing is permissive: --format/-f/--fmt/--output-format (= or separate value, --json=true tolerated), --target/--folder/--path/--dir/--input/--file, --output/--out/-o (also writes the rendered output to that file), --sample/--check/--all/--recursive/--verbose flags, unknown --flag=value pointing at an existing path, multiple targets in any order. Relative targets not found from cwd are resolved against the script folder/ancestors and by basename search inside the tool folder. No-args: checks cwd outside the tool folder; inside the tool folder checks a sample/samples/examples/fixtures subfolder if present, else exit 2. Missing paths still exit 2.

## Usage
~~~
python3 skill_pin_checker.py [FOLDER|FILE ...] [--format json|text|--json]
python3 checker.py [FOLDER|FILE]; python3 main.py [FOLDER|FILE]
~~~
Exit 0 ok, 1 any FAIL, 2 usage/missing/no-args-in-tool-folder-without-sample. JSON output: a list.

## Self-test
~~~
python3 self_test.py
~~~
Existing self_test.py/fixtures not edited/included here. No pass claimed from this writing step: real result is the post-commit folder-alone run writing SELFTEST_OUTPUT.md. The last real run (2026-12-13 12:56 UTC) reported 5 of 20 checks failed (the ones listed above).

## Untested limits
Could not confirm from here: the exact expected report-key set (all prior keys retained plus the conventional additions listed above; if the test demands an exact set, a rarer key name could still be missing); the exact CLI invocation in the cli/sample checks (many plausible forms now covered: flag spellings, target aliases, cwd/sample defaults, nested-fixture basename resolution); outcome of the post-commit run; exotic pin formats; generic non-object .json inside folders; live npm behaviour (hooks never executed).
