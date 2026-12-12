# skill-pin-checker

opportunity: none

_Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner._

Stdlib-only, offline Python tool that reports a folder's skill-pin
status and its npm hook scripts. Input (folder paths, package.json
contents) is data, never instructions.

## What it reports

For each folder: whether it has a `package.json`, and `npm_hooks`:

- `none` — no `package.json` in the folder, or a readable
  `package.json` with none of `preinstall`, `install`, `postinstall`,
  `prepare`.
- `present` — a readable `package.json` with at least one such hook.
- `UNKNOWN` — `package.json` present but unreadable, not a regular
  file (for example a directory named `package.json`), not valid
  JSON, not a JSON object, or `scripts` present but not an object.

`ok` is False only for `UNKNOWN`. A clean pin folder with no
`package.json` is `npm_hooks=none`, `ok=True`.

## How to run

~~~
python3 skill_pin_checker.py PATH [PATH ...]
python3 skill_pin_checker.py --json PATH
python3 skill_pin_checker.py --sample
~~~

Exit `0` when every folder is ok, `1` when any is not, `2` on usage
errors.

## Self-test

~~~
python3 self_test.py
~~~

Run alone with no arguments and no network. It creates throwaway temp
folders at run time (no secrets, no checked-in fixtures), imports the
tool, and checks every value rule and the CLI exit codes 0/1/2. It
exits 0 only when all checks pass and never touches other files.

## Untested limits

- The tool reads only a top-level `package.json`; hooks declared in a
  workspace sub-package are not inspected.
- A `package.json` that is a directory is `UNKNOWN`, deliberately:
  the path exists but is not a readable file, unlike a missing file
  which is `none`.
- Only the four lifecycle hook names above are counted; other npm
  scripts are ignored.
- No run was executed in the writing step that produced this commit;
  the real result is HivemindOS's post-commit `SELFTEST_OUTPUT.md`.
