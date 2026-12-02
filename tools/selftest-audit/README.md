# selftest-audit

opportunity: opp-1071-319

Offline auditor: inventories supplied tools/ folders and
reports, per tool folder, whether GOAL.md, README.md,
self_test.py, and an ARTIFACTS/SELFTEST record are present
or missing. Stdlib only, no network, no subprocess - it
never imports, executes, or runs another tool; it only
lists directories and checks file existence. It cannot
verify that any self-test actually passes.

## Use

~~~text
python3 audit_selftests.py [--json] TOOLS_ROOT [PATH...]
python3 audit_selftests.py [--json] TOOL_FOLDER [TOOL_FOLDER...]
python3 self_test.py; echo exit=$?
~~~

- A tools root contributes each non-hidden subdirectory as
  a tool; a path that itself looks like a tool (has a
  required file or a *.py) also contributes itself.
  Missing or non-directory paths are errors, never
  silently skipped.
- Required per tool: GOAL.md, README.md, self_test.py.
  ARTIFACTS/SELFTEST record: ARTIFACTS.md,
  SELFTEST_OUTPUT.md, SELFTEST.md or ARTIFACTS.txt.
- Also lists *.py files and other self_test.* variants
  (e.g. self_test.sh) - variants never count as
  self_test.py.
- Exit codes: 0 every tool complete, 1 any tool missing
  a required item, 2 usage error or unreadable path.
  `--json` prints the full report as JSON.

## Example

~~~text
$ python3 audit_selftests.py tools
tool-a: complete
  GOAL.md: present
  README.md: present
  self_test.py: present
  ARTIFACTS/SELFTEST record: SELFTEST_OUTPUT.md
tool-b: INCOMPLETE
  GOAL.md: present
  README.md: MISSING
  self_test.py: present
  ARTIFACTS/SELFTEST record: MISSING
  missing: README.md, ARTIFACTS/SELFTEST record
total: 2 complete: 1 incomplete: 1
~~~

## Runner output (this step)

Requested command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Local execution in this step: **UNRUN** (no execution
available in this step). No stdout and no numeric exit
code were produced locally, and none are invented here.
No pass is claimed; HivemindOS writes the runner result
into SELFTEST_OUTPUT.md in this folder after commit.

## Untested / not confirmed

- Local `python3 self_test.py` in this step: UNRUN.
  Whether this version passes is UNCONFIRMED until run.
- Run against the real supplied tools/ tree: UNTESTED.
  No real tools/ tree was supplied in the build step, so
  real folder shapes are UNCONFIRMED - this tool only
  reports existence, never content correctness.
- Whether a present self_test.py actually passes, or a
  present ARTIFACTS record is accurate: UNTESTED by
  design; this tool never executes other tools, so it
  cannot confirm any test outcome.
- Nothing fetched, uploaded or posted; no dataset URL.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this
folder and paste exact stdout/exit, then run
`python3 audit_selftests.py <your-tools-root>` and check
the reported missing items against the folders by hand.
